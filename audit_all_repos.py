#!/usr/bin/env python3
"""Run every offline verifier in every public cainstudio repository and log what happened.

  python3 audit_all_repos.py run                 # start, or continue after a stop
  python3 audit_all_repos.py run --retry         # also try failed clones again
  python3 audit_all_repos.py summary             # show the counts
  python3 audit_all_repos.py sign --key KEY.pem  # write the signed attestation (asks questions)

What it does:
  * gets the full repository list from GitHub (every page) and freezes it in repos.json
  * clones each repository, records the exact commit ID, runs every verify*.py with python3 -I
  * appends every result to audit_log.jsonl, passes and failures alike, then deletes the clone
Nothing is skipped silently. Only exit code 0 counts as PASS.

It runs code from those repositories on your device. Verifiers get a clean environment and an
empty home folder, so your tokens are not passed to them, but this is not a sandbox.
Run it on a device or account that holds nothing sensitive. Needs: git, python3, cryptography, numpy.
"""
import argparse, base64, collections, datetime, hashlib, json, os, platform, re, shutil
import signal, subprocess, sys, tempfile, urllib.request
from pathlib import Path

OWNER = "cainstudio"
OUTPUT_CAP = 200_000
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv"}


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fetch_repos():
    names, page = [], 1
    while True:
        url = f"https://api.github.com/users/{OWNER}/repos?per_page=100&sort=full_name&page={page}"
        req = urllib.request.Request(url, headers={"User-Agent": "repo-audit"})
        with urllib.request.urlopen(req, timeout=60) as r:
            batch = json.load(r)
        names += [x["name"] for x in batch]
        if len(batch) < 100:
            return sorted(set(names))
        page += 1


def clean_env(home):
    keep = ("PATH", "PREFIX", "LD_PRELOAD", "LD_LIBRARY_PATH", "LANG", "ANDROID_ROOT", "ANDROID_DATA")
    env = {k: os.environ[k] for k in keep if k in os.environ}
    return {**env, "HOME": str(home), "TMPDIR": str(home), "GIT_TERMINAL_PROMPT": "0", "GIT_LFS_SKIP_SMUDGE": "1"}


def execute(cmd, cwd, env, timeout):
    """Return (exit code or None on timeout, output). Kills the whole process group on timeout."""
    with tempfile.TemporaryFile() as out:
        p = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=out,
                             stderr=subprocess.STDOUT, start_new_session=True)
        try:
            code = p.wait(timeout)
        except BaseException as e:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            if not isinstance(e, subprocess.TimeoutExpired):
                raise
            code = None
        out.seek(0)
        return code, out.read()


def launch_args(f, code, text):
    """Arguments for a verifier that stopped because it was started without any; otherwise none."""
    if code in (0, None) or not ("usage:" in text.lower() or ("IndexError" in text and "argv" in text)):
        return []
    key = f.parent / "public_key.txt"
    if (f.parent / "run.json").is_file() and key.is_file():     # signed-sample layout, as its report.md says
        return ["run.json", "--pinned-key", key.read_text().strip()]
    return ["."]


def audit_repo(name, work, timeout):
    rec = {"repo": f"{OWNER}/{name}", "started_at": now(), "commit": None, "status": "DONE", "checks": []}
    box = Path(tempfile.mkdtemp(dir=work))
    home, repo = box / "home", box / "repo"
    home.mkdir()
    env = clean_env(home)
    try:
        code, out = execute(["git", "clone", "-q", "--depth", "1", f"https://github.com/{OWNER}/{name}.git", str(repo)],
                            box, env, 1800)
        if code != 0:
            rec["status"], rec["clone_error"] = "CLONE_FAILED", out.decode("utf-8", "replace")[-2000:].replace(str(box), "<work>")
            return rec
        code, out = execute(["git", "rev-parse", "HEAD"], repo, env, 60)
        if code != 0:
            rec["status"] = "EMPTY_REPOSITORY"
            return rec
        rec["commit"] = out.decode().strip()
        files = sorted(p for p in repo.rglob("verify*.py")
                       if p.is_file() and not p.is_symlink() and not SKIP_DIRS & set(p.relative_to(repo).parts))
        for f in files:
            t0, args, first = datetime.datetime.now(), [], None
            code, out = execute([sys.executable, "-I", str(f)], f.parent, env, timeout)
            args = launch_args(f, code, out.decode("utf-8", "replace"))
            if args:    # it only stopped because it wants arguments: one more run, first attempt recorded
                first = {"exit_code": code, "output_tail": out.decode("utf-8", "replace")[-500:].replace(str(box), "<work>")}
                code, out = execute([sys.executable, "-I", str(f), *args], f.parent, env, timeout)
            text = out.decode("utf-8", "replace")
            rec["checks"].append({
                "verifier": str(f.relative_to(repo)), "args": args, "run_without_args": first,
                "kind": "packaging" if f.name == "verify_packaging.py" else "other",
                "verifier_sha256": hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else None,
                "exit_code": code, "status": "PASS" if code == 0 else "TIMEOUT" if code is None else "FAIL",
                "seconds": round((datetime.datetime.now() - t0).total_seconds(), 2),
                "output_sha256": hashlib.sha256(out).hexdigest(), "output_truncated": len(text) > OUTPUT_CAP,
                "output": text[:OUTPUT_CAP].replace(str(box), "<work>")})
        return rec
    finally:
        rec["finished_at"] = now()
        shutil.rmtree(box, ignore_errors=True)


def load(out):
    """The last record for each repository; earlier attempts stay in the log."""
    log, last = out / "audit_log.jsonl", {}
    if log.exists():
        for line in log.read_text().splitlines():
            try:
                r = json.loads(line)
            except ValueError:      # half-written line after a crash: that repository runs again
                continue
            last[r["repo"]] = r
    return last


