# Data and licenses

| Item | Source | License | In this package |
|---|---|---|---|
| Our code (src, scripts, tests, validate, website) | this package | MIT (LICENSE) | yes |
| UMLS train, valid and test splits | https://github.com/villmow/datasets_knowledge_embedding (other/umls); sha256 values in FEASIBILITY.md | MIT, Copyright (c) 2017 Tim Dettmers | no; downloaded into the shared cache. Concept and relation names appear in results and on the site. |
| Paper, arXiv 2110.02834v1 | https://arxiv.org/abs/2110.02834v1 | arXiv non-exclusive distribution license | no; cited only, reported numbers quoted |
| ssl-relation-prediction code, commit a050286 | https://github.com/facebookresearch/ssl-relation-prediction | CC BY-NC 4.0 | no; read only, nothing copied |
| Python dependencies (torch 2.5.1, numpy 1.26.4, scipy 1.13.1, pytest 8.3.3) | PyPI, pinned in environment/uv.lock | BSD-3-Clause (torch, numpy, scipy), MIT (pytest) | no; installed by uv |
| Website dev dependencies (Vite, TypeScript) | npm, pinned in website/package-lock.json | MIT, Apache 2.0 | no; installed by npm ci |

UMLS originates with Kok and Domingos, "Statistical Predicate Invention", ICML 2007, as the paper cites.
