"""ComplEx with the 1vsAll objective and an optional relation-prediction term.

Independent reimplementation of the objective described in arXiv 2110.02834v1, Section 3
(no upstream code copied). Reciprocal relations are added, so (?, p, o) queries are
answered as (o, p_inv, ?).
"""
import json
import os
import time

import numpy as np
import torch
import torch.nn.functional as F

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "cache", "datasets", "umls-villmow")


def load(data_dir=DATA_DIR):
    splits = {}
    for name in ("train", "valid", "test"):
        with open(os.path.join(data_dir, f"{name}.txt")) as f:
            splits[name] = [tuple(line.rstrip("\n").split("\t")) for line in f if line.strip()]
    ents = sorted({e for rows in splits.values() for s, _, o in rows for e in (s, o)})
    rels = sorted({p for rows in splits.values() for _, p, _ in rows})
    ei = {e: i for i, e in enumerate(ents)}
    ri = {r: i for i, r in enumerate(rels)}
    arr = {k: np.array([[ei[s], ri[p], ei[o]] for s, p, o in v], dtype=np.int64) for k, v in splits.items()}
    return arr, len(ents), len(rels)


def with_reciprocal(triples, n_rel):
    inv = triples[:, [2, 1, 0]].copy()
    inv[:, 1] += n_rel
    return np.concatenate([triples, inv])


class ComplEx(torch.nn.Module):
    def __init__(self, n_ent, n_rel2, rank, init=1e-3):
        super().__init__()
        self.rank = rank
        self.ent = torch.nn.Embedding(n_ent, 2 * rank)
        self.rel = torch.nn.Embedding(n_rel2, 2 * rank)
        with torch.no_grad():
            self.ent.weight.mul_(init)
            self.rel.weight.mul_(init)

    def split(self, x):
        return x[..., : self.rank], x[..., self.rank:]

    def forward(self, batch):
        s_re, s_im = self.split(self.ent(batch[:, 0]))
        p_re, p_im = self.split(self.rel(batch[:, 1]))
        o_re, o_im = self.split(self.ent(batch[:, 2]))
        E_re, E_im = self.split(self.ent.weight)
        R_re, R_im = self.split(self.rel.weight)
        obj = (s_re * p_re - s_im * p_im) @ E_re.T + (s_re * p_im + s_im * p_re) @ E_im.T
        rel = (s_re * o_re + s_im * o_im) @ R_re.T + (s_re * o_im - s_im * o_re) @ R_im.T
        factors = (torch.sqrt(s_re ** 2 + s_im ** 2), torch.sqrt(p_re ** 2 + p_im ** 2), torch.sqrt(o_re ** 2 + o_im ** 2))
        return obj, rel, factors


def n3(factors):
    return sum(torch.sum(torch.abs(f) ** 3) for f in factors) / factors[0].shape[0]


def train(arr, n_ent, n_rel, rank, lam, lr, epochs, batch_size, reg, seed, log=None):
    torch.manual_seed(seed)
    np.random.seed(seed)
    torch.set_num_threads(4)
    train_t = torch.from_numpy(with_reciprocal(arr["train"], n_rel))
    model = ComplEx(n_ent, 2 * n_rel, rank)
    opt = torch.optim.Adagrad(model.parameters(), lr=lr)
    g = torch.Generator().manual_seed(seed)
    for ep in range(epochs):
        t0 = time.time()
        perm = train_t[torch.randperm(len(train_t), generator=g)]
        total = 0.0
        for i in range(0, len(perm), batch_size):
            b = perm[i:i + batch_size]
            obj, rel, factors = model(b)
            loss = F.cross_entropy(obj, b[:, 2])
            if lam > 0:
                loss = loss + lam * F.cross_entropy(rel, b[:, 1])
            if reg > 0:
                loss = loss + reg * n3(factors)
            opt.zero_grad()
            loss.backward()
            opt.step()
            total += loss.item() * len(b)
        if log is not None:
            log({"epoch": ep + 1, "loss": total / len(perm), "seconds": round(time.time() - t0, 3)})
    return model


@torch.no_grad()
def evaluate(model, arr, n_rel, split):
    """Filtered ranks for every (s, p, ?) and (o, p_inv, ?) query, plus relation-prediction ranks."""
    known = {}
    for t in with_reciprocal(np.concatenate([arr["train"], arr["valid"], arr["test"]]), n_rel):
        known.setdefault((int(t[0]), int(t[1])), set()).add(int(t[2]))
    q = torch.from_numpy(with_reciprocal(arr[split], n_rel))
    obj, rel, _ = model(q)
    ranks = []
    for i in range(len(q)):
        s, p, o = (int(x) for x in q[i])
        sc = obj[i].clone()
        target = sc[o].item()
        sc[list(known[(s, p)])] = -1e6
        ranks.append(1 + int((sc >= target).sum()))
    rel_true = rel.gather(1, q[:, 1:2])
    rel_ranks = (1 + (rel > rel_true).sum(1)).tolist()
    return {"queries": q.tolist(), "ranks": ranks, "rel_ranks": rel_ranks}


def summary(ranks):
    r = np.array(ranks, dtype=float)
    return {"n": int(len(r)), "mrr": float(np.mean(1 / r)), "h1": float(np.mean(r <= 1)),
            "h3": float(np.mean(r <= 3)), "h10": float(np.mean(r <= 10))}


def dump(obj):
    return json.dumps(obj, sort_keys=True)
