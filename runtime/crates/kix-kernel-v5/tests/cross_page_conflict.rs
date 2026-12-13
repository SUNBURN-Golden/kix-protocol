//! F02 atomic cross-page conflict quarantine for two v5 pages.
//!
//! The mapping layer (`kix-delegated-exec`) routes an observation to the page
//! that binds its operation. When the same provider event key
//! `(provider, account, event_id)` is already stored on another page, neither
//! page alone can see the conflict: the event page would reject the incoming
//! unbound operation, and the incoming page would record a normal first
//! capture. `Kernel::observe_cross_page_conflict` is the restricted kernel
//! entry point that validates both supplied contexts and the actual bindings,
//! quarantines both bound orders, and retains the evidence once on the
//! original event page.
//!
//! In-memory kernel tests only: no durability, distributed fencing,
//! cross-page routing or provider-authentication claim. Wiring the mapping
//! layer to this entry point is a separate node (`event-owner`).

mod common;

use common::{amount, ctx, engine, fence, id, limits, observation, reserve};
use kix_kernel_v5::{
    Context, ExecutionFence, Inventory, Kernel, KernelError, Limits, ObservationOutcome,
    OrderState, Rejection, Reserve, ReserveOutcome, SEMANTICS_VERSION,
};

/// Externally observable state, for atomicity comparisons.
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

/// Two pages at ordered time 2: the event page holds order `a` with the first
/// capture of event key 1 confirmed; the incoming page holds order `b` with a
/// reserved first-capture slot (`PaymentUnknown`). `observation(&b, 1)` is
/// the incoming cross-page conflict observation: the same event key under a
/// different operation.
fn pair() -> (Kernel, Kernel, Reserve, Reserve) {
    let mut event_page = engine();
    let mut incoming_page = engine();
    let a = reserve(1, 0, 1);
    let b = reserve(2, 1, 1);
    event_page.reserve(ctx(1), a.clone()).unwrap();
    incoming_page.reserve(ctx(1), b.clone()).unwrap();
    assert_eq!(
        event_page
            .observe_capture(ctx(2), observation(&a, 1))
            .unwrap(),
        ObservationOutcome::PaymentConfirmed
    );
    incoming_page
        .mark_payment_unknown(ctx(2), b.order_id)
        .unwrap();
    (event_page, incoming_page, a, b)
}

