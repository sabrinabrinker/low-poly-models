#!/usr/bin/env python3
"""What to know before building an asset, from the knowledge graph.

    brief.py "fruit tart" --game cozy_bakery      the brief, as text
    brief.py "walking teddy bear plush" --game cozy_bakery
    brief.py "display cabinet" --game cozy_bakery --json
    brief.py "sewing machine" --game plushie_factory     same game, by its public name
    brief.py --test                               check knowledge/eval/briefs.json

Finds the recipes, families and parts a request names, then follows typed
relations in graph.json. What the user decided, style rules, proposed starting
values, platform facts, test results and open questions are printed apart, each
with its id. A game may have several packages; they are read as one. A style is
used only for the game it belongs to. Standard library only; run kg.py build first.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
PLATFORM = ("mesh", "uv", "pbr", "import", "pivot", "variant")  # facts every Roblox prop needs
MANY = ("performance", "benchmark", "collision")               # and these when many are shown
RIGGED = ("skinning", "rig_type", "playback", "clip_editor", "clip_export", "action_range")  # and these when it moves
MOTION = {"walk", "walking", "idle", "animate", "animated", "animation", "rig", "rigged", "skeleton", "armature", "bone"}
NATURE = {"nature", "tree", "canopy", "foliage", "leaf", "bush", "shrub", "hedge", "ivy", "vine", "climber", "plant", "planting", "garden", "grass", "lawn", "meadow", "tuft", "ground",
          "dirt", "soil", "terrain", "flower", "daisy", "tulip", "pansy", "rose", "hyacinth", "lavender", "landscape", "landscaping", "hill", "horizon", "wind", "outdoor", "path", "environment", "rock", "boulder", "moss", "fern", "mushroom", "stump", "blossom", "pine", "pebble", "clover",
          "village", "cobblestone", "cobble", "flagstone", "brick", "paving", "stepping", "crate", "barrel", "wheelbarrow", "signpost", "mailbox", "bicycle", "picnic", "birdbath", "bench", "fence",
          "flowerpot", "planter", "watering"}
PLAIN = ("PlatformConcept", "PipelineConcept", "QualityConcept", "ArtConcept")  # types that don't make a question ours
COMPANIONS = ("display_shelf", "armchair", "tea_table", "basket")  # budget categories of the plush furniture
# Art direction every asset of the game gets, and what built things (not food or toys) get on top.
DIRECTION = ("plushie_factory", "acnh", "everyday_design", "detail_by_role", "object_identity")
BUILT_THINGS = ("material_grammar", "scale_anchor", "furniture_layers", "asset_gate", "furniture_brief")
VOICE = {"user_decision": "USER", "project_rule": "RULE", "source_claim": "REFERENCE SAYS", "official_fact": "ROBLOX DOCS",
         "heuristic": "UNPROVED IDEA", "diagnostic": "FAULT SEEN"}
CROWD = {"repeated", "many", "shelf", "display", "cabinet", "case", "showcase", "stock", "set"}


def stem(w: str) -> str:
    w = w.lower()
    w = w[:-1] if w.endswith("s") and not w.endswith("ss") and len(w) > 3 else w
    return w[:-2] + "y" if w.endswith("ie") and len(w) > 4 else w  # berries = berry, plushies = plushie


def words(s: str) -> list[str]:
    return [stem(w) for w in re.findall(r"[a-zA-Z0-9]+", s)]


def combine(packs: list[dict]) -> dict | None:
    """Several packages read as one. An entity a later package merged into an
    earlier package's note becomes that entity, so claims about it meet."""
    if not packs:
        return None
    out: dict = {"scope": packs[0]["scope"], "sources": {}, "entities": {}, "claims": {}, "leads": {}, "relations": []}
    key_at: dict[str, str] = {}  # note -> the one key we use for it
    for p in packs:
        for k, e in p["entities"].items():
            if not e["merged"]:
                key_at.setdefault(e["note"], k)
    for i, p in enumerate(packs):
        new = {}
        for k, e in p["entities"].items():
            at = new[k] = key_at.setdefault(e["note"], k)
            if at in out["entities"]:
                old = out["entities"][at]
                old["aliases"] = list(dict.fromkeys(old["aliases"] + e["aliases"]))
            else:
                out["entities"][at] = {**e, "package": i}
        for cid, c in p["claims"].items():
            out["claims"][cid] = {**c, "subject": new[c["subject"]], "object": new[c["object"]]}
        for lid, l in p["leads"].items():
            out["leads"][lid] = {**l, "entities": [new[x] for x in l["entities"]]}
        out["sources"].update(p["sources"])
        out["relations"] += p["relations"]
    return out


