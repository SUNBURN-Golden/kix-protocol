"""Single-writer LOCAL_RESALE_ADMISSION_V2 composition through ADR-0004 §4.

One local session adopts one issued ticket. Acceptance freezes the resale
desk even if the subsequent explicit handoff fails. No credential is minted.
"""

from admission_fixture import SettlementMachine
from guarded_reservation import GuardedReservationMachine
from issued_ticket_adapter import IssuedTicketAdapter
from resale_fsm import ResaleError, ResaleMachine


class HandoffError(ValueError):
    """Local session establishment failed. This is not a protocol refusal."""


class LocalTransferSession:
    def __init__(self):
        self._settlement = SettlementMachine()
        self._booking = GuardedReservationMachine(self._settlement)
        self._resale = ResaleMachine(self._booking, self._settlement)
        self._booking.bind_ownership_source(self._resale)
        self._adopted = None
        self._accepted = None
        self._admission = None

    def booking(self, operation, *args, **kwargs):
        """Only existing booking operations, including guarded direct entry."""
        if type(operation) is not str or operation not in (
            "set_clock", "register_show", "hold", "confirm", "observe_payment",
            "issue", "authorize_admission", "consume", "view", "view_show",
        ):
            raise ValueError("unsupported booking operation")
        return getattr(self._booking, operation)(*args, **kwargs)

    def _require_writable(self):
        if self._accepted is not None:
            raise ResaleError("ILLEGAL_TRANSITION")

    def set_resale_clock(self, *args, **kwargs):
        self._require_writable()
        return self._resale.set_clock(*args, **kwargs)

    def adopt_issued(self, right_id, *, reservation_id, idempotency_key):
        self._require_writable()
        if self._adopted is not None and right_id != self._adopted:
            raise ResaleError("ILLEGAL_TRANSITION")
        adapter = IssuedTicketAdapter(self._booking, resale=self._resale, admission=None)
        result = adapter.apply(surface="resale", reservation_id=reservation_id,
                               right_id=right_id, idempotency_key=idempotency_key)
        self._adopted = right_id
        return result

    def list_resale(self, *args, **kwargs):
        self._require_writable()
        return self._resale.list_resale(*args, **kwargs)

    def observe_resale_payment(self, *args, **kwargs):
        self._require_writable()
        return self._resale.observe_resale_payment(*args, **kwargs)

    def accept_resale(self, transfer_id, *, listing_id, idempotency_key):
        # Only a lookup on the original key may reach the frozen machine.
        if self._accepted is not None:
            if type(idempotency_key) is not str or idempotency_key != self._accepted[0]:
                raise ResaleError("ILLEGAL_TRANSITION")
            if (type(transfer_id) is not str or type(listing_id) is not str
                    or (transfer_id, listing_id) != self._accepted[1:]):
                raise ResaleError("IDEMPOTENCY_CONFLICT")
        result = self._resale.accept_resale(
            transfer_id, listing_id=listing_id, idempotency_key=idempotency_key)
        self._accepted = (idempotency_key, transfer_id, listing_id)
        return result

    def view(self, listing_id):
        return self._resale.view(listing_id)

    def view_right(self, right_id):
        return self._resale.view_right(right_id)

    def handoff(self, transfer_id, *, listing_id, right_id, show_id, slot):
        """Explicit confirmation or replay. Publish only a fully checked copy."""
        if (self._accepted is None or type(slot) is not int
                or any(type(x) is not str for x in (transfer_id, listing_id, right_id, show_id))
                or self._accepted[1:] != (transfer_id, listing_id) or right_id != self._adopted):
            raise HandoffError("accepted transfer required")
        if self._admission is None:
            try:
                gates = self._resale._copy_transferred_gates(
                    acceptance_key=self._accepted[0], transfer_id=transfer_id,
                    listing_id=listing_id, right_id=right_id, show_id=show_id, slot=slot)
            except Exception as error:
                raise HandoffError("cannot confirm transfer evidence") from error
            self._admission = gates
        else:
            current = self._admission.view_right(right_id)["right"]
            if (current["show_id"], current["slot"]) != (show_id, slot):
                raise HandoffError("handoff identity mismatch")
        return self.view_admission()

    def view_admission(self):
        return {
            "credential_state": None if self._accepted is None else "REISSUE_PENDING",
            "local_credential_reissued": False,
            "right": None if self._admission is None else
                     self._admission.view_right(self._adopted)["right"],
        }
