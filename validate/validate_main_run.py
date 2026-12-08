"""Independent validator for results/main-run.

Reads only raw outputs, the dataset files and the numbers fixed in PROTOCOL.md.
It does not import src/ or scripts/. Metric definitions follow the paper:
filtered MRR is the mean of 1/rank over (s, p, ?) and reciprocal (o, p_inv, ?) queries,
Hits@k the share of queries with rank <= k.

Usage: python validate/validate_main_run.py [run_dir] [out_json] [analysis_json]
analysis_json defaults to <run_dir>/analysis.json; AMENDMENT-1.md passes results/amendment-1/analysis.json.
"""
import copy
from fractions import Fraction
import hashlib
import json
import math
import os
import random
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "..", "..", "cache", "datasets", "umls-villmow")

# Fixed by PROTOCOL.md and FEASIBILITY.md
ARMS = {"entity_only": 0.0, "with_rp": 0.5}
SEEDS = (0, 1, 2)
CONFIG = {"rank": 1000, "lr": 0.1, "epochs": 100, "batch_size": 100, "reg": 0.0}
N_QUERIES = 1322
N_ENT, N_REL = 135, 46
DATA_SHA = {
    "train.txt": "30202640f8b26be8ba2323361ec8831e9e6882396138ae5ca3bef326e7fb6ded",
    "valid.txt": "4cba113f49a7ae9bd1e43f659649b03486ac66642168f67b41e434d9e133f92d",
    "test.txt": "3d9e6e8722cfbb7b3eb8aa5b77eff3eeda1d86d3b968fe0a0b95c641e1c9c6e4",
}
TIE_MARGIN = 0.005
DISCORDANT_FLOOR = 50
BOOT_N = 10000
CI_TOL = 0.001
EPS = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def expected_queries():
    splits = {}
    for name in ("train", "valid", "test"):
        with open(os.path.join(DATA, f"{name}.txt")) as f:
            splits[name] = [tuple(l.rstrip("\n").split("\t")) for l in f if l.strip()]
    ents = sorted({e for rows in splits.values() for s, _, o in rows for e in (s, o)})
    rels = sorted({p for rows in splits.values() for _, p, _ in rows})
    ei = {e: i for i, e in enumerate(ents)}
    ri = {r: i for i, r in enumerate(rels)}
    test = [[ei[s], ri[p], ei[o]] for s, p, o in splits["test"]]
    inv = [[o, p + len(rels), s] for s, p, o in test]
    return test + inv, len(ents), len(rels), splits


def summary(ranks):
    n = len(ranks)
    return {"n": n, "mrr": sum(1.0 / r for r in ranks) / n,
            "h1": sum(r <= 1 for r in ranks) / n, "h3": sum(r <= 3 for r in ranks) / n,
            "h10": sum(r <= 10 for r in ranks) / n}


def bootstrap_ci(diffs, n=BOOT_N, seed=0):
    rng = random.Random(seed)
    k = len(diffs)
    means = sorted(sum(diffs[rng.randrange(k)] for _ in range(k)) / k for _ in range(n))
    return [means[int(0.025 * n)], means[int(0.975 * n) - 1]]


def verdict_for(ci):
    # PROTOCOL.md order: rp_better, rp_worse, tie, else inconclusive
    if ci[0] > 0:
        return "rp_better"
    if ci[1] < 0:
        return "rp_worse"
    if ci[0] >= -TIE_MARGIN and ci[1] <= TIE_MARGIN:
        return "tie"
    return "inconclusive"


