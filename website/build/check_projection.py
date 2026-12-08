"""Compare every field in dist/data.json back to claims.json and the validated run records. Exit 1 on any difference."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import build  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    shipped = json.load(open(DIST))
    fresh = build()
    problems = [f"field {k} differs from the validated records" for k in sorted(set(shipped) | set(fresh)) if shipped.get(k) != fresh.get(k)]
    shown = {v for c in shipped["claims"] for v in c["display_values"]}
    for arm, vals in shipped["seed_mrr"].items():
        for v in vals:
            if f"{v:.3f}" not in shown:
                problems.append(f"seed MRR {v:.3f} ({arm}) is not a claims.json display value")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
