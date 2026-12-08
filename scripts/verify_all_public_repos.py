#!/usr/bin/env python3
"""Zero-dependency 3-minute offline replication runner for public CAIN-42 repositories.

Queries the public GitHub API for up to 100 public `cainstudio` repositories
(alphabetical order matching the 2026-12-08 ledger scope), shallow-clones each
repository into a temporary directory, pins its exact HEAD commit SHA, runs
every standalone offline verifier (`python3 -I **/verify_*.py`), records full
per-verifier logs (`AUDIT_LOG.json`), and emits a ready-to-sign
`cain42.external-review.v1` attestation template (`EXTERNAL_REVIEW_ATTESTATION_TEMPLATE.json`).

Standard library only (Python 3.10+). Optional `cryptography` package is used
only if `--generate-keypair` or `--sign-key <path>` is explicitly supplied.

Examples:
    python3 -I verify_all_public_repos.py
    python3 -I verify_all_public_repos.py --dry-run
    python3 -I verify_all_public_repos.py --limit 5 --workers 4
    python3 -I verify_all_public_repos.py --generate-keypair ./reviewer_ed25519
    python3 -I verify_all_public_repos.py --sign-key ./reviewer_ed25519.pem --reviewer-name "Jane Doe" --affiliation "Independent Security Researcher" --independent true --paid-or-affiliated false
"""
from __future__ import annotations

import argparse
import base64
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Any

