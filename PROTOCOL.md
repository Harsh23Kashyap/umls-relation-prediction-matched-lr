# Protocol: relation prediction at matched learning rate on UMLS

## Status at registration

UNRUN; locally frozen on 2026-12-05. The test split has not been evaluated. Development slice runs are listed in results/exposure-ledger.md.

## Question

Does adding the relation-prediction term (lambda 0.5) to ComplEx 1vsAll training raise UMLS filtered test MRR when lr, batch size, epochs and rank are the same in both arms?

## Hypothesis

At lr 0.1, batch 100, 100 epochs and rank 1000 in both arms, the RP term does not raise filtered test MRR, because the extra softmax loss moves the entity embeddings toward relation ranking (mechanism in IDEAS.md). Prediction: verdict rp_worse or tie.

## Data

UMLS from villmow/datasets_knowledge_embedding, other/umls (MIT): 5,216 train, 652 valid, 661 test triples; 135 entities, 46 relations. sha256 values in FEASIBILITY.md. Training uses train only; filtering uses train, valid and test.

## Evaluation cohort

All 661 test triples in both directions, 1,322 queries, fixed now. The development slice (valid, 1,304 queries) was used before the seal for the baseline, the dev check and the power calculation and is not part of the cohort.

## Methods

src/kbc.py: ComplEx, rank 1000, reciprocal relations, init scale 1e-3, Adagrad lr 0.1, batch 100, 100 epochs, N3 weight 0, no early stopping. Arm A: 1vsAll loss only (lambda 0). Arm B: 1vsAll loss plus 0.5 * cross-entropy over all 92 relation ids given (s, o). Seeds 0, 1 and 2; each seed sets model init and batch order identically for both arms. Runner: scripts/run_main.py. Analysis: scripts/analyze.py.

## Control

Arm A, trained with every setting identical to arm B except lambda. This is the strongest equally informed control available: lr 0.1 is the paper's tuned lr for entity-only UMLS (Table 9), and neither arm gets extra tuning.

## Primary endpoint

Mean over the 1,322 test queries of the per-query difference in reciprocal rank (arm B minus arm A), each query's reciprocal rank first averaged over the 3 seeds. Numerical target from the paper: +0.011 (Table 2 test MRR, 0.971 minus 0.960).

## Analysis plan

- Independent unit: the test query (1,322). Seeds are averaged within each query, so repeated seeds are not counted as independent units.
- Clustering: the two directions of a triple share the triple; treated as separate queries, as the paper's MRR does. This is a stated simplification.
- Method: 95% percentile bootstrap over queries (10,000 resamples, generator seed 0) of the mean paired difference.
- Minimum detectable effect: on the development slice at one seed, the per-query difference had SD 0.128, so at 1,322 queries the MDE at 80% power and two-sided 0.05 is 2.8 * 0.128 / sqrt(1322) = 0.0099, below the paper's gap of 0.011. Averaging over 3 seeds can only lower per-query variance from seed noise, so 3 seeds is the smallest cohort kept; 1 seed would leave no seed averaging, and 5 seeds is not needed to clear this floor.
- Discordant-pair floor: at least 50 queries whose seed-averaged reciprocal rank differs between arms (105 of 1,304 differed on the dev slice). Below 50, the verdict is inconclusive.
- Equivalence margin for a tie: plus or minus 0.005 MRR.
- Verdicts: rp_better if the interval lies above 0; rp_worse if below 0; tie if inside the margin; otherwise inconclusive.
- Mechanism check: arm B's mean test relation-prediction MRR must exceed arm A's. If it does not, the primary verdict is reported but not read as evidence about the RP term.

## Secondary measures

Hits@1, Hits@3 and Hits@10 per arm and seed; per-seed MRR difference; relation-prediction MRR per arm; training seconds per arm.

## Costs

Measured on the dev slice: about 15 s per arm-seed on CPU, so about 1.5 minutes for 6 trainings, run through `python3 -m prt heavy`. Disk: under 10 MB of results.

## Rerun tolerance

A clean rerun with the same seeds on the same machine should reproduce each arm-seed test MRR within 0.002 and the primary mean difference within 0.002. Thread scheduling in torch can change float summation order, so bitwise equality is not required.

## Failure handling

A crash or timeout keeps its receipt and partial results; the fix goes in AMENDMENT-1.md and the rerun writes to a new results directory. The runner refuses to start on a seal mismatch and refuses to overwrite an existing results directory.

## Validation scope

This tests one dataset (UMLS), one model (ComplEx), one matched lr and one lambda, at batch 100 and 100 epochs rather than the paper's batch 10 and up to 400 epochs. It does not test the paper's large-dataset claims, other models, or tuned lr per arm.

## Unrun

- The sealed main run: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_main.py`
- The analysis: `./environment/.venv/bin/python ./scripts/analyze.py ./results/main-run`
- The paper's configuration pair at batch 10 and up to 400 epochs (not in budget).
