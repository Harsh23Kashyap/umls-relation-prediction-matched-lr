"""AMENDMENT-1.md: the sealed primary analysis with discordant counts on exact rationals.

Usage: python scripts/analyze_amendment1.py results/main-run results/amendment-1
"""
from fractions import Fraction
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze  # sealed; reused unchanged for the mean, CI and relation MRR

SEEDS = (0, 1, 2)
FLOOR = 50


def amended(run_dir):
    res = analyze.analyze(run_dir, SEEDS)
    ranks = {arm: [json.load(open(os.path.join(run_dir, f"{arm}-seed{s}.json")))["ranks"] for s in SEEDS]
             for arm in ("entity_only", "with_rp")}
    n = len(ranks["with_rp"][0])
    exact = [sum(Fraction(1, r[i]) for r in ranks["with_rp"]) - sum(Fraction(1, r[i]) for r in ranks["entity_only"])
             for i in range(n)]
    better, worse = sum(d > 0 for d in exact), sum(d < 0 for d in exact)
    res.update({"discordant": better + worse, "rp_better_queries": better, "rp_worse_queries": worse})
    if better + worse < FLOOR:
        res["verdict"] = "inconclusive"
    res["amendment"] = "AMENDMENT-1.md"
    res["source_run"] = run_dir
    return res


if __name__ == "__main__":
    run_dir, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=False)
    res = amended(run_dir)
    with open(os.path.join(out_dir, "analysis.json"), "x") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))