def match(package: dict, request: str) -> list[str]:
    """Entities whose name or alias appears in the request, whole words only."""
    asked, hits, ent = set(words(request)), {}, package["entities"]
    for key, e in ent.items():
        for name in [e["name"], key.replace("_", " "), *e["aliases"]]:
            w = set(words(name))
            if w and w <= asked and len(w) > len(hits.get(key, ())):
                hits[key] = w
    # "plush display shelf" is that shelf, not also a display cabinet
    exact = [k for k in hits if ent[k]["type"] == "Recipe"]
    for k in [k for k in hits if ent[k]["type"] == "AssetFamily"]:
        if any(hits[k] < hits[r] and ent[k]["package"] != ent[r]["package"] for r in exact):
            del hits[k]
    return sorted(hits, key=lambda k: (ent[k]["type"] not in ("Recipe", "AssetFamily"), -len(hits[k]), k))


def families_of(category: str | None) -> set[str]:
    """The families a built prop belongs to, from its budget category."""
    if category in ("plush_walk", "plush_decor"):
        return {"plush", category}
    if category in COMPANIONS:
        return {"furniture", "plush_set"}
    return {"furniture"} if category in ("chair", "table", "bench") or (category or "").startswith("furn_") else {"food"}


def game_id(name: str | None) -> str | None:
    """A game's folder name, also from its public name or an alias in its game.json."""
    plain = re.sub(r"[^a-z0-9]+", " ", (name or "").lower()).strip()
    for f in sorted((REPO / "games").glob("*/game.json")):
        cfg = json.loads(f.read_text(encoding="utf-8"))
        if plain and plain in {re.sub(r"[^a-z0-9]+", " ", x.lower()).strip() for x in (f.parent.name, cfg.get("name", ""), *cfg.get("aliases", []))}:
            return f.parent.name
    return name


