//! F02 show-wide event ownership and unbound-operation protection.
//!
//! One provider event key `(provider, account, event_id)` belongs to the page
//! that first observed it. A known key routes to that event page; only a new
//! key routes through the operation's bound page. When the incoming operation
//! is bound on a different page than the event owner, neither page alone can
//! see the conflict, so the map applies `Kernel::observe_cross_page_conflict`
//! (the `conflict-pair` node): both bound orders are quarantined and the
//! evidence is retained once on the event page. A fresh reserve also consults
//! the retained `conflicts()` evidence of the other pages, so an unbound
//! identity named in retained evidence cannot bind on another page — while an
//! identity whose evidence was not retained is never speculatively blocked.
//!
//! In-memory mapping tests only: no durability, distributed fencing or
//! provider-authentication claim. Delegated execution stays disabled.

mod common;

use std::collections::BTreeSet;

use common::{amount, ctx, ctx_for, ga_reserve, id, limits, page, reserve, show};
use kix_delegated_exec::{DelegatedShow, MappingError, PageKind, RangeTable};
use kix_kernel_v5::{
    CaptureObservation, Kernel, KernelError, Limits, ObservationOutcome, OrderState,
    ProviderOperation, Rejection, ReserveOutcome,
};
use kix_types::{Hash32, KixId};

/// Externally observable page state, for atomicity comparisons.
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

/// `n` seat pages of 100 show slots each, under the common show/issuer/scopes.
fn seat_show(n: u32) -> DelegatedShow {
    seat_show_with_limits(n, limits())
}

fn seat_show_with_limits(n: u32, limits: Limits) -> DelegatedShow {
    let pages: Vec<_> = (0..n)
        .map(|i| page(i, i * 100, (i + 1) * 100, PageKind::Seat))
        .collect();
    DelegatedShow::new(
        id(9),
        id(1),
        RangeTable::new(&pages).unwrap(),
        1,
        limits,
        |index| KixId::from_bytes([index as u8 + 100; 16]),
    )
    .unwrap()
}

/// The common provider/account scope of `common::reserve` payments.
fn payment(n: u8) -> ProviderOperation {
    ProviderOperation {
        provider: id(20),
        account: id(21),
        operation: id(n),
    }
}

fn observation(event: u8, operation: ProviderOperation, evidence: u8) -> CaptureObservation {
    CaptureObservation {
        event_id: id(event),
        operation,
        amount: amount(10_000),
        evidence_hash: Hash32::from_bytes([evidence; 32]),
    }
}

