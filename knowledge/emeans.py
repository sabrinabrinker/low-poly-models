"""
Spherical e-means for small embedding sets, after Bessa et al. 2026,
"e-means: outperforming k-means (in one-tenth the epochs)", arXiv 2611.09501,
and the reference code in Faiss contrib/e_means (README read 2026-12-20).

What is kept from the paper:
  - centroids as a ratio of exponential moving averages, c_j = S_j / N_j,
    updated once per mini-batch (Eq 2 and 4)
  - cosine-annealed step size alpha(t) from alpha0 down to 0.1 * alpha0 (Eq 5)
  - cost-based revival every 5 batches: a cluster's removal cost R_j is the
    running sum of (d2 - d1) over its points; its long axis U_j is tracked
    with Oja's rule; a cheap cluster (R_j < 0.3 * median R, or R_j <= 0) is
    moved to split the longest-axis cluster when (2 / pi) * |U_l| > R_j
  - finalisation: exact means of the last full assignment
  - spherical mode: inputs are unit vectors, centroids are renormalised,
    assignment is by largest dot product, error is sum(2 - 2 * similarity)

What is not: scaling laws for batch size and alpha0 (fit for n >= 1e5,
far beyond a few hundred notes), GPU paths, the balanced variant.
"""

from __future__ import annotations

import math

import numpy as np


def _unit(M: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(M, axis=-1, keepdims=True)
    n[n == 0] = 1
    return M / n


def spherical_emeans(X: np.ndarray, k: int, epochs: int = 25, batch: int = 32,
                     alpha0: float = 0.5, seed: int = 0, revive_every: int = 5,
                     cheap_frac: float = 0.3) -> dict:
    """Cluster unit vectors X (n x d) into k clusters. Returns labels, centroids,
    per-cluster removal cost and axis strength, the objective and revival count."""
    rng = np.random.default_rng(seed)
    n, d = X.shape
    k = min(k, n)
    C0 = X[rng.choice(n, k, replace=False)].copy()
    N = np.full(k, 1e-10)
    S = C0 * N[:, None]
    R = np.zeros(k)                      # running removal cost
    U = _unit(rng.normal(size=(k, d))) * 1e-6   # running long axis (Oja)
    steps = epochs * max(1, math.ceil(n / batch))
    t = 0
    revivals = 0
    for _ in range(epochs):
        order = rng.permutation(n)
        for s in range(0, n, batch):
            idx = order[s:s + batch]
            xb = X[idx]
            a = alpha0 * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * t / steps)))
            C = _unit(S / N[:, None])
            sims = xb @ C.T
            top2 = np.argsort(-sims, axis=1)[:, :2]
            lab = top2[:, 0]
            d1 = 2 - 2 * sims[np.arange(len(idx)), top2[:, 0]]
            d2 = 2 - 2 * sims[np.arange(len(idx)), top2[:, 1]] if k > 1 else d1
            cnt = np.bincount(lab, minlength=k).astype(float)
            sm = np.zeros((k, d))
            np.add.at(sm, lab, xb)
            rc = np.zeros(k)
            np.add.at(rc, lab, d2 - d1)
            # Oja-style long-axis estimate from residuals of each cluster's batch points
            ua = np.zeros((k, d))
            u_hat = _unit(U)
            res = xb - C[lab]
            proj = np.einsum("ij,ij->i", res, u_hat[lab])
            np.add.at(ua, lab, proj[:, None] * res)
            N = (1 - a) * N + a * cnt
            S = (1 - a) * S + a * sm
            R = (1 - a) * R + a * rc
            U = (1 - a) * U + a * ua
            t += 1
            if k > 2 and revive_every and t % revive_every == 0 and t < steps * 0.9:
                revivals += _revive(S, N, R, U, cheap_frac)
    # Finalisation: exact assignment and exact (renormalised) means.
    C = _unit(S / N[:, None])
    sims = X @ C.T
    labels = sims.argmax(axis=1)
    for j in range(k):
        m = labels == j
        if m.any():
            C[j] = _unit(X[m].mean(axis=0, keepdims=True))[0]
    sims = X @ C.T
    labels = sims.argmax(axis=1)
    srt = np.sort(sims, axis=1)
    margin = srt[:, -1] - (srt[:, -2] if k > 1 else 0)
    cost = np.zeros(k)
    np.add.at(cost, labels, 2 * margin)          # exact removal cost (d2 - d1 = 2*(s1 - s2))
    axis = np.zeros(k)
    for j in range(k):
        m = labels == j
        if m.sum() >= 2:
            res = X[m] - C[j]
            ev = np.linalg.eigvalsh(res.T @ res if res.shape[0] > res.shape[1] else res @ res.T)
            axis[j] = float(ev[-1])               # top eigenvalue of residual scatter
    return {"labels": labels, "centroids": C, "objective": float((2 - 2 * sims.max(axis=1)).sum()),
            "removal_cost": cost, "axis": axis, "margin": margin, "revivals": revivals}


