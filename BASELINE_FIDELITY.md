# Baseline fidelity

Written on 2026-12-05 before the baseline ran. The Verdict section was added after the run.

## Reported

arXiv 2110.02834v1, Table 2, UMLS row, test split, filtered:

- Entity prediction only: MRR 0.960, Hits@1 0.930.
- With relation prediction: MRR 0.971, Hits@1 0.954.

Table 9 gives the best configurations: without RP, ComplEx d=1000, lr 0.10, batch 10, reg 0.00 (dev MRR 0.967626); with RP, ComplEx d=1000, lr 0.01, batch 10, reg 0.00, lambda 0.5 (dev MRR 0.971612). Appendix B.1: Adagrad, reciprocal triples, at most 400 epochs. One run per row, no seed variance reported.

The authors release pretrained embeddings only for FB15k-237, WN18RR, CoDEx and OGB datasets (README, "Pretrained Embeddings"), not for UMLS, and no UMLS logs or outputs. So this baseline is the smallest training run that can show the reported ordering, not a replay.

## Ours

- Code: an independent reimplementation in src/kbc.py of ComplEx with the 1vsAll objective, reciprocal relations and the lambda * log P(p | s, o) term. The upstream code (CC BY-NC 4.0) was read, not copied or run.
- Data: UMLS from villmow/datasets_knowledge_embedding (other/umls, MIT): 5,216 train, 652 valid, 661 test triples, 135 entities, 46 relations. sha256 values are in FEASIBILITY.md.
- Split used: valid only (the development slice). The test split is not touched before the seal.
- Differences from the paper: batch 100 instead of 10; 100 epochs instead of up to 400 with early stopping; no grid search; one seed (0); the same lr (0.1) in both arms, so the RP arm does not use its tuned lr of 0.01; lambda 0.5 as in Table 9; N3 weight 0 as in Table 9; init scale 1e-3.
- Metric: filtered MRR and Hits@{1,3,10} over 1,304 valid queries (652 triples, both directions), true answers from train, valid and test filtered out, rank = 1 + number of other candidates scoring at least the target.

## Tolerance

Stated before running:

- Level: each arm's valid MRR within 0.03 of the paper's Table 9 dev MRR (0.968 without RP, 0.972 with RP). Batch and epoch changes justify a wider band than a replay would.
- Ordering: with-RP valid MRR at least as high as entity-only valid MRR. With one seed and a reported gap of 0.004 on dev, a reversal smaller than 0.005 MRR is recorded as "ordering not resolved at one seed", not as a failure.
- Outside the level band: record the discrepancy, keep the run, and decide in this file whether the design changes before the seal.

## Verdict

Run: results/baseline-dev/metrics.json, receipt results/receipts/baseline-dev.json.gz (return code 0, 30.8 s), actual local execution, seed 0, valid split, 1,304 queries.

| Arm | Valid MRR | Hits@1 | Hits@3 | Hits@10 | Relation-prediction MRR |
|---|---|---|---|---|---|
| Entity only (lambda 0, lr 0.1) | 0.960 | 0.932 | 0.984 | 0.998 | 0.450 |
| With RP (lambda 0.5, lr 0.1) | 0.949 | 0.911 | 0.987 | 0.998 | 0.562 |

- Level: within tolerance for both arms. Entity only is 0.008 below the paper's dev 0.968; with RP is 0.023 below the paper's dev 0.972.
- Ordering: not reproduced. With RP is 0.010 below entity only, beyond the 0.005 band stated above. Of 1,304 queries, 105 differ in reciprocal rank between arms: 42 favour RP and 63 favour entity only.
- Follow-up dev check (results/dev-check-rp-lr001, receipt results/receipts/dev-check-rp-lr001.json.gz): the RP arm at the paper's lr 0.01 reached valid MRR 0.924, so at batch 100 and 100 epochs lr 0.01 undertrains, and the paper's configuration pair (batch 10, up to 400 epochs) was not run in this stage's time box.
- Decision: the paper's ordering is not shown under matched lr at one seed. The design changes before the seal: the sealed run asks whether the RP gain survives matched lr, batch and epochs (PROTOCOL.md), rather than treating the paper's ordering as a confirmed baseline.
