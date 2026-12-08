# CAIN-42 — external review ledger

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

The public status of external review, kept as data rather than a footnote.

- **Attestations received: 1** (Ed25519 signature verified; reviewer independence **not established**)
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

- **Signed Scoped Attestations: 1** — Amanda (signature verified; independence not established) (`1amanda-ctrl`),
  Ed25519 public key `yzmWfO1apIrOSmr3wGD/Xr7OGYw/6TtCX0ysUmUu3lQ=`,
  `cain42.external-review.v1` signature verified in
  `cainstudio/cain-42-external-review-ledger`.
- **Signer-Reported Offline Artifact & Statistical Run: 1** (independence unverified) — the signer reports a full
  deterministic recomputation of SHA-256 manifests, Merkle roots, bundle
  Ed25519 signatures, active tamper rejection, and raw experimental statistics
  across `cainstudio/cain-42-algorithmic-rsi-evidence` (`3/3` packaging,
  `34/34` standalone bundle verifiers, `10/12` active 1-byte tamper rejection)
  and `cainstudio/cain42-ksr81r-engine-replay` (`10/10` offline seal and
  statistical checks across seeds `1000–1007`, `15/16` deterministic arms
  bit-identical). That is **47 deterministic verification and statistical
  recomputation checks**, plus the tamper test.
- **Withheld-Source Live Engine Re-Executions: 0** — the canonical
  `cain.ksr81r.engine` remains private, but a frozen KSR-81R snapshot is now
  published under a non-commercial Research Reproduction License in
  `cainstudio/cain-43-independent-reproduction`. That exception exists precisely
  to make a live external execution possible. As of this record, no unaffiliated
  researcher has executed it: the live count remains **0**. External review of
  `KSR-96`/`KSR-100` and broad real-world benchmark generalisation also remain
  open.
- **Standing Scientific Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL ·
  LEVEL E: NOT ESTABLISHED`.

The middle tier is a **signer-reported** run, not an observed one. The attestation
says the checks were executed on an `aarch64` Termux environment, but the signed
record contains no package or upstream commit pins, omits the template's
`independent_of_cain` / `paid_or_affiliated` / `conflict_of_interest` fields, and
the `1amanda-ctrl` account's public repositories are forks of `cainstudio`
repositories. Verified independent replications therefore remain **0**. It is also
not a live engine re-run, and it is not a broad real-world benchmark result.

## Independent reproduction package — KSR-81R (published, no result yet)

On 2026-12-08 CAIN published
[`cainstudio/cain-43-independent-reproduction`](https://github.com/cainstudio/cain-43-independent-reproduction),
a standalone kit containing:

- the frozen KSR-81R engine snapshot, pinned by SHA-256;
- the complete sealed reference record, including all 40 raw seed files;
- a machine-readable preregistration with 14 claims, effect floors, Holm correction
  and tolerances;
- an independent evaluator that imports no CAIN engine or scorer code;
- an 11-case adversarial rejection suite;
- a researcher-signed attestation format whose verifier rejects known CAIN keys;
- install instructions for x86_64, ARM64, Termux and clean containers.

It takes 6–12 minutes on four cores, needs no network, no API keys and no model
weights. The open invitation is
[issue #1](https://github.com/cainstudio/cain-43-independent-reproduction/issues/1).

**No unaffiliated researcher has accepted or executed it at the time of this
record.** An internal packaging test by CAIN reproduced 14/14 primary claims and
0/15 deterministic-arm mismatches, but it is not independent and is not counted.

```json
{
  "package": "cainstudio/cain-43-independent-reproduction",
  "status": "published; invitation open; no external result",
  "independent_live_engine_reproductions": 0,
  "independent_scientific_replications": 0
}
```

## Independence caveat (read before citing the count)

The signature is valid. Independence is **not established**:

- the attestation omits `independent_of_cain`, `paid_or_affiliated` and
  `conflict_of_interest`, which the published template requires;
- it contains no package/upstream commit hashes, so the reviewed commits cannot
  be pinned from the signed record;
- `1amanda-ctrl` was created on 2026-12-07 and its four public repositories are
  forks of `cainstudio` repositories; the review kit's commits are authored by
  `CAIN-42 <noreply@cainstudio.online>`; the 3rd-party-auditor repository is empty.

This is a statement that independence is unproven, not an accusation of bad faith.
Canonical machine-readable status: `REVIEW_STATUS.json`.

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
