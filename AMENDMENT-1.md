# Amendment 1: discordant counts on exact rationals

Date: 2026-12-05. Written after the sealed run and after its validation, so it changes only how counts are computed, not the data, the runs or the primary endpoint.

## Cause

The first validation (results/main-run-validation.json) did not pass: 71 of 73 checks passed and the 2 failing checks were the discordant counts. scripts/analyze.py counts a query as discordant when the float difference of seed-averaged reciprocal ranks is nonzero. Query 693 has ranks 3, 1, 1 (entity only) and 1, 1, 3 (with RP), so the two seed averages are equal, but numpy's float mean sums them in a different order and leaves a residue of about 1.1e-16, which the script counts as favouring RP. In exact arithmetic 169 of 1,322 queries are discordant (59 favour RP, 110 favour entity only); analysis.json reports 170 (60 and 110).

## Change

The discordant, rp_better and rp_worse counts are computed on exact rationals: for each query, the sum over seeds of Fraction(1, rank) per arm, compared exactly. The primary mean difference, the bootstrap CI (10,000 resamples, generator seed 0), the margin, the verdict order and the floor of 50 are unchanged. The sealed files (PROTOCOL.md, scripts/analyze.py) are not edited.

## New outputs

- scripts/analyze_amendment1.py writes results/amendment-1/analysis.json from the raw records in results/main-run, which are read, not copied or changed.
- validate/validate_main_run.py runs again into results/amendment-1-validation.json, with its own corruption tests.
- results/validation-disposition.json names the first record as superseded by the new one.

## Effect on results

Mean paired difference -0.0076, CI -0.0123 to -0.0028 and verdict rp_worse do not change. The discordant count goes from 170 to 169, still above the floor of 50.
