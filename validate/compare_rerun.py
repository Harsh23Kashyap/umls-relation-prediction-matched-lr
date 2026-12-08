"""Compare a clean rerun directory against results/main-run by the PROTOCOL.md rerun rules.

Exact: arm, seed, lambda, config and query list per arm-seed.
Tolerance 0.002: each arm-seed test MRR and the primary mean paired difference (recomputed from raw ranks).
Excluded: train_seconds, progress timings.
Does not import src/ or scripts/.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARMS = ("entity_only", "with_rp")
SEEDS = (0, 1, 2)
TOL = 0.002
EXACT = ("arm", "seed", "lambda", "rank", "lr", "epochs", "batch_size", "reg", "queries")


def load(d):
    return {(a, s): json.load(open(os.path.join(d, f"{a}-seed{s}.json"))) for a in ARMS for s in SEEDS}


def mrr(ranks):
    return sum(1.0 / r for r in ranks) / len(ranks)


def primary(recs):
    n = len(recs[(ARMS[0], 0)]["ranks"])
    rr = {a: [sum(1.0 / recs[(a, s)]["ranks"][i] for s in SEEDS) / len(SEEDS) for i in range(n)] for a in ARMS}
    return sum(b - a for a, b in zip(rr["entity_only"], rr["with_rp"])) / n


def main(orig_dir, new_dir, command, out=os.path.join(PKG, "results", "rerun.json")):
    o, n = load(orig_dir), load(new_dir)
    diffs, compared, rank_equal = [], [], {}
    for k in sorted(o):
        tag = f"{k[0]}-seed{k[1]}"
        for f in EXACT:
            compared.append(f"{tag}.{f}")
            if o[k].get(f) != n[k].get(f):
                diffs.append({"field": f"{tag}.{f}", "rule": "exact"})
        a, b = mrr(o[k]["ranks"]), mrr(n[k]["ranks"])
        compared.append(f"{tag}.entity.mrr")
        if abs(a - b) > TOL:
            diffs.append({"field": f"{tag}.entity.mrr", "rule": f"abs <= {TOL}", "original": a, "rerun": b})
        rank_equal[tag] = sum(x == y for x, y in zip(o[k]["ranks"], n[k]["ranks"]))
    pa, pb = primary(o), primary(n)
    compared.append("primary.mean_paired_rr_difference")
    if abs(pa - pb) > TOL:
        diffs.append({"field": "primary", "rule": f"abs <= {TOL}", "original": pa, "rerun": pb})
    rec = {"label": "clean rerun", "environment": "same locked venv (environment/.venv from uv.lock, no rebuild); "
           "PYTHONDONTWRITEBYTECODE=1, python -B, PYTHONPYCACHEPREFIX, XDG_CACHE_HOME and TORCH_HOME pointed at an "
           "empty temp directory",
           "commands": command, "original_dir": os.path.relpath(orig_dir, PKG), "rerun_dir": os.path.relpath(new_dir, PKG),
           "compared": compared, "excluded_fields": ["train_seconds", "progress.jsonl seconds"],
           "tolerances": {"entity.mrr per arm-seed": TOL, "primary mean paired difference": TOL,
                          "arm, seed, lambda, config, queries": "exact"},
           "primary": {"original": pa, "rerun": pb},
           "per_arm_seed_mrr": {f"{k[0]}-seed{k[1]}": {"original": mrr(o[k]["ranks"]), "rerun": mrr(n[k]["ranks"])}
                                for k in sorted(o)},
           "identical_ranks_of_1322": rank_equal,
           "matched": not diffs, "differences": diffs}
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print("matched", rec["matched"], "primary", pa, pb, "identical ranks", rank_equal)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], json.loads(sys.argv[3]))