def run_checks(records, analysis, progress, expected, boot=True):
    """records: {(arm, seed): dict}. Returns (checks, recomputed)."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("six arm-seed records present", set(records) == {(a, s) for a in ARMS for s in SEEDS},
        f"{len(records)} of 6")
    for (arm, seed), r in sorted(records.items()):
        tag = f"{arm}-seed{seed}"
        add(f"{tag}: arm and seed labels match file", r.get("arm") == arm and r.get("seed") == seed)
        add(f"{tag}: lambda matches arm", math.isclose(r.get("lambda", -1), ARMS.get(arm, -2)))
        add(f"{tag}: config matches protocol", all(r.get(k) == v for k, v in CONFIG.items()))
        q, rk, rr = r.get("queries", []), r.get("ranks", []), r.get("rel_ranks", [])
        add(f"{tag}: 1322 queries, ranks and relation ranks",
            len(q) == len(rk) == len(rr) == N_QUERIES, f"{len(q)}/{len(rk)}/{len(rr)}")
        add(f"{tag}: query list equals test split plus reciprocals in order", q == expected)
        add(f"{tag}: entity ranks are integers in 1..{N_ENT}",
            all(isinstance(x, int) and 1 <= x <= N_ENT for x in rk))
        add(f"{tag}: relation ranks are integers in 1..{2 * N_REL}",
            all(isinstance(x, int) and 1 <= x <= 2 * N_REL for x in rr))
        if len(rk) and all(isinstance(x, int) and x >= 1 for x in rk + rr):
            for key, ranks in (("entity", rk), ("relation", rr)):
                mine, theirs = summary(ranks), r.get(key, {})
                ok = mine["n"] == theirs.get("n") and all(abs(mine[m] - theirs.get(m, 1e9)) < EPS
                                                          for m in ("mrr", "h1", "h3", "h10"))
                add(f"{tag}: stored {key} metrics recompute from ranks", ok,
                    f"mrr {mine['mrr']:.6f} vs {theirs.get('mrr')}")

    recomputed = {}
    valid = all(c["ok"] for c in checks)
    if valid:
        rr_arm = {a: [sum(1.0 / records[(a, s)]["ranks"][i] for s in SEEDS) / len(SEEDS)
                      for i in range(N_QUERIES)] for a in ARMS}
        diffs = [b - a for a, b in zip(rr_arm["entity_only"], rr_arm["with_rp"])]
        mean_diff = sum(diffs) / N_QUERIES
        # discordance on exact rationals: float summation order can leave a 1e-16 residue on equal sums
        exact = [sum(Fraction(1, records[("with_rp", s)]["ranks"][i]) for s in SEEDS)
                 - sum(Fraction(1, records[("entity_only", s)]["ranks"][i]) for s in SEEDS) for i in range(N_QUERIES)]
        better = sum(d > 0 for d in exact)
        worse = sum(d < 0 for d in exact)
        # queries tied in exact arithmetic whose per-seed ranks differ between arms (same values, other order);
        # a float mean can leave a nonzero residue on these and count them as discordant
        float_only = [i for i in range(N_QUERIES) if exact[i] == 0
                      and [records[("with_rp", s)]["ranks"][i] for s in SEEDS]
                      != [records[("entity_only", s)]["ranks"][i] for s in SEEDS]]
        rel_mrr = {a: sum(records[(a, s)]["relation"]["mrr"] for s in SEEDS) / len(SEEDS) for a in ARMS}
        rel_mrr_raw = {a: sum(summary(records[(a, s)]["rel_ranks"])["mrr"] for s in SEEDS) / len(SEEDS)
                       for a in ARMS}
        ci = bootstrap_ci(diffs) if boot else analysis.get("ci95", [0, 0])
        verdict = verdict_for(ci) if better + worse >= DISCORDANT_FLOOR else "inconclusive"
        recomputed = {"primary_endpoint": mean_diff, "ci95": ci, "discordant": better + worse,
                      "rp_better_queries": better, "rp_worse_queries": worse,
                      "relation_mrr": rel_mrr_raw, "mechanism_ok": rel_mrr_raw["with_rp"] > rel_mrr_raw["entity_only"],
                      "verdict": verdict,
                      "per_arm_seed_test_mrr": {f"{a}-seed{s}": summary(records[(a, s)]["ranks"])["mrr"]
                                                for a in ARMS for s in SEEDS}}
        add("analysis n_queries is 1322", analysis.get("n_queries") == N_QUERIES)
        add("primary endpoint recomputes", abs(analysis.get("mean_diff", 1e9) - mean_diff) < EPS,
            f"{mean_diff:.6f} vs {analysis.get('mean_diff')}")
        add("discordant count recomputes", analysis.get("discordant") == better + worse,
            f"{better + worse} vs {analysis.get('discordant')}; exact ties with reordered per-seed ranks: {float_only}")
        add("rp_better and rp_worse counts recompute",
            analysis.get("rp_better_queries") == better and analysis.get("rp_worse_queries") == worse,
            f"{better}/{worse}")
        add("identity: better + worse + equal = 1322", better + worse + sum(d == 0 for d in exact) == N_QUERIES)
        recomputed["float_residue_queries"] = float_only
        add("relation MRR per arm recomputes",
            all(abs(analysis.get("relation_mrr", {}).get(a, 1e9) - rel_mrr_raw[a]) < EPS for a in ARMS)
            and all(abs(rel_mrr[a] - rel_mrr_raw[a]) < EPS for a in ARMS))
        add("mechanism flag recomputes", analysis.get("mechanism_ok") == recomputed["mechanism_ok"])
        a_ci = analysis.get("ci95", [1e9, 1e9])
        add(f"bootstrap CI recomputes within {CI_TOL}",
            all(abs(x - y) < CI_TOL for x, y in zip(a_ci, ci)) and len(a_ci) == 2,
            f"{ci[0]:.5f}, {ci[1]:.5f} vs {a_ci}")
        add("CI brackets the mean", ci[0] <= mean_diff <= ci[1])
        add("verdict recomputes under protocol rules", analysis.get("verdict") == verdict, verdict)
        add("discordant floor of 50 met", better + worse >= DISCORDANT_FLOOR, str(better + worse))

    # progress log: 100 epochs per arm-seed, finite loss
    seen = {}
    for row in progress:
        seen.setdefault((row.get("arm"), row.get("seed")), []).append(row)
    ok = set(seen) == {(a, s) for a in ARMS for s in SEEDS} and all(
        [x["epoch"] for x in rows] == list(range(1, CONFIG["epochs"] + 1))
        and all(math.isfinite(x["loss"]) for x in rows) for rows in seen.values())
    add("progress.jsonl: 100 epochs per arm-seed, finite loss", ok, f"{len(progress)} rows")
    return checks, recomputed


def load_run(run_dir, analysis_path=None):
    records = {}
    for a in ARMS:
        for s in SEEDS:
            p = os.path.join(run_dir, f"{a}-seed{s}.json")
            if os.path.exists(p):
                with open(p) as f:
                    records[(a, s)] = json.load(f)
    ap = analysis_path or os.path.join(run_dir, "analysis.json")
    analysis = json.load(open(ap)) if os.path.exists(ap) else {}
    with open(os.path.join(run_dir, "progress.jsonl")) as f:
        progress = [json.loads(l) for l in f if l.strip()]
    return records, analysis, progress


def corruptions(records, analysis, progress):
    """Each returns corrupted copies; a corruption is rejected if any check fails."""
    def reorder(r, a, p):
        x = r[("with_rp", 1)]
        for k in ("queries", "ranks", "rel_ranks"):
            x[k][0], x[k][5] = x[k][5], x[k][0]
        return r, a, p

    def score_change(r, a, p):
        x = r[("with_rp", 0)]
        i = x["ranks"].index(2)
        x["ranks"][i] = 1
        return r, a, p

    def score_change_consistent(r, a, p):
        # change a rank and patch the stored summary, so only the primary endpoint can catch it
        x = r[("entity_only", 2)]
        i = x["ranks"].index(1)
        x["ranks"][i] = 3
        x["entity"] = summary(x["ranks"])
        return r, a, p

    def membership(r, a, p):
        for s in SEEDS:
            for arm in ARMS:
                x = r[(arm, s)]
                for k in ("queries", "ranks", "rel_ranks"):
                    x[k].pop()
        return r, a, p

    def membership_swap(r, a, p):
        x = r[("entity_only", 0)]
        x["queries"][3] = [0, 0, 0]
        return r, a, p

    def label_flip(r, a, p):
        ea, wa = r[("entity_only", 0)], r[("with_rp", 0)]
        r[("entity_only", 0)], r[("with_rp", 0)] = wa, ea
        wa["arm"], ea["arm"] = "entity_only", "with_rp"
        wa["lambda"], ea["lambda"] = 0.0, 0.5
        return r, a, p

    def verdict_flip(r, a, p):
        a["verdict"] = "tie"
        return r, a, p

    def endpoint_edit(r, a, p):
        a["mean_diff"] = a["mean_diff"] + 0.002
        return r, a, p

    def drop_epoch(r, a, p):
        return r, a, p[:-1]

    return [("reorder two query rows in one file", reorder),
            ("change one entity rank", score_change),
            ("change one rank and patch its summary", score_change_consistent),
            ("drop the last query from every file", membership),
            ("replace one query triple", membership_swap),
            ("swap arm labels for seed 0", label_flip),
            ("edit the verdict", verdict_flip),
            ("shift the stored primary endpoint by 0.002", endpoint_edit),
            ("drop one progress row", drop_epoch)]


def main(run_dir=os.path.join(PKG, "results", "main-run"),
         out=os.path.join(PKG, "results", "main-run-validation.json"), analysis_path=None):
    expected, n_ent, n_rel, splits = expected_queries()
    records, analysis, progress = load_run(run_dir, analysis_path)
    checks, recomputed = run_checks(records, analysis, progress, expected)
    for name, digest in DATA_SHA.items():
        got = sha256(os.path.join(DATA, name))
        checks.append({"name": f"dataset {name} sha256 matches FEASIBILITY.md", "ok": got == digest, "detail": got})
    checks.append({"name": "vocabulary is 135 entities and 46 relations", "ok": (n_ent, n_rel) == (N_ENT, N_REL),
                   "detail": f"{n_ent}, {n_rel}"})
    checks.append({"name": "split sizes 5216 / 652 / 661",
                   "ok": [len(splits[k]) for k in ("train", "valid", "test")] == [5216, 652, 661]})
    tr = set(splits["train"])
    checks.append({"name": "no test triple appears in train", "ok": not any(t in tr for t in splits["test"]),
                   "detail": f"{sum(t in tr for t in splits['test'])} of 661 overlap"})

    base, _ = run_checks(copy.deepcopy(records), copy.deepcopy(analysis), list(progress), expected, boot=False)
    base_fail = {x["name"] for x in base if not x["ok"]}
    tests = []
    for name, fn in corruptions(records, analysis, progress):
        r, a, p = fn(copy.deepcopy(records), copy.deepcopy(analysis), list(progress))
        c, _ = run_checks(r, a, p, expected, boot=False)
        # rejected means a check that passes on the uncorrupted run now fails
        new_fail = [x["name"] for x in c if not x["ok"] and x["name"] not in base_fail]
        tests.append({"name": name, "rejected": bool(new_fail), "failed_checks": new_fail[:4]})

    inputs = {os.path.relpath(os.path.join(run_dir, f), PKG): sha256(os.path.join(run_dir, f))
              for f in sorted(os.listdir(run_dir)) if f.endswith((".json", ".jsonl"))}
    if analysis_path:
        inputs[os.path.relpath(analysis_path, PKG)] = sha256(analysis_path)
    inputs.update({f"cache/datasets/umls-villmow/{k}": sha256(os.path.join(DATA, k)) for k in DATA_SHA})
    rec = {"validator": "validate/validate_main_run.py", "inputs": inputs,
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests, "recomputed": recomputed}
    if os.path.exists(out):
        raise SystemExit(f"{out} exists; a validation record is never overwritten")
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print("passed", rec["passed"], f"{sum(c['ok'] for c in checks)} of {len(checks)} checks,",
          f"{sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected")
    for c in checks:
        if not c["ok"]:
            print("FAILED", c["name"], c["detail"])
    return rec


if __name__ == "__main__":
    main(*sys.argv[1:4])
