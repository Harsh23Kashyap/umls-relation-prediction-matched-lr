"""Baseline on the development slice only (valid split): both arms, one seed. Refuses to overwrite."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import kbc  # noqa: E402

PKG = os.path.join(os.path.dirname(__file__), "..")
CONFIG = {"rank": 1000, "lr": 0.1, "epochs": int(os.environ.get("EPOCHS", "30")), "batch_size": 100, "reg": 0.0, "seed": 0}
ARMS = {"entity_only": 0.0, "with_rp": 0.5}


def main():
    out_dir = os.path.join(PKG, "results", "baseline-dev")
    os.makedirs(out_dir, exist_ok=False)
    arr, n_ent, n_rel = kbc.load()
    with open(os.path.join(out_dir, "progress.jsonl"), "x") as prog:
        def log(rec):
            prog.write(json.dumps(rec) + "\n")
            prog.flush()
        out = {"config": CONFIG, "n_ent": n_ent, "n_rel": n_rel, "split": "valid", "arms": {}}
        for arm, lam in ARMS.items():
            t0 = time.time()
            model = kbc.train(arr, n_ent, n_rel, lam=lam, log=lambda r, a=arm: log({"arm": a, **r}), **CONFIG)
            ev = kbc.evaluate(model, arr, n_rel, "valid")
            out["arms"][arm] = {"lambda": lam, "train_seconds": round(time.time() - t0, 1),
                                "entity": kbc.summary(ev["ranks"]), "relation": kbc.summary(ev["rel_ranks"]),
                                "ranks": ev["ranks"], "rel_ranks": ev["rel_ranks"]}
            print(arm, out["arms"][arm]["entity"], out["arms"][arm]["relation"]["mrr"], flush=True)
    with open(os.path.join(out_dir, "metrics.json"), "x") as f:
        json.dump(out, f)


if __name__ == "__main__":
    main()
