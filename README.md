# Relation prediction at a matched learning rate on UMLS

[Open the interactive study](https://harsh23kashyap.github.io/umls-relation-prediction-matched-lr/)

A small study of one result in Chen, Minervini, Riedel and Stenetorp, "Relation Prediction as an Auxiliary Training Objective for Improving Multi-Relational Graph Representations" (AKBC 2021, https://arxiv.org/abs/2110.02834v1). The paper adds a relation-prediction (RP) term to the knowledge-base completion loss and reports, in Table 2, that it raises ComplEx test MRR on UMLS from 0.960 to 0.971.

## Question

Does the RP term still raise UMLS filtered test MRR when lr, batch and epochs are the same in both arms?

## Finding

At lr 0.1, batch 100, 100 epochs, rank 1000 and lambda 0.5, the RP term lowered test MRR. Mean test MRR over 3 seeds was 0.9479 with RP and 0.9555 for the control (entity only, lambda 0, every other setting identical). The mean paired difference in reciprocal rank over 1,322 test queries was -0.0076 (95% bootstrap CI -0.0123 to -0.0028); 169 of the 1,322 queries differ, 59 in favour of RP and 110 in favour of the control. The RP term was active: relation-prediction MRR was 0.530 with it and 0.432 without.

The paper used a per-arm lr (0.01 for RP) with batch 10 and up to 400 epochs. That configuration was not run here, so the result reflects a difference in setup and does not test the paper's tuned configuration. Main limits: one dataset, one model, one lambda, a shorter schedule, and an effect below the planned minimum detectable effect of 0.0099. FINDINGS.md has the full account.

## What was done

- Reproduced: the UMLS entity-only control lands 0.0045 below the paper's 0.960 (independent reimplementation in src/kbc.py; the authors' code was read but not run).
- Extended and measured: the matched-lr comparison, sealed in results/freeze.json before it ran.
- Checked: a separate validator recomputes every number from raw ranks (results/amendment-1-validation.json, 73 of 73 checks). The first validation failed on a discordant count (170 instead of 169) and AMENDMENT-1.md fixed it. A clean rerun reproduced all 7,932 test ranks (results/rerun.json).
- The website lets a reader filter the test queries, step through each one's ranks across the 3 seeds, and export a case card.

## Install and run

```
cd environment && uv sync
.venv/bin/python -m pytest -q ../tests
```

The UMLS files go in `../../cache/datasets/umls-villmow/` relative to this folder (sources and sha256 values in FEASIBILITY.md).

- Validator: `environment/.venv/bin/python validate/validate_main_run.py results/main-run "$(mktemp -d)/validation.json" results/amendment-1/analysis.json`
- Fresh rerun into a new folder (the sealed main run took 139.9 s on a laptop CPU; existing result folders are never overwritten): `environment/.venv/bin/python -B -c "import sys; sys.path.insert(0, 'scripts'); import run_main; run_main.main(out_name='rerun-fresh')"`
- Compare it with the main run: `environment/.venv/bin/python -B -c "import sys, os, tempfile; sys.path.insert(0, 'validate'); import compare_rerun; compare_rerun.main('results/main-run', 'results/rerun-fresh', [], out=os.path.join(tempfile.mkdtemp(), 'rerun.json'))"`
- Site: `cd website && npm ci && npm run build && npm run check && npm run preview`

## Evidence labels

- Main run: actual local execution, locally frozen.
- Validation: separately implemented local validation.
- Rerun: clean rerun.
- Website: locally QA checked (39 of 39 checks), awaiting deployment.
- Paper configuration pair: unrun.

## Limits

See the Limits section of FINDINGS.md. The two directions of each test triple count as separate queries, as in the paper's MRR, and they are not independent.

## Licenses and credits

Our code is MIT (LICENSE). Data and third-party terms are in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

## Assistance and affiliation

Built by Harsh Kashyap with help from AI coding tools; every number comes from a run in this folder. This is an independent study, not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