fn page_with_observation_limit(limit: usize) -> Kernel {
    Kernel::new(
        id(9),
        fence(),
        1,
        Inventory::seats(&[10]).unwrap(),
        Limits {
            commands: 32,
            orders: 4,
            observations: limit,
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

fn wrong_semantics_ctx(now_ms: u64) -> Context {
    Context {
        fence: fence(),
        now_ms,
        semantics_version: SEMANTICS_VERSION + 1,
    }
}

/// Pre-fix minimal reproduction of the F02 gap, kept as a characterization:
/// two independent pages cannot see each other's events. The same provider
/// event key injected into each page through the plain `observe_capture`
/// path is confirmed twice, with no quarantine and no conflict evidence.
/// This is why the restricted cross-page entry point exists; the plain
/// single-page path itself is unchanged by this node.
#[test]
fn independent_pages_cannot_see_each_other_events() {
    let mut event_page = engine();
    let mut incoming_page = engine();
    let a = reserve(1, 0, 1);
    let b = reserve(2, 1, 1);
    event_page.reserve(ctx(1), a.clone()).unwrap();
    incoming_page.reserve(ctx(1), b.clone()).unwrap();
    // Same event key (provider, account, event_id), different operations.
    let existing = observation(&a, 1);
    let incoming = observation(&b, 1);
    assert_eq!(existing.operation.provider, incoming.operation.provider);
    assert_eq!(existing.operation.account, incoming.operation.account);
    assert_eq!(existing.event_id, incoming.event_id);
    assert_ne!(existing.operation, incoming.operation);
    assert_eq!(
        event_page.observe_capture(ctx(2), existing).unwrap(),
        ObservationOutcome::PaymentConfirmed
    );
    assert_eq!(
        incoming_page.observe_capture(ctx(2), incoming).unwrap(),
        ObservationOutcome::PaymentConfirmed
    );
    assert!(!event_page.order(a.order_id).unwrap().review_required);
    assert!(!incoming_page.order(b.order_id).unwrap().review_required);
    assert_eq!(event_page.quarantined_operation_count(), 0);
    assert_eq!(incoming_page.quarantined_operation_count(), 0);
    assert!(event_page.conflicts().is_empty());
    assert!(incoming_page.conflicts().is_empty());
}

#[test]
fn both_bound_operations_are_quarantined() {
    let (mut event_page, mut incoming_page, a, b) = pair();
    let incoming = observation(&b, 1);
    assert_eq!(
        Kernel::observe_cross_page_conflict(
            &mut event_page,
            ctx(3),
            &mut incoming_page,
            ctx(3),
            incoming.clone()
        ),
        Ok(ObservationOutcome::Conflict)
    );
    assert!(event_page.order(a.order_id).unwrap().review_required);
    assert!(incoming_page.order(b.order_id).unwrap().review_required);
    assert_eq!(event_page.quarantined_operation_count(), 1);
    assert_eq!(incoming_page.quarantined_operation_count(), 1);
    // Evidence is retained exactly once, on the original event page only.
    assert_eq!(event_page.conflicts(), std::slice::from_ref(&incoming));
    assert!(incoming_page.conflicts().is_empty());
    // The conflict is not a capture on the incoming page: no observation,
    // no captured amount, no lifecycle transition, reserved slot intact.
    assert_eq!(incoming_page.observation_count(), 0);
    let order_b = incoming_page.order(b.order_id).unwrap();
    assert_eq!(order_b.state, OrderState::PaymentUnknown);
    assert_eq!(order_b.captured, None);
    assert_eq!(incoming_page.reserved_observation_count(), 1);
    // The event page's stored first result is unchanged and still replays.
    assert_eq!(event_page.observation_count(), 1);
    assert_eq!(
        event_page.order(a.order_id).unwrap().state,
        OrderState::PaymentConfirmed
    );
    assert_eq!(
        event_page
            .observe_capture(ctx(4), observation(&a, 1))
            .unwrap(),
        ObservationOutcome::PaymentConfirmed
    );
    // Both pages advanced ordered time to 3.
    assert_eq!(
        event_page.reserve(ctx(2), reserve(3, 2, 1)),
        Err(KernelError::ClockRegression)
    );
    assert_eq!(
        incoming_page.reserve(ctx(2), reserve(3, 2, 1)),
        Err(KernelError::ClockRegression)
    );
    // Quarantine blocks a new send authorization on the incoming page.
    assert_eq!(
        incoming_page.mark_payment_unknown(ctx(4), b.order_id),
        Err(KernelError::InvalidTransition)
    );
}

#[test]
fn capacity_preserves_both_quarantines_and_reserved_slot() {
    let mut event_page = page_with_observation_limit(1);
    let mut incoming_page = engine();
    let a = reserve(1, 0, 1);
    let b = reserve(2, 1, 1);
    event_page.reserve(ctx(1), a.clone()).unwrap();
    incoming_page.reserve(ctx(1), b.clone()).unwrap();
    // The event page's single observation slot is filled by the first capture.
    event_page
        .observe_capture(ctx(2), observation(&a, 1))
        .unwrap();
    incoming_page
        .mark_payment_unknown(ctx(2), b.order_id)
        .unwrap();
    let incoming = observation(&b, 1);
    assert_eq!(
        Kernel::observe_cross_page_conflict(
            &mut event_page,
            ctx(3),
            &mut incoming_page,
            ctx(3),
            incoming
        ),
        Err(KernelError::Capacity)
    );
    // Both quarantines and both ordered-time advances survive Capacity.
    assert!(event_page.order(a.order_id).unwrap().review_required);
    assert!(incoming_page.order(b.order_id).unwrap().review_required);
    assert_eq!(event_page.quarantined_operation_count(), 1);
    assert_eq!(incoming_page.quarantined_operation_count(), 1);
    assert_eq!(
        event_page.reserve(ctx(2), reserve(3, 2, 1)),
        Err(KernelError::ClockRegression)
    );
    assert_eq!(
        incoming_page.reserve(ctx(2), reserve(3, 2, 1)),
        Err(KernelError::ClockRegression)
    );
    // No evidence retained anywhere; the reserved slot and first results stay.
    assert!(event_page.conflicts().is_empty());
    assert!(incoming_page.conflicts().is_empty());
    assert_eq!(event_page.observation_count(), 1);
    assert_eq!(incoming_page.observation_count(), 0);
    assert_eq!(incoming_page.reserved_observation_count(), 1);
    assert_eq!(
        incoming_page.order(b.order_id).unwrap().state,
        OrderState::PaymentUnknown
    );
    assert_eq!(incoming_page.order(b.order_id).unwrap().captured, None);
    // Unretained evidence does not fence the unbound identity on the event
    // page: the existing v4 capacity distinction is preserved.
    let mut rebound = reserve(4, 3, 1);
    rebound.payment = b.payment;
    assert_eq!(
        event_page.reserve(ctx(4), rebound).unwrap().original,
        ReserveOutcome::Held(id(4))
    );
}

#[test]
fn invalid_peer_context_changes_neither_page() {
    let (mut event_page, mut incoming_page, a, b) = pair();
    let incoming = observation(&b, 1);
    let before_event = view(&event_page);
    let before_incoming = view(&incoming_page);
    let order_a_before = event_page.order(a.order_id).unwrap().clone();
    let order_b_before = incoming_page.order(b.order_id).unwrap().clone();
    let bad_cases = [
        (foreign_ctx(5), KernelError::ExecutionFenced),
        (ctx(1), KernelError::ClockRegression),
        (wrong_semantics_ctx(5), KernelError::UnsupportedSemantics),
    ];
    for (bad, error) in bad_cases {
        // Invalid incoming-page context: neither page changes.
        assert_eq!(
            Kernel::observe_cross_page_conflict(
                &mut event_page,
                ctx(5),
                &mut incoming_page,
                bad,
                incoming.clone()
            ),
            Err(error)
        );
        // Invalid event-page context: neither page changes.
        assert_eq!(
            Kernel::observe_cross_page_conflict(
                &mut event_page,
                bad,
                &mut incoming_page,
                ctx(5),
                incoming.clone()
            ),
            Err(error)
        );
        assert_eq!(view(&event_page), before_event);
        assert_eq!(view(&incoming_page), before_incoming);
        assert_eq!(event_page.order(a.order_id).unwrap(), &order_a_before);
        assert_eq!(incoming_page.order(b.order_id).unwrap(), &order_b_before);
        assert!(event_page.conflicts().is_empty());
    }
    // Ordered time stayed at the setup's 2 on both pages: commands at 3 are
    // still accepted, and the valid conflict at 5 then applies.
    assert_eq!(
        incoming_page.mark_payment_unknown(ctx(3), b.order_id),
        Ok(())
    );
    assert_eq!(event_page.expire(ctx(3), a.order_id), Ok(false));
    assert_eq!(
        Kernel::observe_cross_page_conflict(
            &mut event_page,
            ctx(5),
            &mut incoming_page,
            ctx(5),
            incoming
        ),
        Ok(ObservationOutcome::Conflict)
    );
}

#[test]
fn repeated_conflict_does_not_duplicate_evidence() {
    let (mut event_page, mut incoming_page, a, b) = pair();
    let incoming = observation(&b, 1);
    for now in [3, 4, 5] {
        assert_eq!(
            Kernel::observe_cross_page_conflict(
                &mut event_page,
                ctx(now),
                &mut incoming_page,
                ctx(now),
                incoming.clone()
            ),
            Ok(ObservationOutcome::Conflict)
        );
    }
    assert_eq!(event_page.conflicts(), std::slice::from_ref(&incoming));
    assert_eq!(event_page.quarantined_operation_count(), 1);
    assert_eq!(incoming_page.quarantined_operation_count(), 1);
    assert_eq!(incoming_page.reserved_observation_count(), 1);
    assert_eq!(incoming_page.observation_count(), 0);
    assert!(event_page.order(a.order_id).unwrap().review_required);
    assert!(incoming_page.order(b.order_id).unwrap().review_required);
    // Ordered time advanced to the last repetition.
    assert_eq!(
        event_page.reserve(ctx(4), reserve(3, 2, 1)),
        Err(KernelError::ClockRegression)
    );
    // A different payload under the same key is a distinct conflict and is
    // retained in vector order, matching the single-page index semantics.
    let mut other = observation(&b, 1);
    other.amount = amount(9_999);
    assert_eq!(
        Kernel::observe_cross_page_conflict(
            &mut event_page,
            ctx(6),
            &mut incoming_page,
            ctx(6),
            other.clone()
        ),
        Ok(ObservationOutcome::Conflict)
    );
    assert_eq!(event_page.conflicts(), &[incoming, other]);
}

#[test]
fn conflict_never_becomes_a_normal_second_capture() {
    let (mut event_page, mut incoming_page, a, b) = pair();
    let incoming = observation(&b, 1);
    Kernel::observe_cross_page_conflict(
        &mut event_page,
        ctx(3),
        &mut incoming_page,
        ctx(3),
        incoming.clone(),
    )
    .unwrap();
    // The incoming page recorded no observation for the conflict.
    assert_eq!(incoming_page.observation_count(), 0);
    assert_eq!(incoming_page.order(b.order_id).unwrap().captured, None);
    // A later local observation of the same fact on the incoming page is
    // admissible history, but the sticky quarantine forces Review: it can
    // never confirm payment as a normal second capture.
    assert_eq!(
        incoming_page
            .observe_capture(ctx(4), incoming.clone())
            .unwrap(),
        ObservationOutcome::Review
    );
    assert_eq!(
        incoming_page.order(b.order_id).unwrap().state,
        OrderState::Review
    );
    // On the event page the same fact joins the retained conflict in place.
    assert_eq!(
        event_page.observe_capture(ctx(4), incoming).unwrap(),
        ObservationOutcome::Conflict
    );
    assert_eq!(event_page.conflicts().len(), 1);
    assert_eq!(
        event_page.order(a.order_id).unwrap().state,
        OrderState::PaymentConfirmed
    );
}

#[test]
fn unverified_bindings_change_neither_page() {
    // Incoming operation not bound on the incoming page.
    let (mut event_page, mut incoming_page, a, _b) = pair();
    let before_event = view(&event_page);
    let before_incoming = view(&incoming_page);
    let unbound = reserve(5, 2, 1); // never reserved on either page
    assert_eq!(
        Kernel::observe_cross_page_conflict(
            &mut event_page,
            ctx(3),
            &mut incoming_page,
            ctx(3),
            observation(&unbound, 1)
        ),
        Err(KernelError::UnknownOperation)
    );
    assert_eq!(view(&event_page), before_event);
    assert_eq!(view(&incoming_page), before_incoming);
    assert!(!event_page.order(a.order_id).unwrap().review_required);

    // Event key not stored on the event page: no conflict to confirm.
    let (mut event_page, mut incoming_page, a, b) = pair();
    let before_event = view(&event_page);
    let before_incoming = view(&incoming_page);
    assert_eq!(
        Kernel::observe_cross_page_conflict(
            &mut event_page,
            ctx(3),
            &mut incoming_page,
            ctx(3),
            observation(&b, 9)
        ),
        Err(KernelError::InvalidTransition)
    );
    assert_eq!(view(&event_page), before_event);
    assert_eq!(view(&incoming_page), before_incoming);
    assert!(!event_page.order(a.order_id).unwrap().review_required);
    assert!(!incoming_page.order(b.order_id).unwrap().review_required);

    // The same operation bound on both pages is outside the restricted
    // domain (a mapping-invariant violation), even with a changed payload.
    // Observed characterization: the contract does not define this case.
    let mut event_page = engine();
    let mut incoming_page = engine();
    let a = reserve(1, 0, 1);
    let mut twin = reserve(2, 1, 1);
    twin.payment = a.payment;
    event_page.reserve(ctx(1), a.clone()).unwrap();
    incoming_page.reserve(ctx(1), twin.clone()).unwrap();
    event_page
        .observe_capture(ctx(2), observation(&a, 1))
        .unwrap();
    let before_event = view(&event_page);
    let before_incoming = view(&incoming_page);
    let same_operation = observation(&twin, 1); // identical to the stored one
    assert_eq!(
        Kernel::observe_cross_page_conflict(
            &mut event_page,
            ctx(3),
            &mut incoming_page,
            ctx(3),
            same_operation
        ),
        Err(KernelError::InvalidTransition)
    );
    let mut changed = observation(&twin, 1);
    changed.amount = amount(9_999);
    assert_eq!(
        Kernel::observe_cross_page_conflict(
            &mut event_page,
            ctx(3),
            &mut incoming_page,
            ctx(3),
            changed
        ),
        Err(KernelError::InvalidTransition)
    );
    assert_eq!(view(&event_page), before_event);
    assert_eq!(view(&incoming_page), before_incoming);
    assert!(!event_page.order(a.order_id).unwrap().review_required);
    assert!(!incoming_page.order(twin.order_id).unwrap().review_required);
    assert!(event_page.conflicts().is_empty());
}

#[test]
fn each_page_validates_its_own_context() {
    let other_fence = ExecutionFence {
        owner: id(8),
        generation: 2,
    };
    let other_ctx = |now: u64| Context {
        fence: other_fence,
        now_ms: now,
        semantics_version: SEMANTICS_VERSION,
    };
    let mut event_page = engine();
    let mut incoming_page = Kernel::new(
        id(9),
        other_fence,
        1,
        Inventory::seats(&[10]).unwrap(),
        limits(),
    )
    .unwrap();
    let a = reserve(1, 0, 1);
    let b = reserve(2, 1, 1);
    event_page.reserve(ctx(1), a.clone()).unwrap();
    incoming_page.reserve(other_ctx(1), b.clone()).unwrap();
    event_page
        .observe_capture(ctx(2), observation(&a, 1))
        .unwrap();
    incoming_page
        .mark_payment_unknown(other_ctx(2), b.order_id)
        .unwrap();
    let incoming = observation(&b, 1);
    // A context carrying the other page's fence is rejected: neither page
    // changes.
    let before_event = view(&event_page);
    let before_incoming = view(&incoming_page);
    assert_eq!(
        Kernel::observe_cross_page_conflict(
            &mut event_page,
            other_ctx(3),
            &mut incoming_page,
            ctx(3),
            incoming.clone()
        ),
        Err(KernelError::ExecutionFenced)
    );
    assert_eq!(view(&event_page), before_event);
    assert_eq!(view(&incoming_page), before_incoming);
    // Each page's own context applies the conflict.
    assert_eq!(
        Kernel::observe_cross_page_conflict(
            &mut event_page,
            ctx(3),
            &mut incoming_page,
            other_ctx(3),
            incoming
        ),
        Ok(ObservationOutcome::Conflict)
    );
    assert!(event_page.order(a.order_id).unwrap().review_required);
    assert!(incoming_page.order(b.order_id).unwrap().review_required);
    assert_eq!(incoming_page.reserved_observation_count(), 1);
    assert_eq!(event_page.conflicts().len(), 1);
}

#[test]
fn retained_cross_page_evidence_fences_the_identity_on_the_event_page() {
    let (mut event_page, mut incoming_page, _a, b) = pair();
    Kernel::observe_cross_page_conflict(
        &mut event_page,
        ctx(3),
        &mut incoming_page,
        ctx(3),
        observation(&b, 1),
    )
    .unwrap();
    // The retained evidence names the incoming operation: on the event page,
    // where it is unbound, the existing reserve-time rule rejects it.
    let mut attempt = reserve(5, 2, 1);
    attempt.payment = b.payment;
    assert_eq!(
        event_page.reserve(ctx(4), attempt).unwrap().original,
        ReserveOutcome::Rejected(Rejection::OperationQuarantined)
    );
    // The incoming page's stored first result replays unchanged.
    let replay = incoming_page.reserve(ctx(4), b.clone()).unwrap();
    assert!(replay.replayed);
    assert_eq!(replay.original, ReserveOutcome::Held(b.order_id));
    // A different operation on the event page is unaffected.
    assert_eq!(
        event_page
            .reserve(ctx(5), reserve(6, 3, 1))
            .unwrap()
            .original,
        ReserveOutcome::Held(id(6))
    );
}
