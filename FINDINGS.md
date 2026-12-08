# Findings: relation prediction at matched learning rate on UMLS

Paper: Chen, Minervini, Riedel and Stenetorp, "Relation Prediction as an Auxiliary Training Objective for Improving Multi-Relational Graph Representations", AKBC 2021 (arXiv 2110.02834v1). Target: Table 2, UMLS, ComplEx with and without the relation-prediction (RP) term.

## Primary result

With every setting matched between arms (lr 0.1, batch 100, 100 epochs, rank 1000, lambda 0.5 in the RP arm), adding the RP term lowered UMLS filtered test MRR. The mean paired difference in reciprocal rank (RP minus entity only) over 1,322 test queries, each averaged over 3 seeds, was -0.0076 (95% bootstrap CI -0.0123 to -0.0028, 10,000 resamples). The protocol verdict is rp_worse. Of the 1,322 queries, 169 differ between arms: 59 favour RP and 110 favour entity only. That clears the sealed floor of 50 discordant queries.

The paper reports the opposite direction: +0.011 (test MRR 0.971 with RP, 0.960 without). This is a difference in setup, not a failed replay. The paper tuned lr per arm and used 0.01 for RP and 0.10 for entity only, with batch 10 and up to 400 epochs. This study held lr at 0.1 in both arms and trained at batch 100 for 100 epochs. So the result says that at a matched lr and this shorter schedule the RP term does not help on UMLS. It does not say that the paper's tuned configuration fails.

## Control

The control is the entity-only arm (lambda 0), trained with every other setting identical. lr 0.1 is the paper's tuned value for entity-only UMLS (Table 9). Test MRR per seed (0, 1, 2):

| Arm | Seed 0 | Seed 1 | Seed 2 | Mean | Mean Hits@1 |
|---|---|---|---|---|---|
| Entity only (control) | 0.955 | 0.956 | 0.955 | 0.9555 | 0.922 |
| With RP | 0.947 | 0.948 | 0.949 | 0.9479 | 0.908 |

The control lands 0.0045 below the paper's 0.960. The RP arm lands 0.023 below the paper's 0.971.

## Mechanism check

The RP term did what it is meant to do on its own task: mean test relation-prediction MRR was 0.530 with RP and 0.432 without. So the auxiliary loss was active and learned relation ranking, and the entity-ranking drop happened anyway.

## What failed

- The first validation did not pass: 71 of 73 checks, with the 2 discordant-count checks failing. The analysis script counted 170 discordant queries (60 favour RP), but exact arithmetic gives 169 (59). Query 693 has ranks 3, 1, 1 (entity only) and 1, 1, 3 (with RP), an exact tie. A float residue of about 1.1e-16 from numpy's mean was counted as favouring RP. AMENDMENT-1.md moves the counts to exact rationals. Nothing else changes: the raw records, mean difference, CI and verdict stay the same. The second validation (results/amendment-1-validation.json) passed 73 of 73 checks and rejected 9 of 9 planted corruptions. The first record is kept unedited and marked superseded.
- Before the seal, on the development slice (valid, 1,304 queries, seed 0), the paper's ordering also did not appear at matched lr: 0.960 entity only, 0.949 with RP. RP at its tuned lr of 0.01 reached only 0.924 after 100 epochs, so it was undertrained at this step count. That is why the sealed design matches lr instead of copying the paper's per-arm lr.

## Reproducibility

A clean rerun (same locked environment, bytecode and caches disabled) reproduced all 7,932 test ranks across the 6 arm-seed trainings exactly, so the primary result is identical (results/rerun.json, matched true).

## Limits

- One dataset (UMLS), one model (ComplEx), one lambda (0.5), one matched lr (0.1).
- Batch 100 and 100 epochs, not the paper's batch 10 and up to 400 epochs with early stopping. The RP arm may need more steps or a lower lr to pass the control. This study does not test that.
- The observed effect (0.0076) is below the planned minimum detectable effect of 0.0099. The CI still excludes zero, but with 3 seeds and one split the size of the drop is not pinned down.
- The two directions of each test triple count as separate queries, as in the paper's MRR. They are not independent.
- The model is an independent reimplementation (src/kbc.py). The authors' code (CC BY-NC 4.0) was read but not run. The authors release no UMLS outputs, so nothing was replayed.

## Unrun

- The paper's configuration pair at batch 10 and up to 400 epochs, with lr 0.01 for RP and 0.10 for entity only. It did not fit the budget, and no command for it has been written or sealed.
- Tuning lr per arm on the development slice at the current schedule.
