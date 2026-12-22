"""ADR-0004 local admission for the single right handed off by LocalTransferSession."""

import json

from mock_gates import GateError, MockGates, _canonical, _ident, _require


class TransferredAdmission:
    """One sequential writer. The handed-off gates own time and right state."""

    def __init__(self, gates: MockGates, *, right_id, listing_id, transfer_id, booking):
        self._gates = gates
        right = gates.view_right(right_id)["right"]
        self._binding = dict(
            show_id=right["show_id"], slot=right["slot"],
            reservation_id=booking["reservation_id"], order_id=booking["order_id"],
            right_id=right_id, listing_id=listing_id, transfer_id=transfer_id,
            holder_role=right["holder_role"], right_version=right["version"],
        )
        self._credential = None
        self._authorization = None
        self._evidence = None
        self._results = {}

    def set_clock(self, now_ms):
        return self._gates.set_clock(now_ms)

    def view(self):
        snapshot = self._gates.view_right(self._binding["right_id"])
        right = snapshot["right"]
        state = "REISSUE_PENDING"
        if self._credential is not None:
            state = "REISSUED"
        if right["admission_id"] is not None:
            state = "AUTHORIZED"
        if right["state"] == "CONSUMED":
            state = "CONSUMED_ONCE"
        return {
            **snapshot,
            "applied": "view",
            "profile": "LOCAL_RESALE_ADMISSION_V2",
            "credential_state": state,
            "credential": None if self._credential is None else dict(self._credential),
            "authorization": None if self._authorization is None else dict(self._authorization),
            "evidence": None if self._evidence is None else dict(self._evidence),
            "local_credential_reissued": self._credential is not None,
            "venue_credential_reissued": False,
            "offline_admission": False,
            "economic_finality_claimed": False,
        }

    def reissue(self, credential_id, *, idempotency_key, **binding):
        return self._call("reissue", idempotency_key, dict(binding, credential_id=credential_id))

    def authorize(self, admission_id, *, idempotency_key, gate_role, request, expires_ms,
                  **credential):
        return self._call("authorize", idempotency_key, credential, admission_id=admission_id,
                          gate_role=gate_role, request=request, expires_ms=expires_ms)

    def consume(self, consume_id, *, idempotency_key, admission_id, gate_role, request,
                expires_ms, **credential):
        return self._call("consume", idempotency_key, credential, consume_id=consume_id,
                          admission_id=admission_id, gate_role=gate_role,
                          request=request, expires_ms=expires_ms)

    def _call(self, op, key, credential, **presentation):
        key = _ident(key)
        try:
            payload = _canonical([op, credential, presentation])
        except (TypeError, ValueError) as error:
            raise GateError("IDEMPOTENCY_CONFLICT" if key in self._results else "INVALID_ID") from error
        if key in self._results:
            original, rejection, receipt = self._results[key]
            _require(original == payload, "IDEMPOTENCY_CONFLICT")
            if rejection is not None:
                raise GateError(rejection)
            return json.loads(receipt) | {"duplicate": True, "applied": None}

        try:
            self._apply(op, credential, presentation)
        except GateError as error:
            self._results[key] = (payload, error.code, None)
            raise
        result = self.view() | {"applied": op}
        self._results[key] = (payload, None, _canonical(result))
        return result

    def _apply(self, op, credential, presentation):
        right = self._gates.view_right(self._binding["right_id"])["right"]
        _require(right["state"] != "CONSUMED", "ALREADY_CONSUMED")
        version = credential.get("right_version")
        _require(type(version) is int and version == right["version"], "STALE_VERSION")
        _require(credential.get("holder_role") == right["holder_role"], "NOT_HOLDER")
        credential_id = _ident(credential.get("credential_id"))
        expected = self._binding | {"credential_id": credential_id}
        _require(_canonical(credential) == _canonical(expected), "CREDENTIAL_STALE")
        if op == "reissue":
            _require(self._credential is None, "ILLEGAL_TRANSITION")
            self._credential = expected
            return

        _require(self._credential is not None, "ADMISSION_REQUIRED")
        _require(credential_id == self._credential["credential_id"], "CREDENTIAL_STALE")
        if op == "authorize":
            result = self._gates.authorize_admission(
                right_id=right["right_id"], version=version, holder_role=right["holder_role"],
                **presentation)
            # A gate-level lookup of an old ID cannot create a new authorization.
            _require(not result["duplicate"], "ADMISSION_BINDING_CONFLICT")
            self._authorization = presentation
            return

        _require(self._authorization is not None, "ADMISSION_REQUIRED")
        _require(_ident(presentation["admission_id"]) == self._authorization["admission_id"],
                 "ADMISSION_BINDING_CONFLICT")
        expires = presentation["expires_ms"]
        _require(type(expires) is int and expires == self._authorization["expires_ms"],
                 "ADMISSION_WINDOW")
        result = self._gates.consume_admission(
            presentation["consume_id"], right_id=right["right_id"], version=version,
            gate_role=presentation["gate_role"], request=presentation["request"])
        self._evidence = result["evidence"]
