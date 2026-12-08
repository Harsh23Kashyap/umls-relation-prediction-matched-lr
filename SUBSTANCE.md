# Substance

## What an expert learns

On UMLS with ComplEx, the relation-prediction term's reported gain did not appear when lr, batch and epochs were matched between arms (lr 0.1, batch 100, 100 epochs): it lowered filtered test MRR by 0.0076 (95% CI -0.0123 to -0.0028, 1,322 queries, 3 seeds) while raising relation-prediction MRR from 0.432 to 0.530, which suggests the paper's gain depends on the per-arm lr (0.01 for RP) and the longer batch 10 schedule.

## Strongest objection

The comparison handicaps the RP arm: the paper tuned lr separately and found 0.01 best for RP, and this study fixed it at 0.1, the entity-only optimum, with 100 epochs instead of up to 400 and batch 100 instead of 10. A negative result at a configuration the authors did not recommend says little about their method, and the observed effect (0.0076) is below the planned minimum detectable effect (0.0099). The fair test, per-arm tuned lr at batch 10 and up to 400 epochs, is unrun.

## Auditor verdict

Accept. Every one of the 9 claims resolves to its evidence (numbers recomputed from the JSON pointers in this audit), the amended validation passed 73 of 73 checks with 9 of 9 planted corruptions rejected, and a clean rerun matched all 7,932 ranks. The result is narrow and stated as narrow: one dataset, one matched configuration, an effect (0.0076) below the planned minimum detectable effect (0.0099) although its 95% CI (-0.0123 to -0.0028) excludes zero. The site, findings and email all frame the opposite direction as a setup difference and say the paper's own configuration pair was not run. It is accepted as a small, honest check, not as evidence against the paper.
