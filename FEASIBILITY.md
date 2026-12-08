# Feasibility

## Tools

- Python 3.12 from uv 0.11.31 (Homebrew), macOS arm64, CPU only.
- torch 2.5.1, numpy 1.26.4, scipy 1.13.1, pytest 8.3.3, pinned in environment/pyproject.toml and locked in environment/uv.lock.

## Install commands used

```
cd environment
uv lock
uv sync
.venv/bin/python -m pytest -q ../tests
```

## Pinned inputs

| Input | Source | sha256 |
|---|---|---|
| UMLS train.txt (5,216 triples) | https://raw.githubusercontent.com/villmow/datasets_knowledge_embedding/master/other/umls/train.txt | 30202640f8b26be8ba2323361ec8831e9e6882396138ae5ca3bef326e7fb6ded |
| UMLS valid.txt (652 triples) | same repo, other/umls/valid.txt | 4cba113f49a7ae9bd1e43f659649b03486ac66642168f67b41e434d9e133f92d |
| UMLS test.txt (661 triples) | same repo, other/umls/test.txt | 3d9e6e8722cfbb7b3eb8aa5b77eff3eeda1d86d3b968fe0a0b95c641e1c9c6e4 |
| Dataset LICENSE (MIT) | same repo, LICENSE | 55ec8cf0cb5d719b001fb435c3daa30a50512b218b2db257176bb84bd0a5c4e3 |

The data lives in the shared cache at cache/datasets/umls-villmow and is read by src/kbc.py from there. The upstream method code (CC BY-NC 4.0, commit a050286) was read only; src/kbc.py is an independent reimplementation.

## Preflight

- 7 of 7 unit tests pass (tests/test_runner.py): reciprocal ids, ComplEx score against the direct complex formula, filtered rank bounds, seal refusal (missing and changed), overwrite refusal, analysis verdict.
- Timing: 0.30 s per epoch for one arm (1 epoch smoke run); the 2-arm, 100-epoch baseline took 30.8 s wall time (results/receipts/baseline-dev.json.gz).
- Projected sealed run: 3 seeds by 2 arms by about 15 s, so about 1.5 minutes.
