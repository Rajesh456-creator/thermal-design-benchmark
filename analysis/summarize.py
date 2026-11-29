"""Compute pass@k and failure-mode counts from analysis/trials.csv.

CSV columns: task, model, trial, passed (0/1), failure_mode (free text, empty if passed)
Run:  python analysis/summarize.py analysis/trials.csv
Uses the unbiased pass@k estimator (Chen et al., 2021): 1 - C(n-c, k)/C(n, k).
"""
import csv, sys, collections
from math import comb

def pass_at_k(n, c, k):
    return 1.0 if n - c < k else 1.0 - comb(n - c, k) / comb(n, k)

rows = list(csv.DictReader(open(sys.argv[1])))
groups = collections.defaultdict(list)
for r in rows: groups[(r["task"], r["model"])].append(r)
for (task, model), rs in sorted(groups.items()):
    n, c = len(rs), sum(int(r["passed"]) for r in rs)
    ks = [k for k in (1, 3, 5) if k <= n]
    print(f"{task} | {model} | n={n} c={c} | " + " ".join(f"pass@{k}={pass_at_k(n,c,k):.2f}" for k in ks))
    modes = collections.Counter(r["failure_mode"] for r in rs if not int(r["passed"]) and r["failure_mode"])
    for m, cnt in modes.most_common(): print(f"    {cnt}x {m}")
