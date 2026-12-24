"""Check that the saved run-1 counts still give the published diagnosis.

Run from the repository root:  python tests/test_reproduce.py
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "B_Q_quantum_ZPE" / "diagnose_run1.py"
COUNTS = ROOT / "B_Q_quantum_ZPE" / "Data" / "raw_counts_real.json"

# Published in B_Q_quantum_ZPE/README.md
EXPECTED = {"exact_H": 752.2, "exact_D": 578.1, "exact_diff": 174.1, "main_diff_x1": 171.9}
TOL = 0.5

out = subprocess.run([sys.executable, str(SCRIPT), str(COUNTS)],
                     capture_output=True, text=True, check=True).stdout
print(out)

num = lambda p: float(re.search(p, out).group(1))
got = {
    "exact_H": num(r"exact \(cm\^-1\): H ([\d.]+)"),
    "exact_D": num(r"D ([\d.]+)  diff"),
    "exact_diff": num(r"diff ([\d.]+)"),
    "main_diff_x1": num(r"main-component diff: ([\d.]+)"),
}

bad = [k for k in EXPECTED if abs(got[k] - EXPECTED[k]) > TOL]
for k in EXPECTED:
    print(f"{k:14} expected {EXPECTED[k]:8.1f}   got {got[k]:8.1f}   {'FAIL' if k in bad else 'ok'}")
if bad:
    sys.exit(f"Values changed: {', '.join(bad)}")
print("\nPASS: the saved counts still reproduce the published numbers")