/// F02 minimal reproduction: one provider event key observed under two
/// operations bound on different pages must quarantine both orders, not
/// confirm a second order from the same event. Both bound orders are
/// quarantined, the evidence is retained once on the first-observed (event)
/// page, new dispatch is refused and the stored first results still re-query.
#[test]
fn same_event_across_pages_quarantines_both() {
    let mut show = seat_show(3);
    let r1 = reserve(1, 0, 1);
    let r2 = reserve(2, 100, 1);
    assert_eq!(
        show.reserve(ctx(1), &r1).unwrap().original,
        ReserveOutcome::Held(id(1))
    );
    assert_eq!(
        show.reserve(ctx(2), &r2).unwrap().original,
        ReserveOutcome::Held(id(2))
    );
    show.mark_payment_unknown(ctx(3), id(1)).unwrap();
    show.mark_payment_unknown(ctx(4), id(2)).unwrap();

    let incoming = observation(40, r2.payment, 41);
    assert_eq!(
        show.observe_capture(ctx(3), incoming.clone()),
        Err(MappingError::Kernel(KernelError::ClockRegression))
    );

    // The first observation of event key (20, 21, 40) pins page 0 as owner.
    let first = observation(40, r1.payment, 40);
    assert_eq!(
        show.observe_capture(ctx(5), first.clone()),
        Ok(ObservationOutcome::PaymentConfirmed)
    );

    // The same event key under the operation bound on page 1: the map applies
    // the cross-page quarantine instead of a second first capture.
    assert_eq!(
        show.observe_capture(ctx(6), incoming.clone()),
        Ok(ObservationOutcome::Conflict)
    );

    // Both bound orders are quarantined; lifecycle states, captures and the
    // reserved first-capture slot are unchanged.
    assert!(show.order(id(1)).unwrap().review_required);
    assert!(show.order(id(2)).unwrap().review_required);
    assert_eq!(
        show.order(id(1)).unwrap().state,
        OrderState::PaymentConfirmed
    );
    let order2 = show.order(id(2)).unwrap();
    assert_eq!(order2.state, OrderState::PaymentUnknown);
    assert_eq!(order2.captured, None);
    assert_eq!(show.page_kernel(1).unwrap().reserved_observation_count(), 1);
    assert_eq!(show.page_kernel(1).unwrap().observation_count(), 0);
    assert_eq!(
        show.page_kernel(0).unwrap().quarantined_operation_count(),
        1
    );
    assert_eq!(
        show.page_kernel(1).unwrap().quarantined_operation_count(),
        1
    );

    // Evidence is retained exactly once, on the event page only.
    assert_eq!(
        show.page_kernel(0).unwrap().conflicts(),
        std::slice::from_ref(&incoming)
    );
    assert!(show.page_kernel(1).unwrap().conflicts().is_empty());
    assert!(show.page_kernel(2).unwrap().conflicts().is_empty());

    // After quarantine a new external send is refused...
    assert_eq!(
        show.mark_payment_unknown(ctx(7), id(2)),
        Err(MappingError::Kernel(KernelError::InvalidTransition))
    );
    // ...and a fresh reserve carrying the quarantined operation to a third
    // page is rejected by the retained cross-page evidence, stored as that
    // command's first result. The remote fact creates no local evidence.
    let mut r3 = reserve(3, 200, 1);
    r3.payment = r2.payment;
    let rejected = show.reserve(ctx(8), &r3).unwrap();
    assert_eq!(
        rejected.original,
        ReserveOutcome::Rejected(Rejection::OperationQuarantined)
    );
    assert!(!rejected.replayed);
    assert_eq!(show.page_kernel(2).unwrap().order_count(), 0);
    assert_eq!(show.remaining(2), Some(100));
    assert!(show.page_kernel(2).unwrap().conflicts().is_empty());
    assert!(show.reserve(ctx(9), &r3).unwrap().replayed);

    // The stored first results re-query unchanged...
    let replay = show.reserve(ctx(10), &r1).unwrap();
    assert_eq!(replay.original, ReserveOutcome::Held(id(1)));
    assert!(replay.replayed);
    let replay = show.reserve(ctx(11), &r2).unwrap();
    assert_eq!(replay.original, ReserveOutcome::Held(id(2)));
    assert!(replay.replayed);
    // ...and the original event still replays its own first result on its
    // owning page: the conflict did not overwrite event ownership.
    assert_eq!(
        show.observe_capture(ctx(12), first),
        Ok(ObservationOutcome::PaymentConfirmed)
    );
    // Repeating the cross-page observation retains nothing new.
    assert_eq!(
        show.observe_capture(ctx(13), incoming),
        Ok(ObservationOutcome::Conflict)
    );
    assert_eq!(show.page_kernel(0).unwrap().conflicts().len(), 1);
}

