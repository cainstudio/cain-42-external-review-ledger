# CAIN-42 — external review ledger

> **An outside AI auditor ran CAIN-42's public evidence again, and the published numbers hold.** In [Scan 22](https://github.com/cainstudio/cain-42-public-evidence#external-ai-audit-scan-22-30-december-2026) on December 30, 2026, Grokbot, an external AI auditor commissioned by us, gave a PASS to 4 of 7 areas: the open-core tools, the evidence checks with the KSR records and studies, the integrity of the files, and the live pages. Overall verdict: **QUALIFIED**, not a PASS, because some of our pages misquoted the audit before it, some still named an older one, our defect register called this corrected, and we pushed changes while the audit was running. In Scan 17 the auditor's own run with fresh seeds had confirmed the five-generation result: handing on what was learned helps, in one made-up world. Recursive self-improvement is not shown, and the engine, approval gate and firewall are private, so they were not tested. Library security and the overall release are not certified. Earlier certificates apply only to the releases audited at the time. RSI: experimental. AGI: not established. **Signed verifications: 3** (Amanda, paid review; Darla Brown, [signed engine run](https://zenodo.org/records/25246277), run output not public; Grokbot, commissioned AI audit). These checks were paid, commissioned or self-declared as unaffiliated, so none of them counts as an independent scientific replication (Class E): that is open; the auditor counts 0. On record is one external reproduction (Class D): KSR-81R, signed by Darla Brown on December 15, 2026, 14 of 14 primary results, independence self-declared.


<!-- VERIFY-3MIN-QUICKSTART:BEGIN -->
## Verify All 100 Public CAIN-42 Repositories on Your Machine in Under 3 Minutes

**Don't trust screenshots or vendor claims — verify all 100 public CAIN-42 repositories yourself on your own machine in under 3 minutes.**

External reviewer Amanda (`1amanda-ctrl`, **Paid review: $500 · independence NOT ESTABLISHED**) completed a 100-repository, 165-verifier black-box offline audit on `aarch64` (`Termux`, `Python 3.14`), verifying SHA-256 manifests, Merkle roots, Ed25519 seals, tamper-rejection checks, and raw statistics:
- **Signed Audit Repo (live `main` @ `832150c`):** https://github.com/1amanda-ctrl/cain-42-3rd-party-independent-auditor-reviewer-assessment-analysis-
- **Canonical Ledger (`CONSISTENT`):** https://github.com/cainstudio/cain-42-external-review-ledger
- **Canonical Payload SHA-256:** `4a1f125a7770eba738e7525bda9817eb9671439afafb28580d5b95bdd2f1bb65`

### 2-Line Quickstart (Zero External Dependencies)

**1. Verify the canonical ledger and detached Ed25519 signature:**
```bash
git clone --depth 1 https://github.com/cainstudio/cain-42-external-review-ledger.git && cd cain-42-external-review-ledger
python3 -I verify_ledger.py
```

**2. Clone and run standalone offline verifiers across all 100 public `cainstudio` repositories (standard library only, ~40–150 s):**
```bash
git clone --depth 1 https://github.com/cainstudio/cain-42-external-review-ledger.git && cd cain-42-external-review-ledger
python3 -I verify_all_public_repos.py
```
*(Use `--dry-run` to preview the 100 repos without cloning, or `--limit 5` for a 2-second smoke test. The script emits `AUDIT_LOG.json` with exact commit pins and `EXTERNAL_REVIEW_ATTESTATION_TEMPLATE.json` in `cain42.external-review.v1` format.)*

### Submit an Independent Signed Ed25519 Attestation (PASS or FAIL)
1. Generate your own Ed25519 keypair:
   ```bash
   python3 -I verify_all_public_repos.py --generate-keypair ./reviewer_ed25519
   ```
2. Run the audit and sign your `cain42.external-review.v1` JSON with your key (declaring `independent_of_cain`, `paid_or_affiliated`, and `conflict_of_interest`):
   ```bash
   python3 -I verify_all_public_repos.py --sign-key ./reviewer_ed25519.pem \
     --reviewer-name "Your Name" --affiliation "Independent Researcher" \
     --independent true --paid-or-affiliated false
   ```
3. Publish `reviewer_ed25519.pub.pem`, `EXTERNAL_REVIEW_ATTESTATION.json`, and `AUDIT_LOG.json` in your own GitHub repository.
4. Post your repository link in **GitHub Discussion #4** (https://github.com/cainstudio/CAIN-42-Superorganism/discussions/4) or open a Pull Request to [`cainstudio/cain-42-external-review-ledger`](https://github.com/cainstudio/cain-42-external-review-ledger).

> **Independence & Scope Disclosures:** Unpaid, unaffiliated external replications hosted in the reviewer's own repository with declared independence fields, commit pins, and full execution logs are tracked separately in `LEDGER.json` (`reviewer_independence_verified: true` once unaffiliated provenance is reviewed; paid/unverified reviews remain `reviewer_independence_verified: false`). Standing disclosures remain explicit: **`AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`** (`withheld_source_live_engine_reexecutions: 0`; proprietary core engine source remains withheld; all public bundles, proofs, seals, and statistical records are open for deterministic offline replication).
<!-- VERIFY-3MIN-QUICKSTART:END -->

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
- **Reviewer independence (2026-12-08 review):** this is **NOT ESTABLISHED**; see [`REVIEW_STATUS.json`](REVIEW_STATUS.json). A signed scope is not the same as a verified independent replication.
- **Withheld-source live engine: not rerun externally** — the canonical `cain.ksr81r.engine` is private; a frozen KSR-81R snapshot was published in cain-43-independent-reproduction, which is private at the moment.
- **Signed External Runs of the Frozen KSR-81R Engine: 1** — [Darla Brown](https://zenodo.org/records/25246277), 15 December 2026 (record). The signature is valid; the logs and raw output are not public yet, and non-affiliation is self-declared. Added 16 December 2026.

`REVIEW_STATUS.json` records the independence evidence: no independence fields or commit pins in the 2026-12-07 attestation, a recently created reviewer account, forked repositories, CAIN-authored commits in the fork, and live auditor mirror artifacts at commit `832150c` (`PUBLIC_KEY.pem`, `EXTERNAL_REVIEW_ATTESTATION.json`, `AUDIT_LOG_165.json`, `README.md`; artifact completeness verified while non-affiliation remains unproven). This is a record of unproven independence, not an accusation.

## Verify

```bash
python3 verify_attestation.py ATTESTATION_1AMANDA_2026-12-08.json
python3 verify_ledger.py
```

Expected: `PASS` for the signature, then `attestations recorded: 1 / CONSISTENT`.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · SIGNED SCOPE 100/165 · INDEPENDENCE UNVERIFIED · LIVE ENGINE 0**
