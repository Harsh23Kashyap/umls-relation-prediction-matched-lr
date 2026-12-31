"""Write public/data.json from validated results only. Fails if the governing validation did not pass or an input hash changed."""
import hashlib
import json
import os
from fractions import Fraction

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ROOT = os.path.abspath(os.path.join(PKG, "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
ARMS = ("entity_only", "with_rp")
SEEDS = (0, 1, 2)


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def resolve(rel):
    """Dataset inputs are recorded as cache/... relative to the workspace root; everything else is package-relative."""
    return os.path.join(ROOT if rel.startswith("cache/") else PKG, rel)


def governing_validations():
    superseded = set()
    disp = os.path.join(PKG, "results", "validation-disposition.json")
    if os.path.exists(disp):
        superseded = {s["record"] for s in json.load(open(disp))["superseded"]}
    names = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json") and f not in superseded]
    assert names, "no governing validation results"
    return names


def validation_record(name):
    with open(os.path.join(PKG, "results", name)) as source:
        record = json.load(source)
    public_proof = os.path.join(PKG, "release", "public-analysis-validation.json")
    if name != "amendment-1-validation.json" or not os.path.isfile(public_proof):
        return record

    # Publication cleaned local path strings. Keep the original proof and require
    # the fresh public proof to match it in every field except that input's digest.
    analysis = "results/amendment-1/analysis.json"
    with open(public_proof) as source:
        public_record = json.load(source)
    expected_inputs = {**record["inputs"], analysis: sha256(resolve(analysis))}
    assert public_record == {**record, "inputs": expected_inputs}, (
        "Public validation differs from the original beyond the analysis digest"
    )
    return public_record


def load_names():
    rows = {}
    for split in ("train", "valid", "test"):
        with open(resolve(f"cache/datasets/umls-villmow/{split}.txt")) as f:
            rows[split] = [tuple(line.rstrip("\n").split("\t")) for line in f if line.strip()]
    ents = sorted({e for r in rows.values() for s, _, o in r for e in (s, o)})
    rels = sorted({p for r in rows.values() for _, p, _ in r})
    return ents, rels


def build():
    for name in governing_validations():
        rec = validation_record(name)
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    recs = {(a, s): json.load(open(os.path.join(PKG, "results", "main-run", f"{a}-seed{s}.json"))) for a in ARMS for s in SEEDS}
    queries = recs[("entity_only", 0)]["queries"]
    for r in recs.values():
        assert r["queries"] == queries, "query order differs between records"
    ents, rels = load_names()
    n_rel = len(rels)
    cases = []
    for i, (s, p, o) in enumerate(queries):
        ranks = {a: [recs[(a, sd)]["ranks"][i] for sd in SEEDS] for a in ARMS}
        rr = {a: sum(Fraction(1, k) for k in ranks[a]) / len(SEEDS) for a in ARMS}
        side = "tie" if rr["with_rp"] == rr["entity_only"] else ("rp" if rr["with_rp"] > rr["entity_only"] else "control")
        inverse = p >= n_rel
        cases.append({"i": i, "head": ents[s], "relation": rels[p - n_rel] if inverse else rels[p], "inverse": inverse,
                      "answer": ents[o], "ranks": ranks, "favours": side})
    counts = {k: sum(c["favours"] == k for c in cases) for k in ("rp", "control", "tie")}
    analysis = json.load(open(os.path.join(PKG, "results", "amendment-1", "analysis.json")))
    assert counts["rp"] == analysis["rp_better_queries"] and counts["control"] == analysis["rp_worse_queries"]
    seed_mrr = {a: [round(recs[(a, sd)]["entity"]["mrr"], 3) for sd in SEEDS] for a in ARMS}
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "seed_mrr": seed_mrr, "counts": counts,
            "cases": [c for c in cases if c["favours"] != "tie" or max(c["ranks"]["entity_only"] + c["ranks"]["with_rp"]) > 1]}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