/// F02: an unbound operation named in retained conflict evidence on one page
/// cannot bind a fresh order on another page. The rejection is the routed
/// page's stored first result and replays; the remote fact is not retained as
/// local evidence on the routed page.
#[test]
fn retained_unbound_operation_cannot_bind_on_another_page() {
    let mut show = seat_show(2);
    let r1 = reserve(1, 0, 1);
    show.reserve(ctx(1), &r1).unwrap();
    let first = observation(40, r1.payment, 40);
    assert_eq!(
        show.observe_capture(ctx(2), first),
        Ok(ObservationOutcome::PaymentConfirmed)
    );

    // The same event key under an operation no page ever bound: the event
    // page retains the conflict evidence naming that unbound identity.
    let unbound = payment(77);
    let conflicting = observation(40, unbound, 42);
    assert_eq!(
        show.observe_capture(ctx(3), conflicting.clone()),
        Ok(ObservationOutcome::Conflict)
    );
    assert_eq!(
        show.page_kernel(0).unwrap().conflicts(),
        std::slice::from_ref(&conflicting)
    );
    assert!(show.page_kernel(1).unwrap().conflicts().is_empty());
    // The bound original is quarantined; the unbound identity joins no
    // speculative quarantine set.
    assert!(show.order(id(1)).unwrap().review_required);
    assert_eq!(
        show.page_kernel(0).unwrap().quarantined_operation_count(),
        1
    );
    assert_eq!(
        show.page_kernel(1).unwrap().quarantined_operation_count(),
        0
    );

    // A fresh reserve carrying the unbound operation to page 1 is rejected by
    // the retained evidence on page 0, supplied as a restricted binding fact.
    let mut r2 = reserve(2, 100, 1);
    r2.payment = unbound;
    let rejected = show.reserve(ctx(4), &r2).unwrap();
    assert_eq!(
        rejected.original,
        ReserveOutcome::Rejected(Rejection::OperationQuarantined)
    );
    assert!(!rejected.replayed);
    assert_eq!(show.page_kernel(1).unwrap().order_count(), 0);
    assert_eq!(show.remaining(1), Some(100));
    assert!(show.page_kernel(1).unwrap().conflicts().is_empty());
    assert_eq!(
        show.page_kernel(1).unwrap().quarantined_operation_count(),
        0
    );
    // An identical retry replays the first answer.
    let retry = show.reserve(ctx(5), &r2).unwrap();
    assert_eq!(retry.original, rejected.original);
    assert!(retry.replayed);

    // On the event page itself the kernel's own retained evidence answers.
    let mut r3 = reserve(3, 5, 1);
    r3.payment = unbound;
    let local = show.reserve(ctx(6), &r3).unwrap();
    assert_eq!(
        local.original,
        ReserveOutcome::Rejected(Rejection::OperationQuarantined)
    );
    assert!(show.reserve(ctx(7), &r3).unwrap().replayed);
}

/// F02: a conflict whose evidence could not be retained (Capacity) still
/// quarantines the bound order and advances ordered time, but the unbound
/// identity is not speculatively fenced: only retained evidence blocks a
/// future binding.
#[test]
fn unretained_unbound_operation_is_not_speculatively_blocked() {
    let mut show = seat_show_with_limits(
        2,
        Limits {
            commands: 64,
            orders: 64,
            observations: 1,
        },
    );
    let r1 = reserve(1, 0, 1);
    show.reserve(ctx(1), &r1).unwrap();
    show.mark_payment_unknown(ctx(2), id(1)).unwrap();
    // The first capture converts the reserved slot into the page's only
    // observation slot.
    let first = observation(40, r1.payment, 40);
    assert_eq!(
        show.observe_capture(ctx(3), first),
        Ok(ObservationOutcome::PaymentConfirmed)
    );

    // A conflicting observation with an unbound operation: bound-order safety
    // applies, but no evidence slot is left, so nothing is retained.
    let unbound = payment(77);
    let conflicting = observation(40, unbound, 42);
    assert_eq!(
        show.observe_capture(ctx(4), conflicting),
        Err(MappingError::Kernel(KernelError::Capacity))
    );
    assert!(show.order(id(1)).unwrap().review_required);
    assert_eq!(
        show.page_kernel(0).unwrap().quarantined_operation_count(),
        1
    );
    assert!(show.page_kernel(0).unwrap().conflicts().is_empty());
    assert!(show.page_kernel(1).unwrap().conflicts().is_empty());
    // The quarantined bound order refuses a new send...
    assert_eq!(
        show.mark_payment_unknown(ctx(5), id(1)),
        Err(MappingError::Kernel(KernelError::InvalidTransition))
    );
    // ...and its stored first result still re-queries.
    assert!(show.reserve(ctx(6), &r1).unwrap().replayed);

    // The unbound identity whose evidence was not retained is NOT blocked on
    // another page: no speculative quarantine exists.
    let mut r2 = reserve(2, 100, 1);
    r2.payment = unbound;
    let held = show.reserve(ctx(7), &r2).unwrap();
    assert_eq!(held.original, ReserveOutcome::Held(id(2)));
    assert!(!held.replayed);
    assert_eq!(show.remaining(1), Some(99));
}

