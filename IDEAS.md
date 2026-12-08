# Ideas

## Candidates

1. Matched-lr ablation on UMLS: toggle the RP term with lr, batch and epochs fixed, 3 seeds, paired per test query. Tests whether the Table 2 UMLS gain survives without the lr change.
2. Lambda sensitivity on UMLS at matched lr: lambda in {0, 0.125, 0.5, 2}. The paper tunes lambda per dataset but its ablations fix lambda = 1.
3. Seed variance for the small datasets: rerun Table 2's Kinship and Nations rows over 5 seeds, which Table 4 does for the large datasets only.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself (arXiv 2110.02834v1), whose Figure 1 and Section 4.2.1 ablations vary predicate count and embedding size with lambda fixed at 1, but not lr with RP toggled.

## Chosen hypothesis

Candidate 1. Mechanism: the RP term adds a second softmax loss on the same entity and relation embeddings. At an lr tuned for the entity loss alone, the extra gradient on the entity vectors may trade entity-ranking quality for relation-ranking quality. The development slice (one seed, valid) showed exactly that trade: relation-prediction MRR rose from 0.450 to 0.562 while entity MRR fell from 0.960 to 0.949.

Hypothesis: with lr 0.1, batch 100 and 100 epochs fixed in both arms, adding the RP term (lambda 0.5) does not raise UMLS filtered test MRR. Outcomes that can be told apart:

- rp_worse: 95% interval for the paired mean difference below 0 (supports the trade-off).
- tie: interval inside plus or minus 0.005.
- rp_better: interval above 0 (the paper's ordering holds without the lr change; the hypothesis is rejected).
- inconclusive: anything else, or fewer than 50 discordant queries.

The mechanism check is that the RP arm's relation-prediction MRR exceeds the entity-only arm's. If it does not, the term is not acting and the primary result is not read as evidence about it.
