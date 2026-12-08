#!/usr/bin/env python3
"""Verify one detached Ed25519 attestation against its canonical payload.

usage: python3 verify_attestation.py ATTESTATION.json
"""
import base64, json, sys
from pathlib import Path

def canonical(doc):
    payload = {k: v for k, v in doc.items() if k != "signature"}
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")

def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("ATTESTATION_1AMANDA_2026-12-07.json")
    doc = json.loads(path.read_text())
    pub = doc["reviewer"]["public_key_ed25519"]
    sig = doc["signature"]
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(base64.b64decode(pub)).verify(base64.b64decode(sig), canonical(doc))
        print(f"PASS: {path} | reviewer={doc['reviewer']['affiliation']} | reviewed_at={doc['reviewed_at']} | result={doc['result']}")
        return 0
    except Exception as e:
        print(f"FAIL: {path} | {type(e).__name__}: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
