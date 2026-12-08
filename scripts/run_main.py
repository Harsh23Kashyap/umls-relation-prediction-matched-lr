"""Sealed main run: entity-only vs relation-prediction at matched lr, seeds 0..2, UMLS test split.

Refuses to start if the seal in results/freeze.json does not match, and refuses to overwrite results.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import kbc  # noqa: E402
from prt import integrity  # noqa: E402

CONFIG = {"rank": 1000, "lr": 0.1, "epochs": 100, "batch_size": 100, "reg": 0.0}
ARMS = {"entity_only": 0.0, "with_rp": 0.5}
SEEDS = (0, 1, 2)


def check_seal(pkg):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        raise SystemExit("no seal at results/freeze.json; refusing to run")
    changed = integrity.check_seal(pkg)
    if changed:
        raise SystemExit(f"seal mismatch, refusing to run: {changed}")


def main(pkg=PKG, out_name="main-run"):
    check_seal(pkg)
    out_dir = os.path.join(pkg, "results", out_name)
    os.makedirs(out_dir, exist_ok=False)
    arr, n_ent, n_rel = kbc.load()
    progress = os.path.join(out_dir, "progress.jsonl")
    for seed in SEEDS:
        for arm, lam in ARMS.items():
            t0 = time.time()
            model = kbc.train(arr, n_ent, n_rel, lam=lam, seed=seed,
                              log=lambda r, a=arm, s=seed: integrity.append_progress(progress, {"arm": a, "seed": s, **r}),
                              **CONFIG)
            ev = kbc.evaluate(model, arr, n_rel, "test")
            rec = {"arm": arm, "seed": seed, "lambda": lam, **CONFIG, "train_seconds": round(time.time() - t0, 1),
                   "entity": kbc.summary(ev["ranks"]), "relation": kbc.summary(ev["rel_ranks"]),
                   "queries": ev["queries"], "ranks": ev["ranks"], "rel_ranks": ev["rel_ranks"]}
            with integrity.open_new(os.path.join(out_dir, f"{arm}-seed{seed}.json")) as f:
                json.dump(rec, f)
            print(arm, seed, rec["entity"]["mrr"], rec["relation"]["mrr"], flush=True)


if __name__ == "__main__":
    main()
