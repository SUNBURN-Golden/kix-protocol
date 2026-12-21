"""Ownership-guarded reservation composition for the product admission path.

GuardedReservationMachine derives from ReservationMachine without changing any
public command signature, phase rule, receipt shape or replay semantics. The
only extension is the existing ``_enter`` hook: the base ``_call`` performs the
first-result replay lookup before execute, and ``_enter`` runs after the base
phase check and before any new ``authorize_admission`` or ``consume`` effect.
At that point a bound ownership source is re-read, so a direct reservation
admission cannot bypass the shared resale ownership (ADR-0004 §5, contract
§11.4 preamble).

The bound source is the same-graph ResaleMachine, connected exactly once through
``bind_ownership_source``. It is read only. A right the resale machine has not
adopted keeps the existing original-issuance behavior. For an adopted right:

- a live listing blocks admission (``LISTING_LOCKED``);
- after a transfer the original-issuance version is stale (``STALE_VERSION``);
- an ownership source that cannot be confirmed fails closed
  (``OWNERSHIP_SOURCE_UNAVAILABLE``, or the source's own rejection code).

The guard compares the ownership source's current right against the original
issuance facts (version 1, the reservation's first buyer), not against the
local post-consume state: contract §9.2 keeps ``CONSUMED`` +
``authorize_admission`` at the gate's ``RIGHT_NOT_ACTIVE`` while ownership is
still fresh. A rejected command changes no right, inventory, authorization or
consume record; the base ``_atomic`` staging restores every staged attribute,
and the rejection is retained on its idempotency key like any other refusal.

An unbound machine behaves exactly like ReservationMachine. The historical §9
contract tests keep their standalone machines, and ``restore`` replays accepted
commands without a bound source. Product compositions (FsmHost,
TicketOperationsSession) bind the same-graph ResaleMachine.

This module adds no protocol command, no catalogue entry and no error code.
Provenance remains MOCK_GATE_ONLY. Nothing here is a venue scan, a credential
reissue, production admission routing or chain finality.
"""

from __future__ import annotations

from mock_gates import GateError, _ident, _version
from reservation_fsm import ReservationError, ReservationMachine

# Contract §9.6: the original issuance is version 1. A resale transfer raises
# the current version once (§10.6); the direct reservation path always presents
# the original-issuance credential.
_ISSUED_VERSION = 1

_GUARDED_OPS = frozenset({"authorize_admission", "consume"})


class GuardedReservationMachine(ReservationMachine):
    def __init__(self, settlement_source: object | None = None) -> None:
        super().__init__(settlement_source)
        self._ownership = None

    def bind_ownership_source(self, source: object) -> None:
        """Bind the same-graph resale machine exactly once.

        This is local composition, not a protocol command: it appends no
        journal entry and takes no idempotency key. A second bind, or a None
        source, is an ILLEGAL_TRANSITION and leaves the existing binding intact.
        """
        if self._ownership is not None or source is None:
            raise ReservationError("ILLEGAL_TRANSITION")
        self._ownership = source

    def _enter(self, case: dict, op: str) -> None:
        super()._enter(case, op)
        if op in _GUARDED_OPS:
            self._assert_current_ownership(case)

    def _ownership_view(self, right_id: str) -> dict | None:
        """Return the validated right, or None if it was never adopted.

        Mirrors AdmissionMachine._ownership_view: UNKNOWN_RIGHT is the definite
        answer that the resale graph has not adopted this right, so the existing
        original-issuance path proceeds. Any other source failure is a refusal,
        never an allow.
        """
        try:
            viewed = self._ownership.view_right(right_id)
        except Exception as error:
            code = getattr(error, "code", None)
            if type(code) is str and code:
                if code == "UNKNOWN_RIGHT":
                    return None
                raise ReservationError(code) from error
            raise ReservationError("OWNERSHIP_SOURCE_UNAVAILABLE") from error
        right = viewed.get("right") if type(viewed) is dict else None
        if type(right) is not dict:
            raise ReservationError("OWNERSHIP_SOURCE_UNAVAILABLE")
        # Validate the complete ownership evidence before classifying refusals.
        # Only an explicit null listing confirms that the right is unlisted.
        try:
            if _ident(right["right_id"]) != right_id:
                raise ReservationError("OWNERSHIP_SOURCE_UNAVAILABLE")
            state = right["state"]
            if type(state) is not str or state not in ("ACTIVE", "CONSUMED"):
                raise ReservationError("OWNERSHIP_SOURCE_UNAVAILABLE")
            _version(right["version"])
            _ident(right["holder_role"])
            if right["listing_id"] is not None:
                _ident(right["listing_id"])
        except (KeyError, GateError) as error:
            raise ReservationError("OWNERSHIP_SOURCE_UNAVAILABLE") from error
        return right

    def _assert_current_ownership(self, case: dict) -> None:
        if self._ownership is None:
            return
        right = self._ownership_view(case["right_id"])
        if right is None:
            return
        if right["state"] == "CONSUMED":
            raise ReservationError("ALREADY_CONSUMED")
        if right["version"] != _ISSUED_VERSION:
            raise ReservationError("STALE_VERSION")
        if right["holder_role"] != case["buyer_role"]:
            raise ReservationError("NOT_HOLDER")
        if right["listing_id"] is not None:
            raise ReservationError("LISTING_LOCKED")