def brief(graph: dict, request: str, game: str | None) -> dict:
    game = game_id(game)
    nodes = {n["id"]: n for n in graph["nodes"]}
    out: dict = {"request": request, "game": game}
    package = combine([p for p in graph["packages"] if p["scope"] == game])
    asked = set(words(request)) | set(re.findall(r"[a-z]+", request.lower()))
    if package is None:
        scopes = ", ".join(sorted({p["scope"] for p in graph["packages"]}))
        out["style"] = f"No style package belongs to game {game!r} (packages exist for: {scopes}). Platform facts only; ask or read that game's own style."
        package = combine(graph["packages"])
        found: list[str] = []
    else:
        found = match(package, request)
    if package is None:
        return out
    ent, claims = package["entities"], package["claims"]
    key_of = {e["note"]: k for k, e in ent.items() if not e["merged"]}
    styled = package["scope"] == game

    chain: list[str] = []  # the named things and everything they belong to
    for k in found:
        while k and k not in chain:
            chain.append(k)
            k = key_of.get(nodes[ent[k]["note"]]["parent"]) if not ent[k]["merged"] else None
    if styled and "style" not in chain:
        chain.append("style")
    recipes = [k for k in chain if ent[k]["type"] == "Recipe"]
    near = list(chain)  # one step out, but not into sibling recipes or families the request did not name
    for k in chain:
        for c in claims.values():
            if c["subject"] == k and c["object"] not in near and c["predicate"] != "EXCLUDES" \
                    and ent[c["object"]]["type"] not in ("Recipe", "AssetFamily", "SpeciesRoster"):
                near.append(c["object"])
    many, moves = bool(CROWD & asked), bool(MOTION & asked)
    tech = PLATFORM + (MANY if many else ()) + (RIGGED if moves else ())

    def cite(cid):
        c = claims[cid]
        extra = {k: c[k] for k in ("status", "note", "by", "checked_on") if c.get(k) and c[k] != "current"}
        where = [package["sources"][s]["where"] for s in c["sources"]] if c["kind"] == "official_fact" else c["sources"]
        return {"id": cid, "kind": c["kind"], "text": c["statement"], "sources": where, **extra}

    def pick(kinds, keys, ends=("subject",)):
        rank = {k: i for i, k in enumerate(keys)}
        hit = [(min(rank[c[e]] for e in ends if c[e] in rank), cid) for cid, c in claims.items()
               if c["kind"] in kinds and c["predicate"] != "HAS_RECIPE" and any(c[e] in rank for e in ends)
               # a fact a later package filed under its own topic, met only through a shared one
               and (c["subject"] in near or not ent[c["subject"]]["package"] or c["object"] in tech[len(PLATFORM):] and moves)]
        return [cite(cid) for _, cid in sorted(hit)]

    direction: list[str] = []
    if styled:
        built = {"furniture", "appliance", "machinery", "environment", "plush_set"} & set(chain) or not {"food", "plush"} & set(chain)
        direction = [k for k in DIRECTION + (BUILT_THINGS if built else ()) if k in ent]
        # what the direction says about the thing itself (furniture, a shelf toy) belongs here too
        about = [k for k in chain if k not in direction and k != "style"]
        rows = [cid for k in direction for cid, c in claims.items() if c["subject"] == k]
        rows += [cid for k in about for cid, c in claims.items() if c["subject"] == k and cid.startswith("AD")]
        out["direction"] = [{**cite(cid), "about": ent[claims[cid]["subject"]]["name"]} for cid in rows]
        out["direction_notes"] = [{"note": ent[k]["note"], "text": nodes[ent[k]["note"]]["text"].split("\n")[0]}
                                  for k in direction if not ent[k]["merged"]]
        if "plushie_factory" in direction and "bakery.asset_quality" in nodes:  # the user's standards for every asset
            out["direction_notes"].insert(0, {"note": "bakery.asset_quality", "text": " ".join(nodes["bakery.asset_quality"]["text"].split("\n"))})
        allowed = [k for k in near if k not in ("llm", "qc", *direction)]
        rules = [c for c in pick({"user_decision", "project_rule", "project_evidence", "heuristic"}, allowed)
                 if ent[claims[c["id"]]["object"]]["type"] not in ("Recipe",)]
        # a family rule about another family only matters if that family was asked for
        told = {c["id"] for c in out["direction"]}
        rules = [c for c in rules if c["id"] not in told and claims[c["id"]]["predicate"] not in ("HAS_FAMILY", "INCLUDES") or claims[c["id"]]["object"] in chain]
        out["matched"] = [{"id": k, "name": ent[k]["name"], "note": ent[k]["note"]} for k in chain]
        out["user_decisions"] = [c for c in rules if c["kind"] == "user_decision"]
        out["style_rules"] = [c for c in rules if c["kind"] in ("project_rule", "project_evidence")]
        out["starting_values"] = [c for c in rules if c["kind"] == "heuristic"]
        out["build_numbers"] = [{"note": ent[k]["note"], "text": nodes[ent[k]["note"]]["text"].split("\n")[0]}
                                for k in near if k not in direction and not ent[k]["merged"] and not nodes[ent[k]["note"]]["text"].startswith("[")]
        # the user's own later brief for the furniture library outranks the package's starting values
        if "furniture" in chain and "bakery.furniture_brief" in nodes:
            out["later_briefs"] = [{"note": "bakery.furniture_brief", "text": nodes["bakery.furniture_brief"]["text"]}]
        # the interface direction (2026-12-22) outranks the plan's few lines about screens
        if any(ent[k]["note"] == "bakery.factory_interface" for k in found):
            out.setdefault("later_briefs", []).extend(
                {"note": i, "text": nodes[i]["text"]} for i in ("bakery.ui_standards", "bakery.ui_typography") if i in nodes)
        # the environment direction (2026-12-23) goes to everybody who makes a plant, ground or landscape
        if NATURE & {stem(w) for w in asked} | NATURE & asked:
            out["later_briefs"] = [{"note": i, "text": nodes[i]["text"]} for i in ("bakery.nature", "bakery.nature_depth", "bakery.village_life", "bakery.village_paths", "bakery.nature_landscape", "bakery.nature_performance") if i in nodes] + out.get("later_briefs", [])
        out["rejected_looks"] = [cite(cid) for cid, c in claims.items() if c["kind"] == "diagnostic" and cid not in told]
        logs = ["disc.plush-decisions"] if {"plush", "plush_set"} & set(chain) else []
        logs += ["bakery.decisions"] if not logs or "furniture" in chain else []
        out["decision_logs"] = [{"note": i, "rejected": [x for x in nodes[i]["text"].split("\n") if x.startswith("Rejected")]} for i in logs if i in nodes]
        cfg = json.loads((REPO / "games" / game / "game.json").read_text(encoding="utf-8")) if (REPO / "games" / game / "game.json").exists() else {}
        out["recipes"] = []
        wanted = {ent[k].get("recipe") for k in recipes if ent[k].get("recipe")}
        families = {k for k in found if ent[k]["type"] == "AssetFamily"}
        if wanted and any(ent[k]["package"] for k in recipes):
            families = set()  # one named toy or shelf, not its whole collection
        for f in sorted((REPO / "exports" / "glb" / game).glob("*.json")):
            car = json.loads(f.read_text(encoding="utf-8"))
            if "recipe" not in car:
                continue  # a building, not a recipe
            if car.get("recipe") in wanted or families & families_of(car.get("category")):
                out["recipes"].append({"recipe": car["recipe"], "seed": car.get("seed"), "triangles": car["tris"],
                                       "ceiling": cfg.get("category_budgets", {}).get(car.get("category")),
                                       "size_studs": car["expected_size_studs"],
                                       "roblox_asset": cfg.get("roblox", {}).get("props", {}).get(car["name"], "not uploaded")})
        if "plush_roster" in found:
            out["recipes_note"] = "This animal has no recipe yet. Anything listed is its built relatives."
        elif "appliance" in found and not out["recipes"]:
            out["recipes_note"] = "No recipe exists for this yet; it would be new work."
    out["platform_facts"] = pick({"official_fact"}, [k for k in (*tech, *(near if styled else ())) if k in ent], ("subject", "object"))

    # built by, tested by, constrained by: follow typed relations to notes outside the package
    reach = {ent[k]["note"] for k in near} | {ent[k]["note"] for k in tech} | {ent[k]["note"] for k in direction[len(DIRECTION):]}
    linked: dict[str, str] = {}
    for r in package["relations"]:
        if r["source"] in reach and r["target"] in nodes and r["target"] not in key_of:
            linked.setdefault(r["target"], r["predicate"])
    if styled:
        based = {n["id"] for n in nodes.values() if n["kind"] == "discovery" and set(n["based_on"]) & (reach | set(linked))}
        # the recipe files that make what was asked for, and the tools those are built on
        files = {f"recipes/{r}.py" for r in wanted | {x["recipe"] for x in out["recipes"]}}
        makers = {n["id"] for n in nodes.values() if n["kind"] == "artifact" and files & set(n["path"])}
        based |= makers | {i for m in makers for i in nodes[m]["based_on"] if i in nodes and nodes[i]["kind"] == "artifact"}
        for i in sorted(based):
            linked.setdefault(i, "BUILDS_ON")
        # leave out tests about other recipes
        names = {k: {n.lower() for n in [e["name"], *e["aliases"]]} for k, e in ent.items() if e["type"] == "Recipe"}
        for i in list(linked):
            about = {k for k, ns in names.items() if ns & set(nodes[i]["tags"])}
            if recipes and (nodes[i]["kind"] == "discovery" or i in based) and about and not about & set(recipes):
                del linked[i]
    ok = {i: p for i, p in linked.items() if nodes[i]["scope"] in ("", game)}
    out["test_results"] = [{"note": i, "title": nodes[i]["title"], "relation": p} for i, p in ok.items() if nodes[i]["kind"] == "discovery"]
    out["tools"] = [{"note": i, "title": nodes[i]["title"], "paths": nodes[i]["path"][:3]} for i in ok if nodes[i]["kind"] == "artifact"]
    out["background"] = [{"note": i, "title": nodes[i]["title"]} for i in ok if nodes[i]["kind"] not in ("discovery", "artifact")]
    still = {f["lead"].split(":")[0] for f in graph["frontier"]}
    topics = {k for k in near if ent[k]["type"] not in PLAIN}
    topics |= set(MANY) if many else set()
    if styled:
        out["open_questions"] = [{"id": i, "question": l["question"], "needs": l.get("needs", l["done_when"])}
                                 for i, l in package["leads"].items() if i in still and set(l["entities"][:2]) & (topics - {"style"})]
        out["quality_gate"] = {"note": "bakery.qc", "text": nodes["bakery.qc"]["text"].split("\n")[0],
                               "run": f"lowpoly checks (p.finish) and: blender -b --python scripts/style_check.py -- --game {game}"}
    return out


