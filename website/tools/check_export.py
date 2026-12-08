"""Check a saved UMLS case card against the shipped data: hash, version, claim ids and every rank. Exit 1 on any problem."""
import hashlib
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(path):
    card = json.load(open(path))
    data_path = next(p for p in CANDIDATES if os.path.exists(p))
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("shipped data does not match its own hash")
    if card.get("data_sha256") != data["data_sha256"]:
        problems.append("card data_sha256 differs from the shipped data")
    if card.get("package_version") != data["package_version"]:
        problems.append("card package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not card.get("claim_ids") or not set(card["claim_ids"]) <= known:
        problems.append("card claim_ids missing or unknown")
    if card.get("kind") != "umls-case-card":
        problems.append("card kind is not umls-case-card")
    case = card.get("case") or {}
    ref = next((c for c in data["cases"] if c["i"] == case.get("i")), None)
    if ref is None:
        problems.append("card case is not in the shipped data")
    else:
        if case != ref:
            problems.append("card case differs from the shipped record")
        rr = {a: sum(Fraction(1, r) for r in ref["ranks"][a]) for a in ("entity_only", "with_rp")}
        side = "tie" if rr["with_rp"] == rr["entity_only"] else ("rp" if rr["with_rp"] > rr["entity_only"] else "control")
        if side != case.get("favours"):
            problems.append(f"card says {case.get('favours')} but exact ranks give {side}")
    for p in problems:
        print("FAIL", p)
    print("case card", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
