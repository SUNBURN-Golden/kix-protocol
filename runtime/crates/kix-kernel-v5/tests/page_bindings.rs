//! F03 cross-page binding facts stored as v5 command first results.
//!
//! The mapping layer (`kix-delegated-exec`) confirms whether another page
//! already binds the request's order id, binds its payment operation, or
//! retains conflict evidence naming that operation. These tests pin the
//! kernel half of that contract: `reserve_with_page_bindings` records the
//! resulting rejection inside the existing command capacity, replays it
//! immutably, and creates no inventory, order, binding or local evidence.
//! With no facts the path is byte-for-byte the plain `reserve` path.
//!
//! In-memory kernel tests only: no durability, distributed fencing,
//! cross-page routing or provider-authentication claim. Wiring the mapping
//! layer to this entry point is a separate node.

mod common;

use common::{amount, ctx, engine, fence, id, observation, reserve};
use kix_kernel_v5::{
    Blocker, Context, ExecutionFence, Inventory, Kernel, KernelError, Limits, ObservationOutcome,
    PageBindings, ReclaimPolicy, Rejection, Reserve, ReserveOutcome, SEMANTICS_VERSION, Selection,
};

fn order_exists() -> PageBindings {
    PageBindings {
        remote_order_exists: true,
        ..PageBindings::default()
    }
}

fn retained_conflict() -> PageBindings {
    PageBindings {
        remote_retained_conflict: true,
        ..PageBindings::default()
    }
}

fn operation_bound() -> PageBindings {
    PageBindings {
        remote_operation_bound: true,
        ..PageBindings::default()
    }
}

fn conflict_and_bound() -> PageBindings {
    PageBindings {
        remote_retained_conflict: true,
        remote_operation_bound: true,
        ..PageBindings::default()
    }
}

fn all_facts() -> PageBindings {
    PageBindings {
        remote_order_exists: true,
        remote_retained_conflict: true,
        remote_operation_bound: true,
    }
}

/// The three single-fact cases and the rejection each one adds.
fn facts() -> [(PageBindings, Rejection); 3] {
    [
        (order_exists(), Rejection::OrderExists),
        (retained_conflict(), Rejection::OperationQuarantined),
        (operation_bound(), Rejection::OperationAlreadyBound),
    ]
}

fn kernel_with(commands: usize, orders: usize, seats: &[u16]) -> Kernel {
    Kernel::new(
        id(9),
        fence(),
        1,
        Inventory::seats(seats).unwrap(),
        Limits {
            commands,
            orders,
            observations: 8,
        },
    )
    .unwrap()
}

/// A context whose fence owner and generation differ from the kernel's.
fn foreign_ctx(now_ms: u64) -> Context {
    Context {
        fence: ExecutionFence {
            owner: id(8),
            generation: 2,
        },
        now_ms,
        semantics_version: SEMANTICS_VERSION,
    }
}

/// Externally observable state, for byte-level path comparisons.
fn view(kernel: &Kernel) -> (usize, u32, usize, usize, usize, usize) {
    (
        kernel.order_count(),
        kernel.remaining(),
        kernel.quarantined_operation_count(),
        kernel.observation_count(),
        kernel.reserved_observation_count(),
        kernel.conflicts().len(),
    )
}

fn assert_rejected(
    kernel: &mut Kernel,
    context: Context,
    request: Reserve,
    bindings: PageBindings,
    reason: Rejection,
) {
    let applied = kernel
        .reserve_with_page_bindings(context, request, bindings)
        .unwrap();
    assert_eq!(applied.original, ReserveOutcome::Rejected(reason));
    assert!(!applied.replayed);
}

#[test]
fn remote_rejection_is_recorded_once() {
    for (bindings, reason) in facts() {
        let mut kernel = engine();
        let request = reserve(1, 0, 2);
        let first = kernel
            .reserve_with_page_bindings(ctx(10), request.clone(), bindings)
            .unwrap();
        assert_eq!(first.original, ReserveOutcome::Rejected(reason));
        assert!(!first.replayed);
        // The rejection is an applied ordered command: it advances time.
        assert_eq!(
            kernel.reserve(ctx(9), reserve(2, 4, 1)),
            Err(KernelError::ClockRegression)
        );
        // An identical retry replays the stored first result.
        let replay = kernel
            .reserve_with_page_bindings(ctx(50), request.clone(), bindings)
            .unwrap();
        assert_eq!(replay.original, first.original);
        assert!(replay.replayed);
        // So does a retry with different facts: the facts are not part of the
        // command identity and cannot rewrite the first result.
        let other = kernel
            .reserve_with_page_bindings(ctx(50), request.clone(), PageBindings::default())
            .unwrap();
        assert_eq!(other.original, first.original);
        assert!(other.replayed);
        // Replays are read-only: ordered time stayed at the first result's 10.
        assert!(kernel.reserve(ctx(11), reserve(2, 4, 1)).is_ok());
        assert_eq!(kernel.order_count(), 1);
    }
}