def text(b: dict) -> str:
    L = [f"BRIEF: {b['request']}  (game: {b['game']})"]
    if b.get("style"):
        L.append(b["style"])
    if b.get("matched"):
        L.append("Matched: " + ", ".join(f"{m['name']} [{m['note']}]" for m in b["matched"]))

    def claims(title, items):
        if items:
            L.append(f"\n{title}")
        for c in items:
            tail = f"\n    {c.get('status', 'note').upper()}: {c['note']}" if c.get("note") else ""
            seen = f", checked {c['checked_on']}" if c.get("checked_on") else ""
            L.append(f"  - {c['text']} [{c['id']} {c['kind']}; {', '.join(c['sources'])}{seen}]{tail}")

    if b.get("recipes") or b.get("recipes_note"):
        L.append("\nWHAT EXISTS")
        L += [f"  - {r['recipe']} seed {r['seed']}: {r['triangles']} triangles (ceiling {r['ceiling']}), "
              f"{r['size_studs']['x']} x {r['size_studs']['y']} x {r['size_studs']['z']} studs, Roblox asset: {r['roblox_asset']}" for r in b.get("recipes", [])]
        if b.get("recipes_note"):
            L.append("  - " + b["recipes_note"])
    if b.get("direction"):
        L.append("\nART DIRECTION: BUILD A PLUSHIE FACTORY (goes before every older rule below)")
        L += [f"  {x['text']} [{x['note']}]" for x in b["direction_notes"]]
        about = None
        for c in b["direction"]:
            if c["about"] != about:
                about = c["about"]
                L.append(f"  {about}")
            L.append(f"  - {VOICE[c['kind']]}: {c['text']} [{c['id']}; {', '.join(c['sources'])}]" + (f"\n    {c['status'].upper()}: {c['note']}" if c.get("note") else ""))
    claims("THE USER DECIDED (do not change without asking)", b.get("user_decisions", []))
    if b.get("later_briefs"):
        L.append("\nTHE USER'S LATER BRIEF (goes before the rules below)")
        L += [f"  {x['text']} [{x['note']}]" for x in b["later_briefs"]]
    claims("STYLE RULES (this project's art direction)", b.get("style_rules", []))
    claims("STARTING VALUES (proposed; change them when a test says so)", b.get("starting_values", []))
    if b.get("build_numbers"):
        L.append("\nBUILD NOTES (starting values, not limits)")
        L += [f"  - {x['text']} [{x['note']}]" for x in b["build_numbers"]]
    claims("PLATFORM FACTS (official docs)", b.get("platform_facts", []))
    claims("REJECTED LOOKS AND FIXES", b.get("rejected_looks", []))
    for log in b.get("decision_logs", []):
        L += [f"  - {x} [{log['note']}]" for x in log["rejected"]] + [f"  Full history: [{log['note']}]"]
    for title, key in (("TEST RESULTS", "test_results"), ("TOOLS", "tools"), ("BACKGROUND", "background")):
        if b.get(key):
            L.append(f"\n{title}")
            L += [f"  - {x['title']} [{x['note']}]" for x in b[key]]
    if b.get("open_questions"):
        L.append("\nSTILL OPEN (do not state as fact)")
        L += [f"  - {q['question']} Needs {q['needs']}. [{q['id']}]" for q in b["open_questions"]]
    if b.get("quality_gate"):
        L.append(f"\nQUALITY GATE [{b['quality_gate']['note']}]\n  {b['quality_gate']['text']}\n  Run: {b['quality_gate']['run']}")
    return "\n".join(L)


def test(graph: dict) -> int:
    bad = 0
    for case in json.loads((ROOT / "eval" / "briefs.json").read_text(encoding="utf-8")):
        out = json.dumps(brief(graph, case["q"], case.get("game")))
        ids = set(re.findall(r'"(?:id|note)": "([\w.\-]+)"', out))
        missing, extra = [i for i in case["expect"] if i not in ids], [i for i in case.get("never", []) if i in ids]
        bad += bool(missing or extra)
        print(("ok   " if not (missing or extra) else "FAIL ") + f"{case['q']} ({case.get('game')}): {len(case['expect'])} expected ids"
              + (f", missing {missing}" if missing else "") + (f", should not appear {extra}" if extra else ""))
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("request", nargs="?")
    ap.add_argument("--game")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    graph = json.loads((ROOT / "graph.json").read_text(encoding="utf-8"))
    if a.test:
        return test(graph)
    if not a.request:
        ap.error("say what asset you want to build")
    b = brief(graph, a.request, a.game)
    print(json.dumps(b, indent=1, ensure_ascii=False) if a.json else text(b))
    return 0


if __name__ == "__main__":
    sys.exit(main())
