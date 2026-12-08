#!/usr/bin/env python3
import base64, json, sys
from pathlib import Path

d = json.loads(Path(__file__).with_name("LEDGER.json").read_text())
n = len(d["attestations"])
print(f"attestations recorded: {n}")
ok = (n == d["count"])
if not ok:
    print("LEDGER COUNT MISMATCH")

# The recorded payload hash and check total must match the current signed document.
import hashlib, re
cur = d["attestations"][0]
body = json.dumps({k: v for k, v in cur.items() if k != "signature"}, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
total = sum(int(re.search(r"\((\d+) offline verifiers", s).group(1)) for s in cur["scope"])
status = json.loads(Path(__file__).with_name("REVIEW_STATUS.json").read_text())
for name, good in (
    ("canonical payload SHA-256", hashlib.sha256(body).hexdigest() == d["canonical_payload_sha256"] == d["payload_sha256"] == status["attestation"]["canonical_payload_sha256"]),
    (f"signed scope: {len(cur['scope'])} repositories, {total} verifiers", (len(cur["scope"]), total) == (d["signed_scope_repositories"], d["verified_checks"]["standalone_offline_verifiers_passed"]) and total == status["tiers"]["verified_checks"]),
):
    print(f"{name}: {'PASS' if good else 'FAIL'}")
    ok = ok and good

# Verify every detached Ed25519 signature when the dependency is available.
try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    for i, a in enumerate(d["attestations"]):
        payload = {k: v for k, v in a.items() if k != "signature"}
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
        try:
            Ed25519PublicKey.from_public_bytes(
                base64.b64decode(a["reviewer"]["public_key_ed25519"])
            ).verify(base64.b64decode(a["signature"]), canonical)
            print(f"signature[{i}] {a['reviewer']['name']} ({a['reviewer']['affiliation']}): PASS")
        except Exception as e:
            print(f"signature[{i}] FAIL: {type(e).__name__}: {e}")
            ok = False
except ImportError:
    print("SIGNATURES NOT CHECKED (cryptography unavailable)")

print("CONSISTENT" if ok else "INCONSISTENT")
sys.exit(0 if ok else 1)
