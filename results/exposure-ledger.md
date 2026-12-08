# Exposure ledger

Every look at evaluation data before and after the seal.

| Date | Split | Run | What was seen | Effect on design |
|---|---|---|---|---|
| 2026-12-05 | valid (1,304 queries) | 1 epoch smoke run, lambda 0.5 | MRR 0.849 | none (timing only) |
| 2026-12-05 | valid | results/baseline-dev, seed 0, lr 0.1, both arms | entity MRR 0.960 vs 0.949; relation MRR 0.450 vs 0.562 | ordering reversed; hypothesis and primary contrast set to matched lr |
| 2026-12-05 | valid | results/dev-check-rp-lr001, seed 0, RP at lr 0.01 | entity MRR 0.924; relation MRR 0.560 | lr 0.01 at batch 100 and 100 epochs undertrains; not used as an arm |
| 2026-12-05 | test | none | not looked at before the seal | n/a |
| 2026-12-05 | test (1,322 queries) | results/main-run, sealed run, seeds 0 to 2, both arms, first and only look | mean RR difference (RP minus entity only) -0.0076, 95% CI -0.0123 to -0.0028 | none (after the seal) |
