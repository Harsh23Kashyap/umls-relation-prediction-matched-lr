"""Primary analysis from PROTOCOL.md: per-query paired difference in reciprocal rank, averaged over seeds."""
import glob
import json
import os
import sys

import numpy as np

MARGIN = 0.005
B = 10000


def analyze(run_dir, seeds=(0, 1, 2)):
    rr = {}
    rel = {}
    for arm in ("entity_only", "with_rp"):
        recs = [json.load(open(os.path.join(run_dir, f"{arm}-seed{s}.json"))) for s in seeds]
        rr[arm] = np.mean([1 / np.array(r["ranks"], dtype=float) for r in recs], axis=0)
        rel[arm] = float(np.mean([r["relation"]["mrr"] for r in recs]))
    d = rr["with_rp"] - rr["entity_only"]
    rng = np.random.default_rng(0)
    boots = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(B)])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    if -MARGIN < lo and hi < MARGIN:
        verdict = "tie"
    elif lo > 0:
        verdict = "rp_better"
    elif hi < 0:
        verdict = "rp_worse"
    else:
        verdict = "inconclusive"
    discordant = int((d != 0).sum())
    if discordant < 50:
        verdict = "inconclusive"
    return {"n_queries": int(len(d)), "mean_diff": float(d.mean()), "ci95": [float(lo), float(hi)],
            "discordant": discordant, "rp_better_queries": int((d > 0).sum()), "rp_worse_queries": int((d < 0).sum()),
            "relation_mrr": rel, "mechanism_ok": rel["with_rp"] > rel["entity_only"], "verdict": verdict}


if __name__ == "__main__":
    run_dir = sys.argv[1]
    out = os.path.join(run_dir, "analysis.json")
    res = analyze(run_dir)
    with open(out, "x") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))
