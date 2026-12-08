# Gap

## Demonstrated

arXiv 2110.02834v1 adds lambda * log P(p | s, o) to the 1vsAll link-prediction loss. On UMLS, Kinship and Nations (Table 2) and on WN18RR, FB15k-237 and Aristo-v4 (Table 3) the term raises filtered test MRR, for example UMLS 0.960 to 0.971 and FB15k-237 0.366 to 0.388. Assumptions: a per-dataset grid search over model, rank, lr, batch, regulariser and lambda (Appendix B.1); the small-dataset rows are one run each; the significance test (Table 4, Wilcoxon over 5 seeds) covers only the large datasets.

## Reproducible here

UMLS (135 entities, 46 relations, 5,216 train triples) trains on a laptop CPU in about 0.3 s per epoch with ComplEx d=1000 at batch 100 (measured, results/baseline-dev/progress.jsonl). A 100-epoch arm takes about 15 s. The large datasets do not fit the 2-hour budget.

## Weakness

The Table 9 best configurations for UMLS differ in more than the RP term: entity-only uses lr 0.10, with-RP uses lr 0.01 and lambda 0.5. The reported UMLS gain therefore mixes the auxiliary objective with a learning-rate change, and it has no seed variance. On our development slice at matched lr 0.1 (one seed), the RP arm scored lower: valid MRR 0.949 against 0.960 (BASELINE_FIDELITY.md).

## Prior work

The paper's own ablations (Figure 1, Section 4.2.1) fix lambda at 1 and vary the number of predicates and the embedding size; they do not hold lr fixed while toggling RP on the small datasets. No later work was searched at quick depth.

## Outcomes

- Useful: at matched lr, batch and epochs, over 3 seeds, the paired test MRR difference has a 95% interval that excludes 0 in either direction, with the mechanism check passing (RP raises relation-prediction MRR).
- Tie: the interval lies inside plus or minus 0.005 MRR.
- Failure or uninformative: the interval straddles 0 and a margin bound, fewer than 50 test queries differ between arms, or the mechanism check fails.