def summarize(out):
    frozen = json.loads((out / "repos.json").read_text())
    last = load(out)
    checks = [c for r in last.values() for c in r["checks"]]
    count = collections.Counter(c["status"] for c in checks)
    return {
        "repositories_listed": len(frozen["repos"]), "repositories_processed": len(last),
        "repositories_by_status": dict(collections.Counter(r["status"] for r in last.values())),
        "repositories_without_a_verifier": sum(r["status"] == "DONE" and not r["checks"] for r in last.values()),
        "checks_run": len(checks), "passed": count["PASS"], "failed": count["FAIL"], "timed_out": count["TIMEOUT"],
        "passed_packaging_only": sum(c["status"] == "PASS" and c["kind"] == "packaging" for c in checks),
        "passed_other": sum(c["status"] == "PASS" and c["kind"] == "other" for c in checks),
        "complete": len(last) == len(frozen["repos"])}


def cmd_run(a):
    a.out.mkdir(parents=True, exist_ok=True)
    listing = a.out / "repos.json"
    if not listing.exists():
        repos = fetch_repos()
        listing.write_text(json.dumps({"listed_at": now(), "owner": OWNER, "count": len(repos), "repos": repos}, indent=1))
    repos = json.loads(listing.read_text())["repos"]
    last = load(a.out)
    todo = [r for r in repos if f"{OWNER}/{r}" not in last
            or (a.retry and last[f"{OWNER}/{r}"]["status"] == "CLONE_FAILED")]
    print(f"{len(repos)} repositories listed, {len(todo)} to do")
    work = a.out / "work"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir()
    log = a.out / "audit_log.jsonl"
    if log.exists() and log.read_bytes()[-1:] not in (b"", b"\n"):
        with log.open("a") as f:
            f.write("\n")
    for i, name in enumerate(todo[:a.limit], 1):
        rec = audit_repo(name, work.resolve(), a.timeout)
        with log.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        n = collections.Counter(c["status"] for c in rec["checks"])
        print(f"[{i}/{len(todo)}] {name}: {rec['status']} pass={n['PASS']} fail={n['FAIL']} timeout={n['TIMEOUT']}", flush=True)
    shutil.rmtree(work, ignore_errors=True)
    cmd_summary(a)


def cmd_summary(a):
    s = summarize(a.out)
    (a.out / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
    print(json.dumps(s, indent=1))


def ask(question):
    while True:
        v = input(question + "\n> ").strip()
        if v:
            return v


def cmd_sign(a):
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat, load_pem_private_key
    s = summarize(a.out)
    if not s["complete"]:
        sys.exit("Not finished: some repositories have not been processed. Use 'run' first.")
    key = load_pem_private_key(a.key.read_bytes(), None)
    pub = base64.b64encode(key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)).decode()
    print(json.dumps(s, indent=1), "\n\nAnswer truthfully. The answers are published with your signature.\n")
    name = ask("Your name or handle:")
    disclosure = {
        "ran_the_checks_myself": ask("Did you run these checks yourself, on your own device? (yes/no, details)"),
        "account_control": ask("Who controls the GitHub account and the signing key?"),
        "payment": ask("Were you paid or promised anything for this? (amount, by whom, or none)"),
        "relationship": ask("Your relationship to the CAIN-42 founder or company (none / friend / family / other):")}
    scope = []
    for repo, r in sorted(load(a.out).items()):
        ok = sum(c["status"] == "PASS" for c in r["checks"])
        scope.append(f"{repo} ({ok} offline verifiers PASSED, {len(r['checks']) - ok} not passed) {r['status']} @ {r['commit']}")
    allok = s["failed"] == s["timed_out"] == 0 and set(s["repositories_by_status"]) == {"DONE"}
    att = {
        "schema": "cain42.external-review.v1",
        "reviewer": {"name": name, "affiliation": disclosure["relationship"], "public_key_ed25519": pub},
        "reviewed_at": now(), "scope": scope, "commands_run": ["python3 audit_all_repos.py run"],
        "result": "PASS" if allok else "PARTIAL", "findings": s, "disclosure": disclosure,
        "environment": f"{platform.system()} {platform.machine()}, Python {platform.python_version()}",
        "files_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
                         for f in (a.out / "audit_log.jsonl", a.out / "repos.json", Path(__file__))},
        "limitations": "Runs the verifiers shipped by the publisher. Packaging checks only confirm that basic files exist "
                       "and that any declared hashes match. A PASS shows the records are intact, not that the research claims are true.",
        "limitations_acknowledged": True}
    body = json.dumps(att, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    att["signature"] = base64.b64encode(key.sign(body)).decode()
    target = a.out / "EXTERNAL_REVIEW_ATTESTATION.json"
    target.write_text(json.dumps(att, indent=1) + "\n")
    print(f"\nResult: {att['result']}\nPayload SHA-256: {hashlib.sha256(body).hexdigest()}\nWrote {target}\n"
          "Publish it with audit_log.jsonl, repos.json and this script. Never publish the private key.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["run", "summary", "sign"])
    p.add_argument("--out", type=Path, default=Path("cain42-audit"))
    p.add_argument("--timeout", type=int, default=600, help="seconds allowed per verifier")
    p.add_argument("--limit", type=int, help="stop after this many repositories (continue later)")
    p.add_argument("--retry", action="store_true", help="try failed clones again")
    p.add_argument("--key", type=Path, help="Ed25519 private key, PEM")
    a = p.parse_args()
    if a.command == "sign" and not a.key:
        p.error("sign needs --key")
    {"run": cmd_run, "summary": cmd_summary, "sign": cmd_sign}[a.command](a)


if __name__ == "__main__":
    main()