#[test]
fn changed_payload_conflicts_after_remote_rejection() {
    let mut kernel = kernel_with(1, 4, &[8]);
    let request = reserve(1, 0, 2);
    let first = kernel
        .reserve_with_page_bindings(ctx(10), request.clone(), order_exists())
        .unwrap();
    assert_eq!(
        first.original,
        ReserveOutcome::Rejected(Rejection::OrderExists)
    );
    let mut changed = request.clone();
    changed.selection = Selection::Seats { first: 0, count: 3 };
    // Same command id, changed payload: conflict through both entry points.
    assert_eq!(
        kernel.reserve_with_page_bindings(ctx(11), changed.clone(), order_exists()),
        Err(KernelError::CommandConflict)
    );
    assert_eq!(
        kernel.reserve(ctx(11), changed.clone()),
        Err(KernelError::CommandConflict)
    );
    // The conflict changed nothing: the original still replays, and a fresh
    // command at the first result's time is Capacity (commands are full), not
    // ClockRegression, so ordered time is still 10.
    let replay = kernel
        .reserve_with_page_bindings(ctx(11), request.clone(), order_exists())
        .unwrap();
    assert!(replay.replayed);
    assert_eq!(replay.original, first.original);
    assert_eq!(
        kernel.reserve(ctx(10), reserve(2, 4, 1)),
        Err(KernelError::Capacity)
    );
    // The record lookup precedes fence, clock and capacity evaluation: a
    // changed payload conflicts even under a foreign fence or a regressed
    // clock, and an identical payload replays under both at full capacity.
    assert_eq!(
        kernel.reserve_with_page_bindings(foreign_ctx(11), changed.clone(), order_exists()),
        Err(KernelError::CommandConflict)
    );
    assert_eq!(
        kernel.reserve_with_page_bindings(ctx(5), changed, order_exists()),
        Err(KernelError::CommandConflict)
    );
    let replay = kernel
        .reserve_with_page_bindings(foreign_ctx(5), request, PageBindings::default())
        .unwrap();
    assert!(replay.replayed);
    assert_eq!(replay.original, first.original);
    // A fresh command still evaluates the fence before any rejection.
    assert_eq!(
        kernel.reserve_with_page_bindings(foreign_ctx(12), reserve(3, 4, 1), all_facts()),
        Err(KernelError::ExecutionFenced)
    );
}

#[test]
fn remote_rejection_respects_command_capacity() {
    let mut kernel = kernel_with(2, 4, &[8]);
    let held = reserve(1, 0, 1);
    assert_eq!(
        kernel.reserve(ctx(1), held.clone()).unwrap().original,
        ReserveOutcome::Held(held.order_id)
    );
    let rejected = reserve(2, 1, 1);
    let first = kernel
        .reserve_with_page_bindings(ctx(2), rejected.clone(), operation_bound())
        .unwrap();
    assert_eq!(
        first.original,
        ReserveOutcome::Rejected(Rejection::OperationAlreadyBound)
    );
    assert!(!first.replayed);
    // Commands are full: a fresh remote rejection is Capacity and changes
    // nothing — no command, order, inventory or time.
    assert_eq!(
        kernel.reserve_with_page_bindings(ctx(3), reserve(3, 2, 1), all_facts()),
        Err(KernelError::Capacity)
    );
    assert_eq!(kernel.order_count(), 1);
    assert_eq!(kernel.remaining(), 7);
    // The stored rejection still replays at capacity, whatever facts arrive.
    let replay = kernel
        .reserve_with_page_bindings(ctx(3), rejected.clone(), PageBindings::default())
        .unwrap();
    assert!(replay.replayed);
    assert_eq!(replay.original, first.original);
    // The rejection advanced ordered time to 2: a regressed fresh command is
    // ClockRegression, evaluated before capacity.
    assert_eq!(
        kernel.reserve(ctx(1), reserve(4, 2, 1)),
        Err(KernelError::ClockRegression)
    );

    // The orders budget gates a remote rejection too, although the rejection
    // would create no order: the shared path keeps the existing check.
    let mut kernel = kernel_with(4, 1, &[8]);
    assert!(kernel.reserve(ctx(1), reserve(1, 0, 1)).is_ok());
    assert_eq!(
        kernel.reserve_with_page_bindings(ctx(2), reserve(2, 1, 1), retained_conflict()),
        Err(KernelError::Capacity)
    );
    assert_eq!(kernel.order_count(), 1);
    assert_eq!(kernel.remaining(), 7);
}

