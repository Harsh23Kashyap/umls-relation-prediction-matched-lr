# Selection

Speed-first selection: at most 2 candidates, and I took the first that passed the feasibility gate. Candidate 1 passed, so candidate 2 was listed and not gated.

## Candidate 1: Relation Prediction as an Auxiliary Training Objective for Improving Multi-Relational Graph Representations

- Venue and year: AKBC 2021 (arXiv 2110.02834v1, 6 Oct 2021)
- Authors: Yihong Chen (UCL; Facebook AI Research), Pasquale Minervini (UCL), Sebastian Riedel (UCL; Facebook AI Research), Pontus Stenetorp (UCL). The professor is author 2 of 4. Affiliations come from the arXiv source author block. This is the same person: the Research Explorer lists him as an Edinburgh NLP lecturer working on knowledge graphs, and the arXiv record carries his name with a UCL address from his time there.
- Open access: https://arxiv.org/abs/2110.02834v1 (PDF sha256 aa150c15fb862ccef9867b9f66d66a212b6d621bce51e8b613711f91d5c86708)
- Code: https://github.com/facebookresearch/ssl-relation-prediction at commit a050286473933b6b7b743db43db3529bd305359a. License: CC BY-NC 4.0 (I read the LICENSE file, which opens with "Attribution-NonCommercial 4.0 International"). Pure PyTorch, about 2,100 lines. Its imports include wandb, ogb and networkx, which install with pip. A non-commercial personal study fits the license as long as attribution is kept.
- Data: UMLS, Kinship and Nations (Kok and Domingos 2007). The paper's README links a copy at https://github.com/villmow/datasets_knowledge_embedding (MIT License, "Copyright (c) 2017 Tim Dettmers"). UMLS train.txt is 260,012 bytes, and the paper reports 5,216 triples. WN18RR and FB15k-237 are public too.
- Feasibility gate:
  - Authorship: pass (verified above).
  - Access: pass (arXiv PDF and LaTeX source downloaded).
  - Artifact: pass (licensed code; I read the relation-prediction loss in src/engines.py and ComplEx.forward in src/models.py).
  - Data: pass (public, MIT-licensed copy, under 1 MB per small dataset).
  - Compute fit: pass on the small datasets. The paper's Table 2 result (UMLS: 135 entities, 46 relations, 5,216 training triples) trains ComplEx against 135 candidate entities per query. With a batch size above the paper's 10 and a capped epoch count, one with/without pair should finish in well under 15 minutes on a laptop CPU. This is an estimate, not a timing; the baseline stage must measure it. The FB15k-237 headline (rank 1000, up to 400 epochs, trained on a 16 GB GPU per the README) does not fit the budget.
  - Scale: partial. The paper says (Section 4.2.1, Figure 2) that "At small embedding sizes, perturbing relations makes little difference" on FB15k-237. The small-dataset result in Table 2 uses d = 1000 to 2000, which is cheap at 135 entities. So the reproduction keeps the paper's embedding size and cuts the epochs and the grid search instead.
- Substance scores: scientific value 20/30 (a simple, general objective that the reported tables back up), centrality 20/25 (his knowledge-graph line of work, though he is a middle author), headroom 15/20 (the paper tuned lambda per dataset with a grid search, while the ablations fix lambda = 1, so lambda sensitivity is open), scale invariance 9/15 (the effect is reported to shrink at small embedding sizes), application and fit 8/10 (CPU-only, pip, public data). Total 72/100.

## Candidate 2: Complex Query Answering with Neural Link Predictors

- Venue and year: ICLR 2021, oral presentation (arXiv 2011.03459)
- Authors (from the arXiv record): Erik Arakelyan, Daniel Daza, Pasquale Minervini, Michael Cochez. The professor is author 3 of 4.
- Not gated: candidate 1 passed first, so no code, license, data or compute checks were made for this paper.

## Chosen paper

Chosen paper: Relation Prediction as an Auxiliary Training Objective for Improving Multi-Relational Graph Representations (Chen, Minervini, Riedel, Stenetorp, AKBC 2021). It won because it passed the gate first, and it fits the stage card's preference for a small link-prediction experiment with a pip install, public data and no LLM generation. The experiment to reproduce is Table 2 (UMLS first): ComplEx trained with and without the relation-prediction term, compared on filtered test MRR and Hits@1.