/// F02: the event key is `(provider, account, event_id)`. The same event_id
/// bytes under a different account — or a different provider — are separate
/// events: independent first captures, no quarantine, no conflict evidence.
#[test]
fn same_event_different_account_is_independent() {
    let mut show = seat_show(2);
    let r1 = reserve(1, 0, 1);
    let mut r2 = reserve(2, 100, 1);
    r2.payment = ProviderOperation {
        provider: id(20),
        account: id(22),
        operation: id(2),
    };
    let mut r3 = reserve(3, 5, 1);
    r3.payment = ProviderOperation {
        provider: id(23),
        account: id(21),
        operation: id(3),
    };
    show.reserve(ctx(1), &r1).unwrap();
    show.reserve(ctx(2), &r2).unwrap();
    show.reserve(ctx(3), &r3).unwrap();

    // Same event_id bytes, three different keys.
    assert_eq!(
        show.observe_capture(ctx(4), observation(40, r1.payment, 40)),
        Ok(ObservationOutcome::PaymentConfirmed)
    );
    assert_eq!(
        show.observe_capture(ctx(5), observation(40, r2.payment, 40)),
        Ok(ObservationOutcome::PaymentConfirmed)
    );
    assert_eq!(
        show.observe_capture(ctx(6), observation(40, r3.payment, 40)),
        Ok(ObservationOutcome::PaymentConfirmed)
    );

    for order_id in [id(1), id(2), id(3)] {
        let order = show.order(order_id).unwrap();
        assert_eq!(order.state, OrderState::PaymentConfirmed);
        assert!(!order.review_required);
    }
    for index in [0, 1] {
        let kernel = show.page_kernel(index).unwrap();
        assert!(kernel.conflicts().is_empty());
        assert_eq!(kernel.quarantined_operation_count(), 0);
    }
    assert_eq!(show.page_kernel(0).unwrap().observation_count(), 2);
    assert_eq!(show.page_kernel(1).unwrap().observation_count(), 1);
}

/// F02: a cross-page conflict is not a lifecycle transition: GA slot holds
/// stay intact, and the late `ReturnRequired` path still returns slots after
/// the quarantine.
#[test]
fn cross_page_conflict_keeps_ga_holds_and_late_return_paths() {
    let mut show = show(
        RangeTable::new(&[page(0, 0, 4, PageKind::Ga), page(1, 4, 14, PageKind::Ga)]).unwrap(),
    );
    let r1 = ga_reserve(1, 2);
    let r2 = ga_reserve(2, 3);
    show.reserve(ctx(1), &r1).unwrap();
    show.reserve(ctx(2), &r2).unwrap();
    assert_eq!(show.slot_hold(id(1)).unwrap().slots, BTreeSet::from([0, 1]));
    assert_eq!(
        show.slot_hold(id(2)).unwrap().slots,
        BTreeSet::from([4, 5, 6])
    );

    assert_eq!(
        show.observe_capture(ctx(3), observation(40, r1.payment, 40)),
        Ok(ObservationOutcome::PaymentConfirmed)
    );
    let incoming = observation(40, r2.payment, 41);
    assert_eq!(
        show.observe_capture(ctx(4), incoming),
        Ok(ObservationOutcome::Conflict)
    );

    // The conflict released no inventory and returned no slots.
    assert_eq!(show.slot_hold(id(1)).unwrap().slots, BTreeSet::from([0, 1]));
    assert_eq!(
        show.slot_hold(id(2)).unwrap().slots,
        BTreeSet::from([4, 5, 6])
    );
    assert_eq!(show.ga_free_slots(0), Some(&BTreeSet::from([2, 3])));
    assert_eq!(
        show.ga_free_slots(1),
        Some(&BTreeSet::from([7, 8, 9, 10, 11, 12, 13]))
    );
    assert_eq!(show.remaining(0), Some(2));
    assert_eq!(show.remaining(1), Some(7));
    assert!(show.order(id(2)).unwrap().review_required);

    // The quarantined order's own late capture still reconciles under the
    // existing ReturnRequired path and returns its GA slots.
    let late = observation(41, r2.payment, 41);
    assert_eq!(
        show.observe_capture(ctx(150), late),
        Ok(ObservationOutcome::ReturnRequired)
    );
    assert!(show.slot_hold(id(2)).is_none());
    assert_eq!(
        show.ga_free_slots(1),
        Some(&BTreeSet::from([4, 5, 6, 7, 8, 9, 10, 11, 12, 13]))
    );
    assert_eq!(show.remaining(1), Some(10));
    assert_eq!(show.order(id(2)).unwrap().state, OrderState::ReturnRequired);
    // The other page's hold is untouched.
    assert_eq!(show.slot_hold(id(1)).unwrap().slots, BTreeSet::from([0, 1]));
}