#[test]
fn empty_bindings_match_plain_reserve() {
    fn same_reserve(a: &mut Kernel, b: &mut Kernel, now: u64, request: Reserve) {
        let ra = a.reserve(ctx(now), request.clone());
        let rb = b.reserve_with_page_bindings(ctx(now), request, PageBindings::default());
        assert_eq!(ra, rb);
        assert_eq!(view(a), view(b));
    }

    let mut a = engine();
    let mut b = engine();
    let held = reserve(1, 0, 2);
    same_reserve(&mut a, &mut b, 1, held.clone()); // Held
    same_reserve(&mut a, &mut b, 2, reserve(2, 0, 2)); // Unavailable
    let mut order_dup = reserve(3, 4, 1);
    order_dup.order_id = held.order_id;
    same_reserve(&mut a, &mut b, 3, order_dup); // OrderExists
    let mut op_dup = reserve(4, 4, 1);
    op_dup.payment = held.payment;
    same_reserve(&mut a, &mut b, 4, op_dup); // OperationAlreadyBound
    let mut expired = reserve(5, 4, 1);
    expired.expires_at_ms = 5;
    same_reserve(&mut a, &mut b, 5, expired); // InvalidRequest
    let mut fenced = reserve(6, 4, 1);
    fenced.expected_business_epoch = 2;
    same_reserve(&mut a, &mut b, 6, fenced); // BusinessFenced
    same_reserve(&mut a, &mut b, 7, held.clone()); // replay
    let mut changed = held.clone();
    changed.selection = Selection::Seats { first: 0, count: 3 };
    same_reserve(&mut a, &mut b, 8, changed); // CommandConflict

    // Local quarantine path: conflicting capture evidence on a bound operation.
    for kernel in [&mut a, &mut b] {
        kernel.mark_payment_unknown(ctx(9), held.order_id).unwrap();
        assert_eq!(
            kernel
                .observe_capture(ctx(10), observation(&held, 1))
                .unwrap(),
            ObservationOutcome::PaymentConfirmed
        );
        let mut bad = observation(&held, 1);
        bad.amount = amount(9_999);
        assert_eq!(
            kernel.observe_capture(ctx(11), bad).unwrap(),
            ObservationOutcome::Conflict
        );
    }
    assert_eq!(view(&a), view(&b));
    let mut quarantined = reserve(7, 4, 1);
    quarantined.payment = held.payment;
    same_reserve(&mut a, &mut b, 12, quarantined); // OperationQuarantined

    // Retained-conflict path on an unbound identity: the same event key with
    // a different operation retains conflict evidence without a binding.
    let unbound = reserve(8, 6, 1);
    for kernel in [&mut a, &mut b] {
        assert_eq!(
            kernel
                .observe_capture(ctx(13), observation(&unbound, 1))
                .unwrap(),
            ObservationOutcome::Conflict
        );
    }
    assert_eq!(view(&a), view(&b));
    same_reserve(&mut a, &mut b, 14, unbound); // OperationQuarantined

    // Capacity and replay-at-capacity on a small pair.
    let mut c = kernel_with(1, 2, &[8]);
    let mut d = kernel_with(1, 2, &[8]);
    same_reserve(&mut c, &mut d, 1, reserve(1, 0, 1)); // Held, fills commands
    same_reserve(&mut c, &mut d, 2, reserve(2, 1, 1)); // Capacity
    same_reserve(&mut c, &mut d, 3, reserve(1, 0, 1)); // replay at capacity
}

