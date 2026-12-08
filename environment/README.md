# Environment

Fresh machine setup (macOS or Linux, CPU only):

1. Install uv (https://docs.astral.sh/uv/).
2. From this folder: `uv sync` (reads uv.lock; Python 3.11 or 3.12).
3. Put the UMLS split files (train.txt, valid.txt, test.txt from https://github.com/villmow/datasets_knowledge_embedding, other/umls) in `../../../cache/datasets/umls-villmow/`, or edit `DATA_DIR` in `../src/kbc.py`. Check the sha256 values listed in ../FEASIBILITY.md.
4. Run the tests: `.venv/bin/python -m pytest -q ../tests`.

No GPU, credentials or network access are needed after step 3.
