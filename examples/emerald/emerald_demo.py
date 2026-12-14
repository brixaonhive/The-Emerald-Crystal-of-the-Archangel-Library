"""Emerald Crystal synthetic continuity demo. No files or credentials are read."""
import hashlib
import json
import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROUNDS = 1000
FIXTURE = ("Emerald demo fixture: exact bytes matter.\r\n" * 4).encode("utf-8")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def recover(replicas, expected_sha256):
    """Return the first exact candidate, or None when evidence is missing."""
    return next(
        (item for item in replicas if item is not None and sha256(item) == expected_sha256),
        None,
    )


def run():
    expected = sha256(FIXTURE)
    state = FIXTURE
    rejected = 0
    for generation in range(ROUNDS):
        cipher = AESGCM(AESGCM.generate_key(bit_length=256))
        nonce = os.urandom(12)
        aad = b"emerald-demo-v1:" + generation.to_bytes(8, "big")
        sealed = cipher.encrypt(nonce, state, aad)
        state = cipher.decrypt(nonce, sealed, aad)
        if state != FIXTURE:
            raise RuntimeError("restored bytes differ")
        changed = sealed[:-1] + bytes([sealed[-1] ^ 1])
        try:
            cipher.decrypt(nonce, changed, aad)
        except InvalidTag:
            rejected += 1
        else:
            raise RuntimeError("altered ciphertext was accepted")
    if recover([None, b"changed", state], expected) != FIXTURE:
        raise RuntimeError("valid replica was not recovered")
    if recover([None, b"changed"], expected) is not None:
        raise RuntimeError("loss reported as recovery")
    return {
        "mode": "synthetic-only",
        "fixture_sha256": expected,
        "restored_sha256": sha256(state),
        "rounds": ROUNDS,
        "altered_ciphertexts_rejected": rejected,
        "replica_recovery": "EXACT",
        "no_valid_replica": "UNKNOWN",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
