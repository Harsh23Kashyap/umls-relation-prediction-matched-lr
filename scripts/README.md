# scripts

- `run_main.py`: the sealed main run (2 arms by 3 seeds). Refuses to run if the seal in `results/freeze.json` does not match, and never writes into an existing results folder.
- `analyze.py`: primary endpoint, bootstrap CI and verdict from a run folder.
- `analyze_amendment1.py`: AMENDMENT-1 analysis (discordant counts on exact rationals); reuses `analyze.py` unchanged.
- `baseline_dev.py`, `dev_check.py`: development-slice runs made before the seal.
