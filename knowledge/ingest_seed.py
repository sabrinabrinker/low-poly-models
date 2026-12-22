#!/usr/bin/env python3
"""Import an outside knowledge package into the graph, safely and repeatably.

A package is a folder knowledge/sources/<name>/ with
  seed.jsonl       the package's records: sources, entities, claims, research leads. If the
                   package came as prose only, we write them, and each claim and lead has a
                   "quote" that must be found word for word in the narrative
  supplement.md    its narrative, unchanged
  research.md      optional, ours: what the pages it cites really say, sentence by sentence
  crosswalk.json   ours: which entity becomes a new note, which merges into an
                   existing one, extra links, and what later work did to a claim

Commands
  ingest_seed.py <name>           validate, then write corpus/<NN>-<name>.md and relations.json
  ingest_seed.py <name> --check   validate and report only; exit 1 on errors or stale output

The same inputs always give the same files, so running it twice changes
nothing. Nothing is written if a record is malformed or a reference dangles.
Original ids stay on every claim, source and lead; notes cite them in square
brackets. A second package may extend the first: an entity that already has a
note is merged into it, never written twice. Then run kg.py check, build and validate. Standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CORPUS = ROOT / "corpus"
OUT = {"cozy-bakery": "25-bakery-style.md", "plush-brief": "27-plush-brief.md",
       "plushie-factory": "32-plushie-factory.md", "factory-plan": "34-factory-plan.md"}
NEED = {
    "source": ("id", "title", "source_type", "note"),
    "entity": ("id", "entity_type", "name", "aliases", "namespace"),
    "claim": ("id", "subject", "predicate", "object", "kind", "statement", "sources", "scope", "confidence", "namespace", "recorded_on"),
    "research_lead": ("id", "question", "decompose_into", "completion_artifact", "priority", "related_entities", "seed_sources", "status", "namespace"),
}
# user_decision: the user said it. project_rule: art direction. heuristic: a proposed starting value.
# deferred: do not build yet. removed: an older idea that a newer plan drops; worded as a prohibition.
# source_claim: what a cited page about somebody else's work says; never a fact about our own platform.
CLAIM_KINDS = {"official_fact", "source_claim", "user_decision", "project_rule", "project_evidence", "heuristic", "diagnostic",
               "deferred", "removed"}
UNLISTED = {"package_document", "session_request"}  # sources a narrative can't list in its own register
STATUSES = {"current", "confirmed", "refined", "implemented", "superseded", "contradicted"}
HEADER = re.compile(r"^## ([\w.\-]+) \| ")


def words(s: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]{3,}", s.lower()))


def load(folder: Path) -> tuple[dict[str, dict[str, dict]], list[str]]:
    recs: dict[str, dict[str, dict]] = {k: {} for k in NEED}
    errors = []
    for i, line in enumerate((folder / "seed.jsonl").read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except ValueError as e:
            errors.append(f"line {i}: not JSON ({e})")
            continue
        t = r.get("record_type")
        if t not in NEED:
            errors.append(f"line {i}: unknown record type {t}")
            continue
        missing = [f for f in NEED[t] if f not in r]
        if missing:
            errors.append(f"line {i}: {r.get('id')} lacks {', '.join(missing)}")
            continue
        if any(r["id"] in group for group in recs.values()):
            errors.append(f"line {i}: duplicate id {r['id']}")
        recs[t][r["id"]] = r
    return recs, errors


def validate(recs, cross, folder: Path, own_ids: set[str]) -> tuple[list[str], dict]:
    src, ent, cla, led = (recs[k] for k in NEED)
    errors, notes = [], {}
    for c in cla.values():
        errors += [f"{c['id']}: unknown source {s}" for s in c["sources"] if s not in src]
        errors += [f"{c['id']}: unknown entity {c[k]}" for k in ("subject", "object") if c[k] not in ent]
        if c["kind"] not in CLAIM_KINDS:
            errors.append(f"{c['id']}: unknown claim kind {c['kind']}")
        if c["kind"] in ("official_fact", "source_claim") and not any(src[s].get("url") for s in c["sources"] if s in src):
            errors.append(f"{c['id']}: {c['kind']} with no web source")
    for l in led.values():
        errors += [f"{l['id']}: unknown source {s}" for s in l["seed_sources"] if s not in src]
        errors += [f"{l['id']}: unknown entity {e}" for e in l["related_entities"] if e not in ent]
    errors += [f"{s['id']}: official source without a URL or retrieval date" for s in src.values()
               if s["source_type"] == "official_docs" and not (s.get("url") and s.get("retrieved_on"))]
    # our crosswalk must cover every entity and point only at things that exist
    short = {e.split(":")[1]: e for e in ent}
    errors += [f"crosswalk: no entry for entity {k}" for k in short if k not in cross["entities"]]
    errors += [f"crosswalk: unknown entity {k}" for k in cross["entities"] if k not in short]
    errors += [f"crosswalk: unknown claim {k}" for k in cross["claims"] if k not in cla]
    errors += [f"crosswalk: unknown lead {k}" for k in cross["leads"] if k not in led]
    errors += [f"crosswalk: {k} has unknown status {v['status']}" for k, v in cross["claims"].items() if v["status"] not in STATUSES]
    existing = {m[1] for f in CORPUS.glob("*.md") if f.name != OUT[folder.name]
                for m in map(HEADER.match, f.read_text(encoding="utf-8").splitlines()) if m}
    known = existing | own_ids
    targets = [(k, t) for k, v in cross["entities"].items() for t in
               [v.get("merge"), v.get("parent"), *(x[1] for x in v.get("links", []))] if t]
    targets += [(k, v["by"]) for k, v in cross["claims"].items() if v.get("by")]
    errors += [f"crosswalk: {k} points at missing note {t}" for k, t in targets if t not in known]
    errors += [f"note id {i} already exists in another corpus file" for i in own_ids & existing]
    for other in sorted((ROOT / "sources").glob("*/relations.json")):
        if other.parent != folder:
            o = json.loads(other.read_text(encoding="utf-8"))
            for group, ids in (("claims", cla), ("leads", led), ("sources", src)):
                errors += [f"{group[:-1]} id {i} is already used by {o['package']}" for i in ids if i in o[group]]
    # reconcile the narrative with the records
    text = "\n".join(p.read_text(encoding="utf-8") for p in (folder / "supplement.md", folder / "research.md") if p.exists())
    flat = re.sub(r"\s+", " ", text)
    errors += [f"{c['id']}: statement missing from supplement.md" for c in cla.values() if c.get("quote", c["statement"]) not in flat]
    errors += [f"{l['id']}: question missing from supplement.md" for l in led.values() if l.get("quote", l["question"]) not in flat]
    errors += [f"{s['id']}: not in supplement.md's source register" for s in src.values()
               if s["source_type"] not in UNLISTED and s["id"] not in text]
    triples = Counter((c["subject"], c["predicate"], c["object"]) for c in cla.values())
    notes["duplicate_triples"] = [" ".join(t) for t, n in triples.items() if n > 1]
    notes["near_duplicate_statements"] = [
        [a["id"], b["id"]] for a, b in combinations(cla.values(), 2)
        if len(words(a["statement"]) & words(b["statement"])) / len(words(a["statement"]) | words(b["statement"])) > 0.75]
    notes["contradictions"] = {k: v["note"] for k, v in cross["claims"].items() if v["status"] == "contradicted"}
    notes["superseded"] = {k: v["note"] for k, v in cross["claims"].items() if v["status"] == "superseded"}
    return errors, notes


def note_ids(cross) -> dict[str, str]:
    """Entity short name -> the note that holds it."""
    return {k: v.get("merge") or f"bakery.{k}" for k, v in cross["entities"].items()}


def depth_of(name: str, cross, base: dict[str, int]) -> int:
    parent = cross["entities"][name]["parent"]
    if parent.startswith("bakery.") and "parent" in cross["entities"].get(parent.split(".", 1)[1], {}):
        return depth_of(parent.split(".", 1)[1], cross, base) + 1
    return base[parent] + 1  # a note in another corpus file


def base_depths() -> dict[str, int]:
    out, cur = {}, None
    for f in CORPUS.glob("*.md"):
        for line in f.read_text(encoding="utf-8").splitlines():
            m = HEADER.match(line)
            if m:
                cur = m[1]
            elif cur and line.startswith("depth:"):
                out[cur] = int(line.split(":")[1])
    return out


def claim_line(c, cross) -> str:
    o = cross["claims"].get(c["id"], {})
    status = o.get("status", "current")
    tail = "" if status in ("current", "implemented") and not o.get("note") else f" ({status.upper()}: {o['note']})" if o.get("note") else f" ({status})"
    return f"[{c['id']} {c['kind']}; {', '.join(c['sources'])}] {c['statement']}{tail}"


def render(name: str, recs, cross) -> tuple[str, dict]:
    src, ent, cla, led = (recs[k] for k in NEED)
    holder = note_ids(cross)
    short = lambda e: e.split(":")[1]  # noqa: E731
    out_of, into = defaultdict(list), defaultdict(list)
    for c in cla.values():
        out_of[short(c["subject"])].append(c)
        into[short(c["object"])].append(c)
    lead_home = defaultdict(list)
    for l in led.values():
        home = next((short(e) for e in l["related_entities"] if "merge" not in cross["entities"][short(e)]), cross.get("lead_home", "qc"))
        lead_home[home].append(l)
    base = base_depths()

    def where(sid):
        s = src[sid]
        return s.get("url") or cross["sources"].get(sid, f"package:{sid}")

    parts = [f"# {cross.get('heading', 'Cozy bakery style package')} (generated by knowledge/ingest_seed.py {name}; edit crosswalk.json, not this file)\n"
             f"\nImported {cross['ingested_on']}. Square brackets give the package's claim id, its kind and its source ids.\n"]
    for k in sorted((k for k, v in cross["entities"].items() if "merge" not in v), key=lambda k: (depth_of(k, cross, base), k)):
        v, e = cross["entities"][k], ent[f"bakery_style:{k}"]
        claims = out_of[k] or into[k]
        ids = list(dict.fromkeys(s for c in claims for s in c["sources"])) or [cross.get("default_source", "P-GUIDE")]
        sources = list(dict.fromkeys([where(s) for s in ids] + [f"repo:knowledge/sources/{name}/supplement.md"]))
        tags = list(dict.fromkeys([x.replace(",", "") for x in e["aliases"] + v.get("aliases", [])] + [k, "bakery"]))
        lines = [f"## bakery.{k} | {e['name']}", f"topic: {cross.get('topic') or ('Bakery recipes' if e['entity_type'] == 'Recipe' else 'Bakery style')}",
                 f"depth: {depth_of(k, cross, base)}", f"parent: {v['parent']}", f"scope: {cross['scope']}",
                 "sources: " + " ; ".join(sources), "tags: " + ", ".join(tags)]
        if lead_home[k]:
            lines.append("leads: " + " ;; ".join(f"{l['id']}: {l['question']}" for l in lead_home[k]))
        body = [v["detail"]] if v.get("detail") else []
        body += [claim_line(c, cross) for c in claims if c["predicate"] != "HAS_RECIPE"]
        parts.append("\n".join(lines) + "\n\n" + "\n".join(body) + "\n")
    relations = []
    for c in cla.values():
        o = cross["claims"].get(c["id"], {})
        relations.append({"source": holder[short(c["subject"])], "predicate": c["predicate"], "target": holder[short(c["object"])],
                          "claim": c["id"]})
    for k, v in cross["entities"].items():
        relations += [{"source": holder[k], "predicate": p, "target": t} for p, t in v.get("links", [])]
    relations += [{"source": holder[short(cla[k]["subject"])], "predicate": o["status"].upper() + "_BY", "target": o["by"], "claim": k}
                  for k, o in cross["claims"].items() if o.get("by")]
    checked = set(cross["official_checked"]["claims"])
    data = {
        "package": name, "scope": cross["scope"], "ingested_on": cross["ingested_on"],
        "sources": {s["id"]: {"title": s["title"], "type": s["source_type"], "where": where(s["id"]),
                              "retrieved_on": s.get("retrieved_on")} for s in src.values()},
        "entities": {k: {"note": holder[k], "merged": "merge" in v, "name": ent[f"bakery_style:{k}"]["name"],
                         "type": ent[f"bakery_style:{k}"]["entity_type"], "recipe": v.get("recipe"),
                         "aliases": ent[f"bakery_style:{k}"]["aliases"] + v.get("aliases", [])} for k, v in cross["entities"].items()},
        "claims": {c["id"]: {"subject": short(c["subject"]), "predicate": c["predicate"], "object": short(c["object"]), "kind": c["kind"],
                             "statement": c["statement"], "sources": c["sources"], "scope": c["scope"], "confidence": c["confidence"],
                             "recorded_on": c["recorded_on"], **{"status": "current", **cross["claims"].get(c["id"], {})},
                             **({"checked_on": cross["official_checked"]["on"]} if c["id"] in checked else {})} for c in cla.values()},
        "leads": {l["id"]: {"question": l["question"], "steps": l["decompose_into"], "done_when": l["completion_artifact"],
                            "priority": l["priority"], "entities": [short(e) for e in l["related_entities"]],
                            "sources": l["seed_sources"], **cross["leads"].get(l["id"], {})} for l in led.values()},
        "relations": relations,
    }
    return "\n".join(parts), data


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name", choices=sorted(OUT))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    folder = ROOT / "sources" / a.name
    recs, errors = load(folder)
    cross = json.loads((folder / "crosswalk.json").read_text(encoding="utf-8"))
    own = {f"bakery.{k}" for k, v in cross["entities"].items() if "merge" not in v}
    more, notes = ([], {}) if errors else validate(recs, cross, folder, own)
    errors += more
    if errors:
        print("\n".join(errors))
        return 1
    text, data = render(a.name, recs, cross)
    files = {CORPUS / OUT[a.name]: text, folder / "relations.json": json.dumps(data, indent=1, ensure_ascii=False) + "\n"}
    changed = [p.name for p, t in files.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
    if not a.check:
        for p, t in files.items():
            if p.name in changed:
                p.write_text(t, encoding="utf-8")
    print(json.dumps({
        "records": {k: len(v) for k, v in recs.items()}, "new_notes": len(own),
        "entities_merged_into_existing_notes": {k: v["merge"] for k, v in cross["entities"].items() if "merge" in v},
        "relations": len(data["relations"]), "claim_status": Counter(c["status"] for c in data["claims"].values()),
        **notes, "changed_files": changed, "seed_sha256": hashlib.sha256((folder / "seed.jsonl").read_bytes()).hexdigest()[:12]}, indent=1))
    return 1 if a.check and changed else 0


if __name__ == "__main__":
    sys.exit(main())
