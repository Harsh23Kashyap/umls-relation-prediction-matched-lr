# Claims

Every sentence and number that will appear on the site or in the email. Evidence paths are relative to the package folder.

## C1 (actual local execution)

With lr, batch size, epochs and rank matched, adding the relation-prediction term lowered UMLS filtered test MRR by 0.0076 on average over 1,322 test queries and 3 seeds (95% CI -0.0123 to -0.0028).

Evidence: results/amendment-1/analysis.json#/mean_diff, results/amendment-1/analysis.json#/ci95, results/amendment-1/analysis.json#/n_queries, results/amendment-1-validation.json#/passed

Display values: 0.0076, -0.0076, 1,322, 1322, 3, 95, -0.0123, -0.0028

## C2 (separately implemented local validation)

169 of 1,322 queries differ between arms: 59 favour relation prediction and 110 favour the entity-only control.

Evidence: results/amendment-1/analysis.json#/discordant, results/amendment-1/analysis.json#/rp_better_queries, results/amendment-1/analysis.json#/rp_worse_queries, results/amendment-1-validation.json#/passed

Display values: 169, 1,322, 1322, 59, 110

## C3 (actual local execution)

The entity-only control reached a mean test MRR of 0.9555 (seeds 0.955, 0.956, 0.955); the relation-prediction arm reached 0.9479 (0.947, 0.948, 0.949).

Evidence: results/main-run/entity_only-seed0.json#/entity/mrr, results/main-run/entity_only-seed1.json#/entity/mrr, results/main-run/entity_only-seed2.json#/entity/mrr, results/main-run/with_rp-seed0.json#/entity/mrr, results/main-run/with_rp-seed1.json#/entity/mrr, results/main-run/with_rp-seed2.json#/entity/mrr

Display values: 0.9555, 0.955, 0.956, 0.9479, 0.947, 0.948, 0.949

## C4 (actual local execution)

Mean Hits@1 was 0.922 for the control and 0.908 with relation prediction.

Evidence: results/main-run/entity_only-seed0.json#/entity/h1, results/main-run/entity_only-seed1.json#/entity/h1, results/main-run/entity_only-seed2.json#/entity/h1, results/main-run/with_rp-seed0.json#/entity/h1, results/main-run/with_rp-seed1.json#/entity/h1, results/main-run/with_rp-seed2.json#/entity/h1

Display values: 1, 0.922, 0.908

## C5 (authored diagnostic)

The paper reports +0.011 on UMLS (test MRR 0.971 with relation prediction, 0.960 without), using lr 0.01 and 0.10 per arm, batch 10 and up to 400 epochs; this study matched lr at 0.1 with batch 100 and 100 epochs, so the two results come from different setups.

Evidence: BASELINE_FIDELITY.md, PROTOCOL.md

Display values: 0.011, +0.011, 0.971, 0.960, 0.01, 0.10, 10, 400, 0.1, 100

## C6 (actual local execution)

The auxiliary term was active: mean test relation-prediction MRR was 0.530 with it and 0.432 without.

Evidence: results/amendment-1/analysis.json#/relation_mrr

Display values: 0.530, 0.432

## C7 (separately implemented local validation)

The first validation failed 2 of 73 checks because a float residue on one exactly tied query counted 170 discordant queries instead of 169; after Amendment 1 the second validation passed 73 of 73 checks and rejected 9 of 9 planted corruptions.

Evidence: results/main-run-validation.json#/passed, results/amendment-1-validation.json#/passed, results/validation-disposition.json, AMENDMENT-1.md

Display values: 2, 73, 170, 169, 1, 9

## C8 (clean rerun)

A clean rerun reproduced all 7,932 test ranks across the 6 arm-seed trainings exactly.

Evidence: results/rerun.json#/matched

Display values: 7,932, 7932, 6

## C9 (unrun)

The paper's own configuration pair (batch 10, up to 400 epochs, lr tuned per arm) was not run.

Evidence: PROTOCOL.md

Display values: 10, 400
