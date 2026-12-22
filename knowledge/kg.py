#!/usr/bin/env python3
"""
GraphRAG Zero-style knowledge graph over the research notes in knowledge/corpus.

No LLM calls anywhere. The graph comes from the geometry of text embeddings
(TF-IDF folded into an LSA space with numpy SVD), plus the research tree
recorded in each note (parent and from_lead).

Commands
  build              parse notes, embed, build graph, find communities, write graph.json
  query "text"       local retrieval: best notes plus graph neighbours, diverse (MMR)
  query -g "text"    global retrieval: one representative per relevant community
  query -r "text"    routed retrieval: probe the nearest e-means topic centroids (IVF style)
  stats              counts, depth histogram, communities
  refine             e-means topic report: merge and split candidates, thin topics, bridges
  frontier           research leads no note answers yet
  screen             for each open lead, the existing notes that may already answer it
                     (decide, then add the lead to that note's `answers:` or research it)
  check              structural problems in the notes (parents, depths, leads)
  validate           hit rate and recall per retrieval mode on knowledge/eval/queries.json

Refinement follows Meta FAIR's e-means (Bessa et al. 2026, arXiv 2611.09501; see
emeans.py): spherical e-means topics, k chosen by seed stability, co-assignment
consensus edges added before Louvain, and cost/axis diagnostics per topic.

Needs numpy only. Blender's bundled Python has it:
  /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 knowledge/kg.py build
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import emeans as em  # noqa: E402

ROOT = Path(__file__).resolve().parent
CORPUS = ROOT / "corpus"
GRAPH = ROOT / "graph.json"
SOURCES = ROOT / "sources"   # imported packages; relations.json is written by ingest_seed.py
EVAL = ROOT / "eval" / "queries.json"

DIMS = 96          # LSA dimensions (capped by corpus size)
KNN = 6            # similarity neighbours per note
MIN_SIM = 0.12     # drop weaker similarity edges
SEED = 7
K_MIN, K_MAX = 6, 16   # e-means topic counts to sweep
CO_SEEDS = 20          # e-means runs for co-assignment consensus
CO_MIN = 0.7           # pairs together in at least this share of runs
CO_NEIGHBOURS = 10     # only among each note's nearest neighbours
CONSENSUS_WEIGHT = 0.5
CHEAP_FRAC = 0.3       # e-means revival threshold: cost < 0.3 x median
THIN = 3               # topics this small are flagged as gaps
BRIDGE_Q = 0.1         # lowest-margin 10% of notes are bridges between topics

STOP = set("""
a about above after again against all also am an and any are as at be because been before being below
between both but by can could did do does doing down during each few for from further had has have
having he her here hers him his how i if in into is it its itself just me more most my no nor not now
of off on once only or other our out over own same she should so some such than that the their them
then there these they this those through to too under until up very was we were what when where which
while who whom why will with would you your yours via per one two use used uses using without within
it's its' instead rather much many every only also than thus e.g eg i.e ie etc vs versus like
""".split())

HEADER = re.compile(r"^## (?P<id>[\w.\-]+) \| (?P<title>.+)$")
FIELD = re.compile(r"^(topic|depth|parent|from_lead|sources|tags|leads|kind|path|based_on|answers|scope):\s*(.*)$")
KINDS = ("research", "artifact", "discovery")


# ----------------------------------------------------------------------------- parsing

def parse_corpus(corpus: Path = CORPUS) -> list[dict]:
    notes: list[dict] = []
    for path in sorted(corpus.glob("*.md")):
        cur = None
        body: list[str] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            m = HEADER.match(line)
            if m:
                if cur:
                    cur["text"] = "\n".join(body).strip()
                    notes.append(cur)
                cur = {"id": m["id"], "title": m["title"].strip(), "file": path.name,
                       "topic": "", "depth": 0, "parent": None, "from_lead": "",
                       "sources": [], "tags": [], "leads": [],
                       "kind": "research", "path": [], "based_on": [], "answers": [], "scope": ""}
                body = []
                continue
            if cur is None:
                continue
            f = FIELD.match(line)
            if f and not body:
                key, val = f[1], f[2].strip()
                if key == "depth":
                    cur["depth"] = int(val or 0)
                elif key == "parent":
                    cur["parent"] = None if val in ("", "-") else val
                elif key == "sources":
                    cur["sources"] = [s.strip() for s in val.split(" ; ") if s.strip()]
                elif key == "tags":
                    cur["tags"] = [t.strip() for t in val.split(",") if t.strip()]
                elif key in ("leads", "answers"):
                    cur[key] = [l.strip() for l in val.split(";;") if l.strip()]
                elif key == "path":
                    cur["path"] = [s.strip() for s in val.split(" ; ") if s.strip()]
                elif key == "based_on":
                    cur["based_on"] = [s.strip() for s in val.split(",") if s.strip()]
                else:
                    cur[key] = val
                continue
            if line.strip() or body:
                body.append(line)
        if cur:
            cur["text"] = "\n".join(body).strip()
            notes.append(cur)
    return notes


def packages() -> list[dict]:
    """Imported knowledge packages: claims with provenance, and typed relations between notes."""
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(SOURCES.glob("*/relations.json"))]


def norm_lead(s: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()


# ----------------------------------------------------------------------------- embedding

def tokens(text: str) -> list[str]:
    words = [w for w in re.findall(r"[a-z0-9][a-z0-9_\-]*[a-z0-9]|[a-z0-9]", text.lower())
             if w not in STOP and not w.isdigit() and len(w) > 1]
    stems = [stem(w) for w in words]
    return stems + [f"{a}_{b}" for a, b in zip(stems, stems[1:])]


def stem(w: str) -> str:
    for suf in ("ings", "ing", "ies", "es", "s", "ed"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)] + ("y" if suf == "ies" else "")
    return w


def note_doc(n: dict) -> list[str]:
    # Title and tags count three times: they are the densest signal.
    head = " ".join([n["title"], " ".join(n["tags"]), n["topic"]])
    return tokens(head) * 3 + tokens(n["text"]) + tokens(n.get("from_lead", ""))


class Embedder:
    def __init__(self, docs: list[list[str]]):
        df = Counter()
        for d in docs:
            df.update(set(d))
        n = len(docs)
        vocab = sorted(t for t, c in df.items() if c >= 1 and (c >= 2 or "_" not in t))
        self.index = {t: i for i, t in enumerate(vocab)}
        self.idf = np.array([math.log((1 + n) / (1 + df[t])) + 1 for t in vocab])
        X = np.vstack([self.tfidf(d) for d in docs])
        k = max(2, min(DIMS, min(X.shape) - 1))
        U, S, Vt = np.linalg.svd(X, full_matrices=False)
        self.S, self.Vt = S[:k], Vt[:k]
        self.vectors = unit(U[:, :k] * self.S)

    def tfidf(self, doc: list[str]) -> np.ndarray:
        v = np.zeros(len(self.index))
        for t, c in Counter(doc).items():
            i = self.index.get(t)
            if i is not None:
                v[i] = (1 + math.log(c)) * self.idf[i]
        nrm = np.linalg.norm(v)
        return v / nrm if nrm else v

    def embed(self, text: str) -> np.ndarray:
        return unit((self.Vt @ self.tfidf(tokens(text)))[None, :])[0]


def unit(M: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(M, axis=1, keepdims=True)
    n[n == 0] = 1
    return M / n


# ----------------------------------------------------------------------------- graph

def similarity_edges(V: np.ndarray) -> dict[tuple[int, int], float]:
    sims = V @ V.T
    np.fill_diagonal(sims, -1)
    edges: dict[tuple[int, int], float] = {}
    for i in range(len(V)):
        for j in np.argsort(-sims[i])[:KNN]:
            s = float(sims[i, j])
            if s >= MIN_SIM:
                a, b = (i, int(j)) if i < j else (int(j), i)
                edges[(a, b)] = max(edges.get((a, b), 0.0), s)
    return edges


def lead_edges(notes: list[dict]) -> list[tuple[int, int, str]]:
    """Research-tree edges: parent -> child, and any note whose lead a note answers."""
    idx = {n["id"]: i for i, n in enumerate(notes)}
    by_lead = defaultdict(list)
    for i, n in enumerate(notes):
        for l in n["leads"]:
            by_lead[norm_lead(l)].append(i)
    out = set()
    for j, n in enumerate(notes):
        if n["parent"] in idx:
            out.add((idx[n["parent"]], j, "parent"))
        for lead in [n["from_lead"], *n["answers"]]:
            for i in by_lead.get(norm_lead(lead), []):
                if i != j and (i, j, "parent") not in out:
                    out.add((i, j, "answers"))
        for src in n["based_on"]:  # research note -> the artifact or discovery built on it
            if src in idx and idx[src] != j:
                out.add((idx[src], j, "implements"))
    linked = {(min(a, b), max(a, b)) for a, b, _ in out}
    for p in packages():  # typed relations count once per pair of notes
        for rel in p["relations"]:
            a, b = idx.get(rel["source"]), idx.get(rel["target"])
            if a is not None and b is not None and a != b and (min(a, b), max(a, b)) not in linked:
                linked.add((min(a, b), max(a, b)))
                out.add((a, b, "claim"))
    return sorted(out)


def louvain(n: int, edges: dict[tuple[int, int], float], seed: int = SEED) -> list[int]:
    """Louvain modularity communities (Blondel et al. 2008), deterministic order."""
    rng = np.random.default_rng(seed)
    adj = [defaultdict(float) for _ in range(n)]
    for (a, b), w in edges.items():
        adj[a][b] += w
        adj[b][a] += w
    node_comm = list(range(n))           # original node -> community
    while True:
        m2 = sum(sum(nb.values()) for nb in adj)  # 2m
        if m2 == 0:
            break
        k = [sum(nb.values()) for nb in adj]
        comm = list(range(len(adj)))
        tot = k[:]
        moved = True
        improved = False
        while moved:
            moved = False
            for i in rng.permutation(len(adj)):
                ci = comm[i]
                links = defaultdict(float)
                for j, w in adj[i].items():
                    if j != i:
                        links[comm[j]] += w
                tot[ci] -= k[i]
                best, gain = ci, links.get(ci, 0.0) - tot[ci] * k[i] / m2
                for c, w in links.items():
                    g = w - tot[c] * k[i] / m2
                    if g > gain + 1e-12:
                        best, gain = c, g
                tot[best] += k[i]
                if best != ci:
                    comm[i] = best
                    moved = improved = True
        if not improved:
            break
        labels = {c: x for x, c in enumerate(sorted(set(comm)))}
        comm = [labels[c] for c in comm]
        node_comm = [comm[c] for c in node_comm]
        new = [defaultdict(float) for _ in labels]
        for i, nb in enumerate(adj):
            for j, w in nb.items():
                new[comm[i]][comm[j]] += w
        adj = new
    labels = {c: x for x, c in enumerate(sorted(set(node_comm), key=node_comm.index))}
    return [labels[c] for c in node_comm]


def layout(n: int, edges: dict[tuple[int, int], float], comms: list[int], iters: int = 400) -> np.ndarray:
    """Fruchterman-Reingold style layout in [0, 1], seeded, communities start clustered."""
    rng = np.random.default_rng(SEED)
    nc = max(comms) + 1
    centres = np.array([[math.cos(2 * math.pi * c / nc), math.sin(2 * math.pi * c / nc)] for c in range(nc)])
    P = centres[comms] * 0.6 + rng.normal(0, 0.15, (n, 2))
    E = np.array(list(edges.keys())) if edges else np.zeros((0, 2), int)
    W = np.array(list(edges.values())) if edges else np.zeros(0)
    kk = math.sqrt(4.0 / n)
    t = 0.2
    for _ in range(iters):
        D = P[:, None, :] - P[None, :, :]
        dist = np.linalg.norm(D, axis=2) + 1e-6
        F = (D / dist[..., None] * (kk * kk / dist)[..., None]).sum(axis=1)
        if len(E):
            d = P[E[:, 0]] - P[E[:, 1]]
            dl = np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
            f = d / dl * (dl * dl / kk) * W[:, None]
            np.add.at(F, E[:, 0], -f)
            np.add.at(F, E[:, 1], f)
        F -= P * 0.05  # gravity
        step = np.linalg.norm(F, axis=1, keepdims=True) + 1e-9
        P += F / step * np.minimum(step, t)
        t *= 0.99
    P -= P.min(axis=0)
    P /= P.max(axis=0) + 1e-9
    return P


def community_labels(notes, emb, comms) -> list[dict]:
    out = []
    for c in range(max(comms) + 1):
        members = [i for i, x in enumerate(comms) if x == c]
        tf = Counter()
        for i in members:
            tf.update(t for t in note_doc(notes[i]) if "_" not in t)
        df = Counter()
        for n in notes:
            df.update(set(t for t in note_doc(n) if "_" not in t))
        scored = sorted(tf, key=lambda t: -tf[t] * math.log(len(notes) / df[t]))
        centroid = unit(emb.vectors[members].mean(axis=0, keepdims=True))[0]
        reps = sorted(members, key=lambda i: -float(emb.vectors[i] @ centroid))
        topics = Counter(notes[i]["topic"] for i in members).most_common()
        out.append({"id": c, "size": len(members), "terms": scored[:8],
                    "representatives": [notes[i]["id"] for i in reps[:3]],
                    "topics": topics, "members": [notes[i]["id"] for i in members]})
    return out


# ----------------------------------------------------------------------------- pipeline

def tree_weights(sim, tree, consensus=None):
    """Edge weights for community detection: similarity, a lighter pull from the
    research tree, and (after refinement) e-means co-assignment consensus."""
    w = dict(sim)
    for a, b, _ in tree:
        key = (min(a, b), max(a, b))
        w[key] = w.get(key, 0.0) + 0.25
    if consensus:
        for key, c in consensus.items():
            w[key] = w.get(key, 0.0) + CONSENSUS_WEIGHT * c
    return w


def modularity(n, edges, comms) -> float:
    m2 = 2 * sum(edges.values())
    if not m2:
        return 0.0
    k = np.zeros(n)
    inside = 0.0
    for (a, b), w in edges.items():
        k[a] += w
        k[b] += w
        if comms[a] == comms[b]:
            inside += 2 * w
    tot = defaultdict(float)
    for i in range(n):
        tot[comms[i]] += k[i]
    return inside / m2 - sum((t / m2) ** 2 for t in tot.values())


def refine(notes, emb, sim, tree, force_k: int | None = None) -> dict:
    """e-means refinement (Bessa et al. 2026): spherical e-means topics, chosen k by
    seed stability, co-assignment consensus edges, and a structural report from
    each topic's removal cost and long axis."""
    X = emb.vectors
    n = len(X)
    sweep = em.choose_k(X, range(K_MIN, min(K_MAX, n // 4) + 1), seeds=6)
    best = max(sweep, key=lambda r: (round(r["stability"], 2), r["silhouette"]))
    if force_k:
        best = next((r for r in sweep if r["k"] == force_k), None) or em.choose_k(X, [force_k], seeds=6)[0]
    k = best["k"]
    co, runs = em.coassociation(X, k, seeds=CO_SEEDS)
    final = min(runs, key=lambda r: r["objective"])
    labels = final["labels"]
    # Consensus edges: pairs that co-cluster in most seeds and are already near neighbours.
    sims = X @ X.T
    np.fill_diagonal(sims, -1)
    near = set()
    for i in range(n):
        for j in np.argsort(-sims[i])[:CO_NEIGHBOURS]:
            near.add((min(i, int(j)), max(i, int(j))))
    consensus = {(a, b): float(co[a, b]) for a, b in near if co[a, b] >= CO_MIN}
    base_w = tree_weights(sim, tree)
    ref_w = tree_weights(sim, tree, consensus)
    before = louvain(n, base_w)
    after = louvain(n, ref_w)
    cost, axis = final["removal_cost"], final["axis"]
    sizes = np.bincount(labels, minlength=k)
    per_note_cost = np.where(sizes > 0, cost / np.maximum(sizes, 1), 0)
    med_cost = float(np.median(per_note_cost[sizes > 0]))
    C = final["centroids"]
    csims = C @ C.T
    np.fill_diagonal(csims, -1)
    topics = []
    for j in range(k):
        members = [i for i in range(n) if labels[i] == j]
        if not members:
            continue
        flags = []
        if per_note_cost[j] < CHEAP_FRAC * med_cost:
            flags.append({"kind": "merge", "with": int(csims[j].argmax()),
                          "why": "low removal cost: its notes sit almost as close to another topic"})
        if len(members) >= 6 and (2 / math.pi) * axis[j] > cost[j]:
            halves = split_two(X[members])
            flags.append({"kind": "split", "why": "long axis: splitting would cut error more than this topic is worth",
                          "halves": [[notes[members[i]]["id"] for i in h][:4] for h in halves]})
        if len(members) <= THIN:
            flags.append({"kind": "thin", "why": "few notes: an under-researched topic"})
        order = sorted(members, key=lambda i: -float(X[i] @ C[j]))
        topics.append({"id": j, "size": len(members), "terms": top_terms(notes, members),
                       "representatives": [notes[i]["id"] for i in order[:3]],
                       "removal_cost_per_note": round(float(per_note_cost[j]), 4),
                       "axis": round(float(axis[j]), 4), "flags": flags,
                       "members": [notes[i]["id"] for i in members]})
    margin = final["margin"]
    cut = float(np.quantile(margin, BRIDGE_Q))
    second = np.argsort(-(X @ C.T), axis=1)[:, 1]
    bridges = [{"id": notes[i]["id"], "topics": [int(labels[i]), int(second[i])],
                "margin": round(float(margin[i]), 4)} for i in np.argsort(margin) if margin[i] <= cut]
    return {"k": k, "sweep": sweep, "labels": [int(x) for x in labels], "centroids": C,
            "consensus": consensus, "communities_before": before, "communities": after,
            "weights": ref_w, "topics": topics, "bridges": bridges,
            "metrics": {
                "emeans_objective": round(final["objective"], 3),
                "emeans_revivals": int(final["revivals"]),
                "seed_stability_ari": best["stability"],
                "silhouette": best["silhouette"],
                "modularity_before": round(modularity(n, base_w, before), 4),
                "modularity_after_on_same_graph": round(modularity(n, base_w, after), 4),
                "communities_before": len(set(before)), "communities_after": len(set(after)),
                "ari_louvain_vs_emeans_before": round(em.ari(np.array(before), labels), 3),
                "ari_louvain_vs_emeans_after": round(em.ari(np.array(after), labels), 3),
                "consensus_edges": len(consensus)}}


def split_two(Xs: np.ndarray) -> list[list[int]]:
    r = em.spherical_emeans(Xs, 2, epochs=15, batch=max(4, len(Xs) // 3), seed=SEED)
    return [[i for i in range(len(Xs)) if r["labels"][i] == h] for h in (0, 1)]


def top_terms(notes, members, n=8):
    tf, df = Counter(), Counter()
    for i in members:
        tf.update(t for t in note_doc(notes[i]) if "_" not in t)
    for x in notes:
        df.update(set(t for t in note_doc(x) if "_" not in t))
    return sorted(tf, key=lambda t: -tf[t] * math.log(len(notes) / df[t]))[:n]


class Pipeline:
    def __init__(self, refined: bool = True):
        self.notes = parse_corpus()
        if len(self.notes) < 3:
            sys.exit("need at least 3 notes")
        self.emb = Embedder([note_doc(n) for n in self.notes])
        self.sim = similarity_edges(self.emb.vectors)
        self.tree = lead_edges(self.notes)
        self.ref = refine(self.notes, self.emb, self.sim, self.tree)
        self.refined = refined
        self.comms = self.ref["communities"] if refined else self.ref["communities_before"]
        self.topics = self.ref["labels"]
        # Local expansion keeps the unrefined graph: in validation, consensus edges
        # helped community-level (global) retrieval but slightly hurt local recall.
        weights = tree_weights(self.sim, self.tree)
        self.nbrs = defaultdict(dict)
        for (a, b), w in weights.items():
            self.nbrs[a][b] = w
            self.nbrs[b][a] = w


def build() -> dict:
    P = Pipeline()
    notes, emb, ref = P.notes, P.emb, P.ref
    pos = layout(len(notes), ref["weights"], P.comms)
    cons = ref["consensus"]
    g = {
        "built_from": sorted({n["file"] for n in notes}),
        "method": {"embedding": f"TF-IDF (unigrams+bigrams, title/tags x3) -> LSA {emb.Vt.shape[0]}d",
                   "similarity_edges": f"cosine kNN k={KNN}, min {MIN_SIM}",
                   "topics": f"spherical e-means k={ref['k']} (chosen by seed stability), best of {CO_SEEDS} seeds",
                   "communities": "Louvain on similarity + research tree + e-means consensus edges"},
        "metrics": ref["metrics"],
        "k_sweep": ref["sweep"],
        "nodes": [{**{k: n[k] for k in ("id", "title", "topic", "depth", "parent", "from_lead",
                                         "sources", "tags", "leads", "text", "file", "kind", "path",
                                         "based_on", "answers", "scope")},
                   "community": P.comms[i], "emeans_topic": P.topics[i],
                   "x": round(float(pos[i, 0]), 4), "y": round(float(pos[i, 1]), 4)}
                  for i, n in enumerate(notes)],
        "edges": [{"source": notes[a]["id"], "target": notes[b]["id"], "kind": "similar",
                   "weight": round(w, 3), "consensus": round(cons.get((a, b), 0.0), 2)}
                  for (a, b), w in sorted(P.sim.items())]
                 + [{"source": notes[a]["id"], "target": notes[b]["id"], "kind": k, "weight": 1.0}
                    for a, b, k in P.tree]
                 + [{"source": notes[a]["id"], "target": notes[b]["id"], "kind": "consensus",
                     "weight": round(c, 2)} for (a, b), c in sorted(cons.items()) if (a, b) not in P.sim],
        "packages": packages(),
        "communities": community_labels(notes, emb, P.comms),
        "emeans_topics": ref["topics"],
        "bridges": ref["bridges"],
        "frontier": frontier(notes),
    }
    GRAPH.write_text(json.dumps(g, indent=1, ensure_ascii=False), encoding="utf-8")
    return g


# ----------------------------------------------------------------------------- retrieval

class Index(Pipeline):
    def vector(self, q: str, k: int = 8) -> list[tuple[int, float]]:
        s = self.emb.vectors @ self.emb.embed(q)
        order = np.argsort(-s)[:k]
        return [(int(i), float(s[i])) for i in order]

    def local(self, q: str, k: int = 8, seeds: int = 4, lam: float = 0.7) -> list[tuple[int, float]]:
        s = self.emb.vectors @ self.emb.embed(q)
        seed_ids = [int(i) for i in np.argsort(-s)[:seeds]]
        pool = {i: float(s[i]) for i in seed_ids}
        for i in seed_ids:  # one hop through similarity and research-tree edges
            for j, w in self.nbrs[i].items():
                score = float(s[j]) * 0.75 + float(s[i]) * min(w, 1.0) * 0.25
                pool[j] = max(pool.get(j, -1), score)
        return mmr(pool, self.emb.vectors, k, lam)

    def global_(self, q: str, k: int = 8) -> list[tuple[int, float]]:
        s = self.emb.vectors @ self.emb.embed(q)
        by_c = defaultdict(list)
        for i, c in enumerate(self.comms):
            by_c[c].append(i)
        ranked = []
        for c, members in by_c.items():
            top = sorted(members, key=lambda i: -s[i])
            rel = float(np.mean(sorted(s[members], reverse=True)[:3]))
            ranked.append((rel, top[0], c))
        ranked.sort(reverse=True)
        picks = [(i, rel) for rel, i, _ in ranked[:k]]
        if len(picks) < k:  # fill with second-best members of the top communities
            for rel, _, c in ranked:
                for i in sorted(by_c[c], key=lambda i: -s[i])[1:]:
                    if len(picks) >= k:
                        break
                    if all(i != p for p, _ in picks):
                        picks.append((i, float(s[i])))
        return picks

    def routed(self, q: str, k: int = 8, probe: int = 3) -> list[tuple[int, float]]:
        """IVF-style retrieval through e-means centroids: probe the nearest topics,
        then rank their members (the coarse-quantiser use e-means targets in Faiss)."""
        qv = self.emb.embed(q)
        s = self.emb.vectors @ qv
        C = self.ref["centroids"]
        near = np.argsort(-(C @ qv))[:probe]
        pool = {i: float(s[i]) for i, t in enumerate(self.topics) if t in set(int(x) for x in near)}
        return mmr(pool, self.emb.vectors, k, 0.8)


def mmr(pool: dict[int, float], V: np.ndarray, k: int, lam: float) -> list[tuple[int, float]]:
    chosen: list[int] = []
    cand = dict(pool)
    while cand and len(chosen) < k:
        def score(i):
            red = max((float(V[i] @ V[j]) for j in chosen), default=0.0)
            return lam * cand[i] - (1 - lam) * red
        best = max(cand, key=score)
        chosen.append(best)
        del cand[best]
    return [(i, pool[i]) for i in chosen]


# ----------------------------------------------------------------------------- reports

def frontier(notes: list[dict]) -> list[dict]:
    answered = {norm_lead(n["from_lead"]) for n in notes if n["from_lead"]}
    answered |= {norm_lead(l) for n in notes for l in n["answers"]}
    out, seen = [], set()
    for n in notes:
        for l in n["leads"]:
            key = norm_lead(l)
            if key not in answered and key not in seen:
                seen.add(key)
                out.append({"lead": l, "from": n["id"], "depth": n["depth"] + 1, "topic": n["topic"],
                            "kind": n["kind"]})
    return sorted(out, key=lambda x: (x["depth"], x["from"]))


def screen(idx: "Index", kinds: tuple[str, ...] | None, k: int = 3) -> list[dict]:
    """Decompose open leads against the graph: likely answers already in the notes.
    A score above ~0.6 is often a real answer, below ~0.4 the lead is new ground; read the
    candidate before linking it, since similar words are not the same as an answer."""
    out = []
    for lead in frontier(idx.notes):
        if kinds and lead["kind"] not in kinds:
            continue
        # Artifacts describe what we built; they don't answer research questions, so
        # only research and discovery notes count as candidate answers.
        hits = [(i, s) for i, s in idx.vector(lead["lead"], len(idx.notes))
                if idx.notes[i]["id"] != lead["from"] and idx.notes[i]["kind"] != "artifact"][:k]
        best = hits[0][1] if hits else 0.0
        out.append({**lead, "verdict": "likely covered" if best >= 0.6 else "partly" if best >= 0.4 else "new",
                    "candidates": [{"id": idx.notes[i]["id"], "title": idx.notes[i]["title"],
                                    "score": round(s, 3)} for i, s in hits]})
    return out


def check(notes: list[dict]) -> list[str]:
    ids = Counter(n["id"] for n in notes)
    by_id = {n["id"]: n for n in notes}
    problems = [f"duplicate id {i}" for i, c in ids.items() if c > 1]
    all_leads = {norm_lead(l) for n in notes for l in n["leads"]}
    for p in packages():
        for rel in p["relations"]:
            for end in ("source", "target"):
                if rel[end] not in by_id:
                    problems.append(f"{p['package']}: relation {rel['predicate']} points at missing note {rel[end]}")
        for lid, l in p["leads"].items():
            if norm_lead(f"{lid}: {l['question']}") not in all_leads:
                problems.append(f"{p['package']}: lead {lid} is on no note")
    for n in notes:
        p = n["parent"]
        if p and p not in by_id:
            problems.append(f"{n['id']}: parent {p} missing")
        if p and p in by_id and n["depth"] != by_id[p]["depth"] + 1:
            problems.append(f"{n['id']}: depth {n['depth']} but parent {p} has depth {by_id[p]['depth']}")
        if not p and n["depth"] != 0:
            problems.append(f"{n['id']}: no parent but depth {n['depth']}")
        if n["from_lead"] and norm_lead(n["from_lead"]) not in all_leads:
            problems.append(f"{n['id']}: from_lead not listed as any note's lead: {n['from_lead']}")
        if n["depth"] > 10:
            problems.append(f"{n['id']}: depth {n['depth']} exceeds 10")
        if not n["sources"]:
            problems.append(f"{n['id']}: no sources")
        if len(n["text"]) < 120:
            problems.append(f"{n['id']}: very short text")
        if n["kind"] not in KINDS:
            problems.append(f"{n['id']}: unknown kind {n['kind']}")
        if n["kind"] == "artifact":
            if not n["path"]:
                problems.append(f"{n['id']}: artifact without path")
            for p in n["path"]:
                if not (ROOT.parent / p).exists():
                    problems.append(f"{n['id']}: path {p} does not exist")
        for b in n["based_on"]:
            if b not in by_id:
                problems.append(f"{n['id']}: based_on {b} missing")
        for l in n["answers"]:
            if norm_lead(l) not in all_leads:
                problems.append(f"{n['id']}: answers a lead no note lists: {l}")
    return problems


def for_game(idx: Index, hits, game: str | None, k: int):
    """Drop notes that belong to another game's style. With no game, keep all (they are labelled)."""
    if game is None:
        return hits[:k]
    return [(i, s) for i, s in hits if idx.notes[i]["scope"] in ("", game)][:k]


def show(idx: Index, hits, full: bool) -> None:
    for i, s in hits:
        n = idx.notes[i]
        only = f"  [{n['scope']} only]" if n["scope"] else ""
        print(f"[{s:.3f}] {n['id']} | {n['title']}  (c{idx.comms[i]}, depth {n['depth']}, {n['topic']}){only}")
        if full:
            print("   " + n["text"].replace("\n", "\n   "))
            print("   sources: " + " ; ".join(n["sources"]))
        print()


def validate(idx: Index, k: int = 5) -> dict:
    """Hit rate and recall at k for each retrieval mode, plus topic coverage
    (distinct e-means topics in the results) for broad questions."""
    cases = json.loads(EVAL.read_text(encoding="utf-8"))
    base = Index(refined=False)
    modes = {"vector": idx.vector, "graph_local": idx.local,
             "emeans_routed": idx.routed, "global_communities_unrefined": base.global_,
             "global_communities": idx.global_}
    res = {"n": len(cases), "k": k}
    for name, fn in modes.items():
        hit = rec = cov = 0.0
        broad = 0
        misses = []
        for c in cases:
            exp = set(c["expect"])
            got = [idx.notes[i]["id"] for i, _ in fn(c["q"], k)]
            hit += bool(exp & set(got))
            rec += len(exp & set(got)) / len(exp)
            if c.get("broad"):
                broad += 1
                pos = {x["id"]: j for j, x in enumerate(idx.notes)}
                cov += len({idx.topics[pos[g]] for g in got})
            if not exp & set(got):
                misses.append(c["q"])
        res[name] = {"hit_rate": round(hit / len(cases), 3), "recall": round(rec / len(cases), 3),
                     "topics_covered_on_broad": round(cov / broad, 2) if broad else None,
                     "misses": misses}
    return res


def print_refine(g: dict) -> None:
    m = g["metrics"]
    print("e-means refinement")
    print(f"  topics k={len(g['emeans_topics'])}  objective {m['emeans_objective']}  "
          f"revivals {m['emeans_revivals']}  seed stability (ARI) {m['seed_stability_ari']}  "
          f"silhouette {m['silhouette']}")
    print(f"  Louvain communities {m['communities_before']} -> {m['communities_after']}  "
          f"modularity on base graph {m['modularity_before']} -> {m['modularity_after_on_same_graph']}  "
          f"agreement with e-means (ARI) {m['ari_louvain_vs_emeans_before']} -> {m['ari_louvain_vs_emeans_after']}  "
          f"consensus edges {m['consensus_edges']}")
    print("  k sweep: " + "  ".join(f"k{r['k']}:{r['stability']}/{r['silhouette']}" for r in g["k_sweep"]))
    for t in g["emeans_topics"]:
        fl = "; ".join(f"{f['kind']}" + (f" with t{f['with']}" if f["kind"] == "merge" else "")
                       + (f" into {f['halves'][0][:2]} | {f['halves'][1][:2]}" if f["kind"] == "split" else "")
                       for f in t["flags"])
        print(f"  t{t['id']:<2} {t['size']:>3} notes  cost/note {t['removal_cost_per_note']:.3f}  "
              f"axis {t['axis']:.3f}  {', '.join(t['terms'][:5])}  [{fl or 'ok'}]")
    print("  bridge notes (closest to two topics): " +
          ", ".join(f"{b['id']} (t{b['topics'][0]}/t{b['topics'][1]})" for b in g["bridges"][:12]))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    q = sub.add_parser("query")
    q.add_argument("text")
    q.add_argument("-g", "--global", dest="glob", action="store_true", help="one note per community")
    q.add_argument("-r", "--routed", action="store_true", help="route through e-means topic centroids")
    q.add_argument("-k", type=int, default=6)
    q.add_argument("--game", help="leave out notes that only apply to another game")
    q.add_argument("--full", action="store_true", help="print note text and sources")
    q.add_argument("--json", action="store_true")
    sub.add_parser("stats")
    f = sub.add_parser("frontier")
    f.add_argument("--json", action="store_true")
    sub.add_parser("check")
    sc = sub.add_parser("screen", help="match open leads against existing notes")
    sc.add_argument("--kind", action="append", choices=KINDS, help="only leads from notes of this kind")
    sc.add_argument("--json", action="store_true")
    r = sub.add_parser("refine", help="e-means topic report: merges, splits, thin topics, bridges")
    r.add_argument("--k", type=int, help="diagnose at this topic count instead of the built one")
    v = sub.add_parser("validate")
    v.add_argument("-k", type=int, default=5)
    a = ap.parse_args()

    if a.cmd == "build":
        g = build()
        print(f"{len(g['nodes'])} notes, {len(g['edges'])} edges, {len(g['communities'])} communities, "
              f"{len(g['frontier'])} open leads -> {GRAPH.relative_to(ROOT.parent)}")
    elif a.cmd == "query":
        idx = Index()
        k = a.k * 4 if a.game else a.k  # spare hits to replace the ones for other games
        hits = (idx.global_(a.text, k) if a.glob else idx.routed(a.text, k) if a.routed
                else idx.local(a.text, k))
        hits = for_game(idx, hits, a.game, a.k)
        if a.json:
            print(json.dumps([{**{k: idx.notes[i][k] for k in ("id", "title", "text", "sources", "scope")},
                               "score": round(s, 3), "community": idx.comms[i]} for i, s in hits], indent=1))
        else:
            show(idx, hits, a.full)
    elif a.cmd == "stats":
        notes = parse_corpus()
        g = json.loads(GRAPH.read_text()) if GRAPH.exists() else build()
        kinds = Counter(e["kind"] for e in g["edges"])
        print(f"notes {len(notes)}  edges {dict(kinds)}  communities {len(g['communities'])}  "
              f"open leads {len(g['frontier'])}")
        print("depths", dict(sorted(Counter(n["depth"] for n in notes).items())))
        print("topics", dict(Counter(n["topic"] for n in notes).most_common()))
        for c in g["communities"]:
            print(f"  c{c['id']} ({c['size']}): {', '.join(c['terms'][:6])}  e.g. {', '.join(c['representatives'])}")
    elif a.cmd == "frontier":
        fr = frontier(parse_corpus())
        if a.json:
            print(json.dumps(fr, indent=1))
        else:
            for x in fr:
                print(f"d{x['depth']}  {x['from']:<24} {x['lead']}")
    elif a.cmd == "refine":
        if a.k:
            P = Pipeline()
            ref = refine(P.notes, P.emb, P.sim, P.tree, force_k=a.k)
            print_refine({"metrics": ref["metrics"], "k_sweep": ref["sweep"], "emeans_topics": ref["topics"],
                          "bridges": ref["bridges"]})
        else:
            print_refine(json.loads(GRAPH.read_text()) if GRAPH.exists() else build())
    elif a.cmd == "screen":
        res = screen(Index(), tuple(a.kind) if a.kind else None)
        if a.json:
            print(json.dumps(res, indent=1))
        else:
            for r in res:
                c = r["candidates"][0] if r["candidates"] else {"id": "-", "score": 0}
                print(f"{r['verdict']:<15} d{r['depth']} {r['from']:<22} {r['lead']}\n"
                      f"{'':16}best: {c['id']} ({c['score']})")
    elif a.cmd == "check":
        probs = check(parse_corpus())
        print("\n".join(probs) if probs else "no problems")
    elif a.cmd == "validate":
        print(json.dumps(validate(Index(), a.k), indent=1))


if __name__ == "__main__":
    main()