def _revive(S, N, R, U, cheap_frac) -> int:
    med = float(np.median(R))
    cand = [j for j in np.argsort(R) if R[j] <= 0 or R[j] < cheap_frac * med]
    norms = np.linalg.norm(U, axis=1)
    moved = 0
    used = set()
    for j in cand:
        order = [l for l in np.argsort(-norms) if l != j and l not in used]
        if not order:
            break
        l = order[0]
        if not (R[j] <= 0 or (2 / math.pi) * norms[l] > R[j]):
            continue
        u = U[l] / (norms[l] or 1)
        c = S[l] / N[l]
        s = math.sqrt(2 * norms[l] / (math.pi * max(N[l], 1e-9)))
        half = N[l] / 2
        S[j], N[j] = (c - s * u) * half, half
        S[l], N[l] = (c + s * u) * half, half
        R[j] = R[l] = 0.0
        U[j] = U[l] = U[l] * 0.5
        used.update((j, l))
        moved += 1
    return moved


def silhouette(X: np.ndarray, labels: np.ndarray) -> float:
    D = 1 - X @ X.T
    ks = np.unique(labels)
    if len(ks) < 2:
        return 0.0
    s = []
    for i in range(len(X)):
        own = labels == labels[i]
        own[i] = False
        if not own.any():
            s.append(0.0)
            continue
        a = D[i, own].mean()
        b = min(D[i, labels == c].mean() for c in ks if c != labels[i])
        s.append((b - a) / max(a, b))
    return float(np.mean(s))


def ari(a: np.ndarray, b: np.ndarray) -> float:
    """Adjusted Rand index between two labelings."""
    n = len(a)
    ca, cb = np.unique(a, return_inverse=True)[1], np.unique(b, return_inverse=True)[1]
    M = np.zeros((ca.max() + 1, cb.max() + 1))
    np.add.at(M, (ca, cb), 1)
    comb = lambda x: x * (x - 1) / 2
    sij = comb(M).sum()
    sa, sb = comb(M.sum(1)).sum(), comb(M.sum(0)).sum()
    exp = sa * sb / comb(n)
    mx = (sa + sb) / 2
    return float((sij - exp) / (mx - exp)) if mx != exp else 1.0


def coassociation(X: np.ndarray, k: int, seeds: int = 10, **kw) -> tuple[np.ndarray, list[dict]]:
    """Fraction of runs in which each pair of points shares a cluster."""
    runs = [spherical_emeans(X, k, seed=s, **kw) for s in range(seeds)]
    n = len(X)
    C = np.zeros((n, n))
    for r in runs:
        L = r["labels"]
        C += L[:, None] == L[None, :]
    return C / seeds, runs


def choose_k(X: np.ndarray, ks, seeds: int = 6) -> list[dict]:
    rows = []
    for k in ks:
        runs = [spherical_emeans(X, k, seed=s) for s in range(seeds)]
        stab = np.mean([ari(runs[i]["labels"], runs[j]["labels"])
                        for i in range(seeds) for j in range(i + 1, seeds)])
        sil = np.mean([silhouette(X, r["labels"]) for r in runs])
        obj = np.mean([r["objective"] for r in runs])
        rows.append({"k": k, "stability": round(float(stab), 3), "silhouette": round(float(sil), 4),
                     "objective": round(float(obj), 2)})
    return rows