/// F02: when the event page and the incoming operation's page answer to
/// different current fences, a single context cannot span both. The caller
/// names the two current contexts explicitly through
/// `observe_capture_with_contexts`; the single-context form refuses atomically
/// and advances neither page's state or ordered time.
#[test]
fn conflict_across_distinct_current_fences() {
    let mut show = seat_show(2);
    // Settle an order on page 0 so the page is delegatable.
    let r2 = reserve(2, 0, 1);
    show.reserve(ctx(1), &r2).unwrap();
    show.mark_payment_unknown(ctx(2), id(2)).unwrap();
    let other_event = observation(41, r2.payment, 41);
    assert_eq!(
        show.observe_capture(ctx(3), other_event.clone()),
        Ok(ObservationOutcome::PaymentConfirmed)
    );
    // Delegate page 0: its fence is the delegate at epoch 2 while page 1 stays
    // on the issuer at epoch 1.
    show.create_grant(id(50), id(60)).unwrap();
    let delegated = show.delegate_page(4, id(50), 0).unwrap();
    assert_ne!(show.page_fence(0).unwrap(), show.page_fence(1).unwrap());

    // A new event uses the bound operation's context on page 1.
    let r1 = reserve(1, 100, 1);
    show.reserve(ctx(5), &r1).unwrap();
    show.mark_payment_unknown(ctx(6), id(1)).unwrap();
    let first = observation(40, r1.payment, 40);
    assert_eq!(
        show.observe_capture_with_contexts(ctx_for(7, delegated), ctx(7), first.clone()),
        Ok(ObservationOutcome::PaymentConfirmed)
    );

    // The same event key under the operation bound on the delegated page 0.
    let incoming = observation(40, r2.payment, 41);
    // A single context cannot span two different fences: whichever of the two
    // fences the caller carries, the kernel refuses and neither page changes.
    let before0 = view(show.page_kernel(0).unwrap());
    let before1 = view(show.page_kernel(1).unwrap());
    assert_eq!(
        show.observe_capture(ctx(8), incoming.clone()),
        Err(MappingError::Kernel(KernelError::ExecutionFenced))
    );
    assert_eq!(
        show.observe_capture(ctx_for(8, delegated), incoming.clone()),
        Err(MappingError::Kernel(KernelError::ExecutionFenced))
    );
    assert_eq!(view(show.page_kernel(0).unwrap()), before0);
    assert_eq!(view(show.page_kernel(1).unwrap()), before1);

    // Both pages still accept times before the refused calls. The incoming
    // page advances to its own supplied time.
    assert_eq!(
        show.observe_capture_with_contexts(ctx(7), ctx_for(5, delegated), incoming.clone()),
        Ok(ObservationOutcome::Conflict)
    );
    assert_eq!(
        show.observe_capture(ctx_for(5, delegated), other_event),
        Ok(ObservationOutcome::PaymentConfirmed)
    );
    assert_eq!(
        show.observe_capture_with_contexts(ctx(7), ctx_for(5, delegated), first),
        Ok(ObservationOutcome::PaymentConfirmed)
    );
    assert!(show.order(id(1)).unwrap().review_required);
    assert!(show.order(id(2)).unwrap().review_required);
    assert_eq!(
        show.page_kernel(1).unwrap().conflicts(),
        std::slice::from_ref(&incoming)
    );
    assert!(show.page_kernel(0).unwrap().conflicts().is_empty());
    // Lifecycle states and the incoming page's own capture are unchanged.
    assert_eq!(
        show.order(id(1)).unwrap().state,
        OrderState::PaymentConfirmed
    );
    assert_eq!(
        show.order(id(2)).unwrap().state,
        OrderState::PaymentConfirmed
    );
    assert_eq!(show.page_kernel(0).unwrap().observation_count(), 1);
}
