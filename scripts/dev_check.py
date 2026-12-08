"""Development-slice check before the seal: RP arm at the paper's tuned lr (0.01), seed 0, valid only."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import kbc  # noqa: E402

PKG = os.path.join(os.path.dirname(__file__), "..")


def main():
    out_dir = os.path.join(PKG, "results", "dev-check-rp-lr001")
    os.makedirs(out_dir, exist_ok=False)
    arr, n_ent, n_rel = kbc.load()
    model = kbc.train(arr, n_ent, n_rel, rank=1000, lam=0.5, lr=0.01, epochs=100, batch_size=100, reg=0.0, seed=0)
    ev = kbc.evaluate(model, arr, n_rel, "valid")
    out = {"lambda": 0.5, "lr": 0.01, "epochs": 100, "seed": 0, "split": "valid",
           "entity": kbc.summary(ev["ranks"]), "relation": kbc.summary(ev["rel_ranks"]), "ranks": ev["ranks"]}
    with open(os.path.join(out_dir, "metrics.json"), "x") as f:
        json.dump(out, f)
    print(out["entity"], out["relation"]["mrr"])


if __name__ == "__main__":
    main()