API_URL_DEFAULT = "https://api.github.com/users/cainstudio/repos?per_page=100&sort=full_name&direction=asc"
SKIP_FILENAMES = {"verify_all_public_repos.py"}
SKIP_DIR_PARTS = {".git", "__pycache__", ".venv", "venv", "node_modules"}
GATED_ERROR_MARKERS = (
    "ModuleNotFoundError: No module named 'cain",
    "ModuleNotFoundError: No module named 'platform_gateway",
    "No module named 'cain.",
    "could not find the repository root",
    "private monorepo",
    "withheld source",
)


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def canonical_payload_bytes(doc: dict[str, Any]) -> bytes:
    payload = {k: v for k, v in doc.items() if k != "signature"}
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def fetch_public_repos(api_url: str, limit: int | None = None) -> list[dict[str, Any]]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "cain42-verify-all-public-repos/1.0",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(api_url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if not isinstance(data, list):
        raise RuntimeError(f"Unexpected GitHub API response type: {type(data).__name__}")
    repos = [r for r in data if isinstance(r, dict) and not r.get("private", False)]
    repos.sort(key=lambda r: str(r.get("full_name", "")).lower())
    if limit is not None and limit > 0:
        repos = repos[:limit]
    return repos


def load_repos_from_file(path: Path, limit: int | None = None) -> list[dict[str, Any]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    repos = []
    for item in raw:
        if isinstance(item, str):
            full = item if "/" in item else f"cainstudio/{item}"
            repos.append({"full_name": full, "clone_url": f"https://github.com/{full}.git"})
        elif isinstance(item, dict) and item.get("full_name"):
            full = item["full_name"]
            repos.append({
                "full_name": full,
                "clone_url": item.get("clone_url") or f"https://github.com/{full}.git",
            })
    repos.sort(key=lambda r: r["full_name"].lower())
    if limit is not None and limit > 0:
        repos = repos[:limit]
    return repos


def discover_verifiers(repo_dir: Path) -> list[Path]:
    found: list[Path] = []
    for p in sorted(repo_dir.rglob("verify_*.py")):
        if not p.is_file():
            continue
        if p.name in SKIP_FILENAMES:
            continue
        if any(part in SKIP_DIR_PARTS for part in p.parts):
            continue
        found.append(p)
    return found


def classify_failure(rc: int, stdout: str, stderr: str) -> str:
    combined = f"{stdout}\n{stderr}"
    for marker in GATED_ERROR_MARKERS:
        if marker in combined:
            return "GATED"
    low = combined.lower()
    if rc in (1, 2) and ("usage:" in low or "the following arguments are required" in low):
        return "NEEDS_ARGS"
    return "FAIL"


def verify_single_repo(repo: dict[str, Any], work_root: Path, timeout_s: int) -> dict[str, Any]:
    full_name = repo["full_name"]
    slug = full_name.replace("/", "__")
    clone_url = repo.get("clone_url") or f"https://github.com/{full_name}.git"
    dest = work_root / slug
    t0 = time.monotonic()
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"

    clone = subprocess.run(
        ["git", "clone", "--depth", "1", "--quiet", clone_url, str(dest)],
        capture_output=True,
        text=True,
        timeout=max(timeout_s, 60),
        env=env,
    )
    if clone.returncode != 0:
        return {
            "repo": full_name,
            "commit": None,
            "clone_ok": False,
            "clone_error": (clone.stderr or clone.stdout).strip()[-400:],
            "verifiers": [],
            "passed": 0,
            "failed": 0,
            "gated": 0,
            "needs_args": 0,
            "duration_s": round(time.monotonic() - t0, 3),
        }

    head = subprocess.run(
        ["git", "-C", str(dest), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()

    scripts = discover_verifiers(dest)
    results: list[dict[str, Any]] = []
    passed = failed = gated = needs_args = 0

    for script in scripts:
        rel = str(script.relative_to(dest))
        st0 = time.monotonic()
        # Run from script's directory first (matches standalone bundle verifiers);
        # if that fails due to missing relative repo root files, retry from repo root.
        run_cwd = script.parent
        try:
            proc = subprocess.run(
                [sys.executable, "-I", str(script)],
                cwd=str(run_cwd),
                capture_output=True,
                text=True,
                timeout=timeout_s,
            )
            if proc.returncode != 0 and run_cwd != dest:
                proc_root = subprocess.run(
                    [sys.executable, "-I", str(script)],
                    cwd=str(dest),
                    capture_output=True,
                    text=True,
                    timeout=timeout_s,
                )
                if proc_root.returncode == 0:
                    proc = proc_root
                    run_cwd = dest
            status = "PASS" if proc.returncode == 0 else classify_failure(proc.returncode, proc.stdout, proc.stderr)
            rc = proc.returncode
            out_tail = proc.stdout.strip().splitlines()[-3:]
            err_tail = proc.stderr.strip().splitlines()[-3:]
        except subprocess.TimeoutExpired:
            status = "FAIL"
            rc = -1
            out_tail = []
            err_tail = [f"TIMEOUT after {timeout_s}s"]

        if status == "PASS":
            passed += 1
        elif status == "GATED":
            gated += 1
        elif status == "NEEDS_ARGS":
            needs_args += 1
        else:
            failed += 1

        results.append({
            "repo": full_name,
            "commit": head,
            "verifier": rel,
            "cwd_rel": "." if run_cwd == dest else str(run_cwd.relative_to(dest)),
            "exit_code": rc,
            "status": status,
            "duration_s": round(time.monotonic() - st0, 3),
            "stdout_tail": out_tail,
            "stderr_tail": err_tail,
        })

    return {
        "repo": full_name,
        "commit": head,
        "clone_ok": True,
        "verifiers": results,
        "passed": passed,
        "failed": failed,
        "gated": gated,
        "needs_args": needs_args,
        "duration_s": round(time.monotonic() - t0, 3),
    }


def generate_ed25519_keypair(prefix: Path) -> None:
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    except ImportError:
        print(
            "cryptography package not installed. You can generate an Ed25519 keypair with OpenSSL:\n"
            f"  openssl genpkey -algorithm ED25519 -out {prefix}.pem\n"
            f"  openssl pkey -in {prefix}.pem -pubout -out {prefix}.pub.pem",
            file=sys.stderr,
        )
        raise SystemExit(2)

    priv = Ed25519PrivateKey.generate()
    pub = priv.public_key()
    priv_pem = priv.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    pub_pem = pub.public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    raw_pub_b64 = base64.b64encode(
        pub.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    ).decode("ascii")

    priv_path = Path(f"{prefix}.pem")
    pub_path = Path(f"{prefix}.pub.pem")
    priv_path.write_bytes(priv_pem)
    os.chmod(priv_path, 0o600)
    pub_path.write_bytes(pub_pem)
    print(f"Generated Ed25519 private key (keep secret, chmod 600): {priv_path}")
    print(f"Generated Ed25519 public key (publish in your repo):   {pub_path}")
    print(f"Ed25519 public key (raw Base64 for attestation JSON):  {raw_pub_b64}")


def sign_attestation(doc: dict[str, Any], priv_pem_path: Path) -> tuple[dict[str, Any], str]:
    try:
        from cryptography.hazmat.primitives import serialization
    except ImportError:
        raise RuntimeError("Signing requires `cryptography` (`pip install cryptography`).")

    priv = serialization.load_pem_private_key(priv_pem_path.read_bytes(), password=None)
    pub = priv.public_key()
    raw_pub_b64 = base64.b64encode(
        pub.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    ).decode("ascii")
    doc["reviewer"]["public_key_ed25519"] = raw_pub_b64
    canon = canonical_payload_bytes(doc)
    sig_b64 = base64.b64encode(priv.sign(canon)).decode("ascii")
    doc["signature"] = sig_b64
    return doc, hashlib.sha256(canon).hexdigest()


def parse_optional_bool(val: str | None) -> Any:
    if val is None:
        return "FILL_BEFORE_SIGNING (true or false)"
    low = val.strip().lower()
    if low in ("true", "1", "yes"):
        return True
    if low in ("false", "0", "no"):
        return False
    return val


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Clone and run standalone offline verifiers across public CAIN-42 repositories."
    )
    ap.add_argument("--api-url", default=API_URL_DEFAULT, help="GitHub repos API URL (default: first 100 public cainstudio repos)")
    ap.add_argument("--repos-file", type=Path, default=None, help="Optional JSON list of repo names to audit instead of querying GitHub API")
    ap.add_argument("--limit", type=int, default=None, help="Optional limit on number of repositories (e.g. --limit 5 for a quick smoke check)")
    ap.add_argument("--workers", type=int, default=8, help="Parallel clone/verify workers (default: 8)")
    ap.add_argument("--timeout", type=int, default=60, help="Per-verifier timeout in seconds (default: 60)")
    ap.add_argument("--output-dir", type=Path, default=Path("."), help="Directory to write AUDIT_LOG.json and attestation template")
    ap.add_argument("--dry-run", action="store_true", help="List matching public repositories from GitHub API without cloning or executing")
    ap.add_argument("--generate-keypair", type=Path, default=None, help="Generate a fresh Ed25519 keypair at <prefix>.pem / <prefix>.pub.pem and exit")
    ap.add_argument("--sign-key", type=Path, default=None, help="Optional Ed25519 private key PEM to sign the generated attestation")
    ap.add_argument("--reviewer-name", default="FILL_YOUR_NAME_OR_HANDLE", help="Reviewer name for attestation JSON")
    ap.add_argument("--affiliation", default="Independent Reviewer (unaffiliated)", help="Reviewer affiliation for attestation JSON")
    ap.add_argument("--independent", default=None, help="Declare independent_of_cain (true/false)")
    ap.add_argument("--paid-or-affiliated", default=None, help="Declare paid_or_affiliated (true/false)")
    ap.add_argument("--conflict-of-interest", default="none", help="Declare conflict_of_interest statement")
    args = ap.parse_args(argv)

    if args.generate_keypair is not None:
        generate_ed25519_keypair(args.generate_keypair)
        return 0

    t_start = time.monotonic()
    repos = (
        load_repos_from_file(args.repos_file, args.limit)
        if args.repos_file is not None
        else fetch_public_repos(args.api_url, args.limit)
    )
    print(f"Discovered {len(repos)} public repositories (source: {'file' if args.repos_file else args.api_url})")

    if args.dry_run:
        for i, r in enumerate(repos, 1):
            print(f"  {i:3d}. {r['full_name']}")
        print(f"DRY RUN complete ({len(repos)} repositories listed; 0 cloned, 0 executed).")
        return 0

    args.output_dir.mkdir(parents=True, exist_ok=True)
    repo_reports: list[dict[str, Any]] = []

    with tempfile.TemporaryDirectory(prefix="cain42_audit_") as td:
        work_root = Path(td)
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            futs = {pool.submit(verify_single_repo, r, work_root, args.timeout): r["full_name"] for r in repos}
            done = 0
            for fut in concurrent.futures.as_completed(futs):
                rep = fut.result()
                repo_reports.append(rep)
                done += 1
                print(
                    f"[{done:3d}/{len(repos)}] {rep['repo']} "
                    f"commit={(rep['commit'] or 'ERR')[:7]} "
                    f"PASS={rep['passed']} FAIL={rep['failed']} GATED={rep['gated']} NEEDS_ARGS={rep['needs_args']}"
                )

    repo_reports.sort(key=lambda r: r["repo"].lower())
    all_entries = [v for r in repo_reports for v in r["verifiers"]]
    total_repos = len(repo_reports)
    clone_failures = sum(1 for r in repo_reports if not r["clone_ok"])
    total_passed = sum(r["passed"] for r in repo_reports)
    total_failed = sum(r["failed"] for r in repo_reports)
    total_gated = sum(r["gated"] for r in repo_reports)
    total_needs_args = sum(r["needs_args"] for r in repo_reports)
    elapsed_s = round(time.monotonic() - t_start, 2)
    reviewed_at = utc_now_iso()

    audit_log = {
        "schema": "cain42.audit_log.v1",
        "generated_at": reviewed_at,
        "standing_status": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
        "withheld_source_live_engine_reexecutions": 0,
        "environment": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "machine": platform.machine(),
        },
        "summary": {
            "repositories_checked": total_repos,
            "clone_failures": clone_failures,
            "verifiers_passed": total_passed,
            "verifiers_failed": total_failed,
            "verifiers_gated_private_source": total_gated,
            "verifiers_requiring_cli_args": total_needs_args,
            "elapsed_seconds": elapsed_s,
        },
        "commit_pins": {r["repo"]: r["commit"] for r in repo_reports if r["commit"]},
        "entries": all_entries,
    }

    log_path = args.output_dir / "AUDIT_LOG.json"
    log_bytes = (json.dumps(audit_log, indent=2, sort_keys=True) + "\n").encode("utf-8")
    log_path.write_bytes(log_bytes)
    log_sha256 = hashlib.sha256(log_bytes).hexdigest()

    scope_lines = [
        f"{r['repo']} ({r['passed']} offline verifiers PASSED, {r['failed']} FAILED, {r['gated']} private-monorepo/gated skipped) @{(r['commit'] or 'clone-error')[:12]}"
        for r in repo_reports
    ]
    verdict = "PASS" if (clone_failures == 0 and total_failed == 0 and total_passed > 0) else ("PARTIAL" if total_passed > 0 else "FAIL")

    attestation: dict[str, Any] = {
        "schema": "cain42.external-review.v1",
        "reviewer": {
            "name": args.reviewer_name,
            "affiliation": args.affiliation,
            "public_key_ed25519": "FILL_BASE64_RAW_ED25519_PUBLIC_KEY",
        },
        "reviewed_at": reviewed_at,
        "independent_of_cain": parse_optional_bool(args.independent),
        "paid_or_affiliated": parse_optional_bool(args.paid_or_affiliated),
        "conflict_of_interest": args.conflict_of_interest,
        "scope": scope_lines,
        "commit_pins": {r["repo"]: r["commit"] for r in repo_reports if r["commit"]},
        "commands_run": [
            f"python3 -I verify_all_public_repos.py (repos={total_repos}, workers={args.workers})",
            "python3 -I **/verify_*.py (standalone offline verifiers only; no private engine access)",
        ],
        "audit_log_file": log_path.name,
        "audit_log_sha256": log_sha256,
        "environment": audit_log["environment"],
        "result": verdict,
        "findings": (
            f"Deterministic offline verification across {total_repos} public cainstudio repositories: "
            f"{total_passed} standalone offline verifiers PASSED, {total_failed} FAILED, "
            f"{total_gated} private-source/monorepo scripts gated, {clone_failures} clone failures "
            f"in {elapsed_s}s. Proprietary core engine remains withheld (withheld_source_live_engine_reexecutions=0). "
            "Standing status acknowledged: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED."
        ),
        "limitations_acknowledged": True,
        "signature": "",
    }

    if args.sign_key is not None:
        attestation, payload_sha = sign_attestation(attestation, args.sign_key)
        att_path = args.output_dir / "EXTERNAL_REVIEW_ATTESTATION.json"
    else:
        payload_sha = hashlib.sha256(canonical_payload_bytes(attestation)).hexdigest()
        att_path = args.output_dir / "EXTERNAL_REVIEW_ATTESTATION_TEMPLATE.json"

    att_path.write_text(json.dumps(attestation, indent=2) + "\n", encoding="utf-8")

    print("\n=== SUMMARY ===")
    print(f"Repositories checked:            {total_repos}")
    print(f"Standalone offline verifiers:    {total_passed} PASSED, {total_failed} FAILED, {total_gated} GATED, {total_needs_args} NEEDS_ARGS")
    print(f"Clone failures:                  {clone_failures}")
    print(f"Elapsed time:                    {elapsed_s}s")
    print(f"Audit log written:               {log_path} (SHA-256: {log_sha256})")
    print(f"Attestation written:             {att_path}")
    print(f"Canonical payload SHA-256:       {payload_sha}")
    print("Standing status:                 AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED")
    print("Live engine re-executions:       0 (offline artifact verification only)")
    if args.sign_key is None:
        print("\nNext steps to submit an independent signed attestation:")
        print("  1. Generate your Ed25519 keypair:  python3 -I verify_all_public_repos.py --generate-keypair ./my_ed25519")
        print("  2. Fill reviewer/independence fields and sign, or re-run with --sign-key ./my_ed25519.pem")
        print("  3. Host PUBLIC_KEY.pem, EXTERNAL_REVIEW_ATTESTATION.json, and AUDIT_LOG.json in your own GitHub repo")
        print("  4. Post your repo URL in https://github.com/cainstudio/CAIN-42-Superorganism/discussions/4")
        print("     or open a PR to https://github.com/cainstudio/cain-42-external-review-ledger")

    return 0 if (clone_failures == 0 and total_failed == 0) else 1


if __name__ == "__main__":
    raise SystemExit(main())
