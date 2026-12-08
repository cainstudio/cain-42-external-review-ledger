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

## The three-tier status (do not collapse these)

- **External Reviewer Attestations Verified: 1** — Amanda (`1amanda-ctrl`),
  Ed25519 public key `yzmWfO1apIrOSmr3wGD/Xr7OGYw/6TtCX0ysUmUu3lQ=`,
  `cain42.external-review.v1` signature verified in
  `cainstudio/cain-42-external-review-ledger`.
- **Independent Offline Artifact & Statistical Replications: 1** — Full
  deterministic recomputation of SHA-256 manifests, Merkle roots, bundle
  Ed25519 signatures, active tamper rejection, and raw experimental statistics
  across `cainstudio/cain-42-algorithmic-rsi-evidence` (`3/3` packaging,
  `34/34` standalone bundle verifiers, `10/12` active 1-byte tamper rejection)
  and `cainstudio/cain42-ksr81r-engine-replay` (`10/10` offline seal and
  statistical checks across seeds `1000–1007`, `15/16` deterministic arms
  bit-identical). That is **47 deterministic verification and statistical
  recomputation checks**, plus the tamper test.
- **Withheld-Source Live Engine Re-Executions: 0** — `cain.ksr81r.engine`
  remains withheld per the black-box verification scope. Live source
  re-execution (`replay_ksr81r.py`), external review of `KSR-96`/`KSR-100`, and
  broad real-world benchmark generalisation remain open.
- **Standing Scientific Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL ·
  LEVEL E: NOT ESTABLISHED`.

The middle tier is real work, not a reading exercise: the reviewer executed the
checks from scratch on an independent `aarch64` environment. It is also not a
live engine re-run, and it is not a broad real-world benchmark result.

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
