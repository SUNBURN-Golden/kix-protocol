"""Single-writer LOCAL_RESALE_ADMISSION_V2 composition for ADR-0004.

One local session adopts one issued ticket. Acceptance freezes the resale
desk even if the subsequent explicit handoff fails. Reissue requires an explicit command.
"""

from admission_fixture import SettlementMachine
from guarded_reservation import GuardedReservationMachine
from issued_ticket_adapter import IssuedTicketAdapter
from resale_fsm import ResaleError, ResaleMachine
from transferred_admission import TransferredAdmission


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
                seat = gates.view_show(show_id)["show"]["slots"][slot]
                booking = self._booking.view(seat["reservation_id"])
                if (booking["issuance_id"] != right_id or booking["reservation_id"] != seat["reservation_id"]
                        or booking["show_id"] != show_id or booking["slot"] != slot):
                    raise HandoffError("booking identity mismatch")
                self._admission = TransferredAdmission(
                    gates, right_id=right_id, listing_id=listing_id,
                    transfer_id=transfer_id, booking=booking)
            except Exception as error:
                raise HandoffError("cannot confirm transfer evidence") from error
        else:
            current = self._admission.view()["right"]
            if (current["show_id"], current["slot"]) != (show_id, slot):
                raise HandoffError("handoff identity mismatch")
        return self.view_admission()

    def _handed_off(self):
        if self._admission is None:
            raise HandoffError("confirmed handoff required")
        return self._admission

    def set_admission_clock(self, now_ms):
        return self._handed_off().set_clock(now_ms)

    def reissue(self, *args, **kwargs):
        return self._handed_off().reissue(*args, **kwargs)

    def authorize(self, *args, **kwargs):
        return self._handed_off().authorize(*args, **kwargs)

    def consume(self, *args, **kwargs):
        return self._handed_off().consume(*args, **kwargs)

    def view_admission(self):
        if self._admission is not None:
            return self._admission.view()
        return {
            "credential_state": None if self._accepted is None else "REISSUE_PENDING",
            "local_credential_reissued": False,
            "right": None,
        }
