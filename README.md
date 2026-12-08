# CAIN-42 — external review ledger

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

The public status of external review, kept as data rather than a footnote.

## Signed attestation — scope expanded

- **Signed attestations recorded: 1** (current), plus the preserved 2026-12-07 original.
- Reviewer: **Amanda** (`1amanda-ctrl`) · **Paid review ($500)**
- Current reviewed_at: **2026-12-08T03:31:00Z**, result **PASS**
- **Signed scope: 100 public cainstudio repositories; 165 standalone offline verifiers PASSED; 3 private-source/monorepo scripts gated.**
- Coverage: 100 of the 880 public cainstudio repositories listed on 2026-12-08 (the first 100 alphabetically, cain-42-a75-001 to cain-42-audit-docs).
- Canonical payload SHA-256: `4a1f125a7770eba738e7525bda9817eb9671439afafb28580d5b95bdd2f1bb65`
- Ed25519 public key: `yzmWfO1apIrOSmr3wGD/Xr7OGYw/6TtCX0ysUmUu3lQ=`
- Current signed document: [`ATTESTATION_1AMANDA_2026-12-08.json`](ATTESTATION_1AMANDA_2026-12-08.json)
- Original signed document: [`ATTESTATION_1AMANDA_2026-12-07.json`](ATTESTATION_1AMANDA_2026-12-07.json) (preserved, superseded in the current ledger)

## The three-tier status — do not collapse these

- **External Reviewer Attestations Verified: 1** — signature valid for the 2026-12-08 document.
- **Signed Offline Artifact & Statistical Replication: 1** — the signed scope claims 100 repositories and 165 offline verifiers PASSED. **Verified offline checks recorded: 165** (signer-reported).
- **Verified Independent Offline Replications: 0** — reviewer independence is **NOT ESTABLISHED**; see [`REVIEW_STATUS.json`](REVIEW_STATUS.json). A signed scope is not the same as a verified independent replication.
- **Withheld-Source Live Engine Re-Executions: 0** — the canonical `cain.ksr81r.engine` is private; a frozen KSR-81R snapshot is published in [cain-43-independent-reproduction](https://github.com/cainstudio/cain-43-independent-reproduction). No outside party has run it.

`REVIEW_STATUS.json` records the independence evidence: no independence fields or commit pins in the 2026-12-07 attestation, a recently created reviewer account, forked repositories, CAIN-authored commits in the fork, and an empty auditor repository. This is a record of unproven independence, not an accusation.

## Verify

```bash
python3 verify_attestation.py ATTESTATION_1AMANDA_2026-12-08.json
python3 verify_ledger.py
```

Expected: `PASS` for the signature, then `attestations recorded: 1 / CONSISTENT`.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · SIGNED SCOPE 100/165 · INDEPENDENCE UNVERIFIED · LIVE ENGINE 0**
