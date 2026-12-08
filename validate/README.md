# validate

- `validate_main_run.py <run_dir> <out.json> [analysis.json]`: recomputes every arm-seed metric, the primary endpoint, the discordant counts, the bootstrap CI (its own resampler), the verdict and the dataset hashes from raw ranks, without importing the producer code. It also checks that 9 planted corruptions are rejected. It never overwrites an existing record.
- `compare_rerun.py`: compares a rerun folder with the main run (ranks exact, MRR and primary within 0.002) and writes the rerun record.
