# CAIN-42 — external review ledger

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

The public status of external review, kept as data rather than a footnote.

- **Attestations received: 1**
- Reviewer: **Amanda** (`Independent Reviewer (1amanda-ctrl)`)
- Reviewed at: `2026-12-07T18:21:15Z`
- Result: **PASS**
- Ed25519 public key: `yzmWfO1apIrOSmr3wGD/Xr7OGYw/6TtCX0ysUmUu3lQ=`
- Signed document: [`ATTESTATION_1AMANDA_2026-12-07.json`](ATTESTATION_1AMANDA_2026-12-07.json)
- Signature: `eJtdev9VxF3skSe5BL1hJyi5TXIVWAX3jj8t3DJTVuMZaab1QvHtqoX3Wy7OzxWlvMy+2k2alrTlXbW2KiEmAw==`

## Verified scope — read this before citing it

The attestation covers **two offline artifact repositories**:

1. `cainstudio/cain-42-algorithmic-rsi-evidence` — 3/3 packaging tests,
   34/34 standalone offline bundle verifiers, negative 1-byte tamper rejection.
2. `cainstudio/cain42-ksr81r-engine-replay` — 10/10 offline seal and
   statistical checks across seeds 1000–1007.

It **does not** cover KSR-96 or KSR-100, does **not** re-execute the withheld
engine (`cain.ksr81r.engine` remains black-box), and is **not** a real-world
benchmark result. The reviewer ran on Termux aarch64 (Python 3.14,
cryptography 51.0.0, NumPy 2.5.5) and acknowledged these limitations.

## What this does and does not establish

**Establishes:** an unaffiliated reviewer verified the offline manifests, Merkle
roots, Ed25519 seals, tamper rejection and raw statistical recomputation for the
two named repositories, and signed that finding.

**Does not establish:** independent reproduction of any experiment from source,
AGI, general RSI, Level E, or real-world generalisation. **Independent
reproductions remain 0.** A review of an offline record is not a re-run.

## Verify it

```bash
python3 verify_attestation.py ATTESTATION_1AMANDA_2026-12-07.json
python3 verify_ledger.py
```

Expected: `PASS` for the signature, then `attestations recorded: 1 / CONSISTENT`.

## History

- Requests sent: 1 public call, 2026-11-30.
- What counts: a signed `cain42.external-review.v1` attestation by a person who
  is not an author of CAIN-42 or FIRME AI CORPORATION, stating what they ran and
  what they saw. A FAIL counts.
- [ATTESTATION_TEMPLATE.json](ATTESTATION_TEMPLATE.json) — the schema.

A signed attestation is published here unedited with the reviewer's public key.
Historical pages that say “0 external reviews” were accurate when written; the
current count is 1, and this ledger is the canonical source.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · INDEPENDENT REPRODUCTIONS: 0**