#[test]
fn remote_facts_join_the_existing_rejection_order() {
    // Business fence and invalid request precede every binding fact.
    let mut kernel = engine();
    kernel.cancel_scope(ctx(1), 2).unwrap();
    assert_rejected(
        &mut kernel,
        ctx(2),
        reserve(1, 0, 1),
        all_facts(),
        Rejection::BusinessFenced,
    );
    let mut kernel = engine();
    let mut expired = reserve(1, 0, 1);
    expired.expires_at_ms = 5;
    assert_rejected(
        &mut kernel,
        ctx(10),
        expired,
        all_facts(),
        Rejection::InvalidRequest,
    );
    let mut kernel = engine();
    let mut zero = reserve(1, 0, 1);
    zero.amount = amount(0);
    assert_rejected(
        &mut kernel,
        ctx(10),
        zero,
        all_facts(),
        Rejection::InvalidRequest,
    );

    // Category order holds across local and remote facts: OrderExists, then
    // OperationQuarantined, then OperationAlreadyBound.
    let mut kernel = engine();
    let held = reserve(1, 0, 1);
    kernel.reserve(ctx(1), held.clone()).unwrap();
    let mut local_order = reserve(2, 1, 1);
    local_order.order_id = held.order_id;
    assert_rejected(
        &mut kernel,
        ctx(2),
        local_order,
        operation_bound(),
        Rejection::OrderExists,
    );
    let mut local_op = reserve(3, 1, 1);
    local_op.payment = held.payment;
    assert_rejected(
        &mut kernel,
        ctx(3),
        local_op,
        retained_conflict(),
        Rejection::OperationQuarantined,
    );

    // A locally retained conflict on an unbound identity keeps its category
    // against a remote binding fact.
    let mut kernel = engine();
    let held = reserve(1, 0, 1);
    kernel.reserve(ctx(1), held.clone()).unwrap();
    kernel
        .observe_capture(ctx(2), observation(&held, 1))
        .unwrap();
    let unbound = reserve(2, 1, 1);
    assert_eq!(
        kernel
            .observe_capture(ctx(3), observation(&unbound, 1))
            .unwrap(),
        ObservationOutcome::Conflict
    );
    assert_rejected(
        &mut kernel,
        ctx(4),
        unbound,
        operation_bound(),
        Rejection::OperationQuarantined,
    );

    // Remote-only combinations follow the same order.
    let mut kernel = engine();
    assert_rejected(
        &mut kernel,
        ctx(1),
        reserve(1, 0, 1),
        all_facts(),
        Rejection::OrderExists,
    );
    let mut kernel = engine();
    assert_rejected(
        &mut kernel,
        ctx(1),
        reserve(1, 0, 1),
        conflict_and_bound(),
        Rejection::OperationQuarantined,
    );
    let mut kernel = engine();
    assert_rejected(
        &mut kernel,
        ctx(1),
        reserve(1, 0, 1),
        operation_bound(),
        Rejection::OperationAlreadyBound,
    );

    // No fact never masks the inventory result or injects a failure, and no
    // combination of facts injects a success.
    let mut kernel = engine();
    kernel.reserve(ctx(1), reserve(1, 0, 2)).unwrap();
    assert_rejected(
        &mut kernel,
        ctx(2),
        reserve(2, 0, 2),
        PageBindings::default(),
        Rejection::Unavailable,
    );
    let mut kernel = engine();
    let ok = kernel
        .reserve_with_page_bindings(ctx(1), reserve(1, 0, 2), PageBindings::default())
        .unwrap();
    assert_eq!(ok.original, ReserveOutcome::Held(id(1)));
    assert!(!ok.replayed);
    let mut kernel = engine();
    assert_rejected(
        &mut kernel,
        ctx(1),
        reserve(1, 0, 2),
        order_exists(),
        Rejection::OrderExists,
    );
    assert_eq!(kernel.remaining(), 80);
    assert_eq!(kernel.order_count(), 0);
}

#[test]
fn remote_rejection_creates_no_local_state() {
    for (bindings, reason) in facts() {
        let mut kernel = engine();
        let request = reserve(1, 0, 2);
        let applied = kernel
            .reserve_with_page_bindings(ctx(10), request.clone(), bindings)
            .unwrap();
        assert_eq!(applied.original, ReserveOutcome::Rejected(reason));
        assert_eq!(kernel.remaining(), 80);
        assert_eq!(kernel.order_count(), 0);
        assert!(kernel.order(request.order_id).is_none());
        assert_eq!(kernel.quarantined_operation_count(), 0);
        assert!(kernel.conflicts().is_empty());
        assert_eq!(kernel.observation_count(), 0);
        assert_eq!(kernel.reserved_observation_count(), 0);
        // No local binding or evidence was created: the same order id and
        // operation can still be reserved plainly afterwards, and the report
        // carries no conflict block from the remote fact.
        let mut fresh = reserve(2, 0, 2);
        fresh.order_id = request.order_id;
        fresh.payment = request.payment;
        let held = kernel.reserve(ctx(11), fresh).unwrap();
        assert_eq!(held.original, ReserveOutcome::Held(request.order_id));
        let report = kernel
            .reclaim_report(11, request.order_id, &ReclaimPolicy::default())
            .unwrap();
        assert!(!report.blockers.contains(&Blocker::UnboundFence));
        assert!(report.implicit_hold.is_empty());
    }
}
