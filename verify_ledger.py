#!/usr/bin/env python3
import json, sys
from pathlib import Path
d = json.loads(Path(__file__).with_name("LEDGER.json").read_text())
n = len(d["attestations"])
print(f"attestations recorded: {n}")
print("CONSISTENT" if n == d["count"] else "LEDGER COUNT MISMATCH")
sys.exit(0 if n == d["count"] else 1)
