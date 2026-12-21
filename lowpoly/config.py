"""Per-game configuration: palette file, triangle budgets, Roblox asset IDs.

Each game lives in games/<game>/game.json. Missing games fall back to
games/default/.
"""

import json
import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAMES_DIR = os.path.join(REPO_ROOT, "games")
EXPORTS_DIR = os.path.join(REPO_ROOT, "exports", "glb")
RECIPES_DIR = os.path.join(REPO_ROOT, "recipes")

DEFAULT_BUDGETS = {
    "small": {"max_size": 4, "tris": 200},
    "medium": {"max_size": 16, "tris": 800},
    "large": {"tris": 2500},
}


def game_dir(game):
    path = os.path.join(GAMES_DIR, game)
    if not os.path.isdir(path):
        raise FileNotFoundError(f"No game '{game}'. Create it with lowpoly.new_game('{game}').")
    return path


def load_game(game="default"):
    path = os.path.join(game_dir(game), "game.json")
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    cfg.setdefault("budgets", DEFAULT_BUDGETS)
    cfg.setdefault("palette", "palette.json")
    cfg.setdefault("roblox", {})
    cfg["_dir"] = os.path.dirname(path)
    cfg["_name"] = game
    return cfg


def save_game(cfg):
    data = {k: v for k, v in cfg.items() if not k.startswith("_")}
    with open(os.path.join(cfg["_dir"], "game.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def new_game(game, copy_palette_from="default"):
    """Create games/<game>/ with a copy of another game's palette and default budgets."""
    import shutil

    path = os.path.join(GAMES_DIR, game)
    if os.path.exists(path):
        raise FileExistsError(f"Game '{game}' already exists.")
    os.makedirs(path)
    src = load_game(copy_palette_from)
    shutil.copy(os.path.join(src["_dir"], src["palette"]), os.path.join(path, "palette.json"))
    cfg = {"palette": "palette.json", "budgets": DEFAULT_BUDGETS, "roblox": {}, "_dir": path, "_name": game}
    save_game(cfg)
    return path


def size_class(cfg, max_dim):
    """Return (class name, triangle budget) for a prop's largest dimension in studs."""
    budgets = cfg["budgets"]
    for name in ("small", "medium"):
        if max_dim < budgets[name]["max_size"]:
            return name, budgets[name]["tris"]
    return "large", budgets["large"]["tris"]
