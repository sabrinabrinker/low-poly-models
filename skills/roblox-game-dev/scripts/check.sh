#!/usr/bin/env bash
# Static checks for a Roblox game project: format, lint, Roblox-aware strict types.
# Usage: check.sh <project folder> [source folder, default: src]
# Prints only problems and a one-line summary; exits non-zero if anything fails.
set -u
PROJ="${1:?usage: check.sh <project folder> [src folder]}"
SRC="${2:-src}"
DEFS="${LUAU_DEFS:-$HOME/.cache/luau-lsp/globalTypes.None.d.luau}"
cd "$PROJ" || exit 2
[ -d "$SRC" ] || { echo "no source folder: $PROJ/$SRC"; exit 2; }
fail=0; ran=()

if command -v stylua >/dev/null; then
  ran+=(format)
  out=$(stylua --check "$SRC" 2>&1) || { echo "== format (run: stylua $SRC)"; echo "$out" | grep -E '^Diff in' | head -20; fail=1; }
fi

if command -v selene >/dev/null; then
  ran+=(lint)
  [ -f selene.toml ] || printf 'std = "roblox"\n' > selene.toml
  out=$(selene --display-style quiet "$SRC" 2>&1) || { echo "== lint"; echo "$out" | head -40; fail=1; }
fi

if command -v luau-lsp >/dev/null; then
  if [ ! -f "$DEFS" ]; then
    echo "== types skipped: Roblox definitions missing at $DEFS (ask the user before fetching them from the luau-lsp repo)"
    fail=1
  else
    ran+=(types)
    args=(--platform roblox --definitions "@roblox=$DEFS")
    if [ -f default.project.json ] && command -v rojo >/dev/null; then
      rojo sourcemap default.project.json -o sourcemap.json >/dev/null 2>&1 && args+=(--sourcemap sourcemap.json)
    fi
    out=$(luau-lsp analyze "${args[@]}" "$SRC" 2>&1 | grep -vE '^\[(INFO|WARN)\]')
    [ -n "$out" ] && { echo "== types"; echo "$out" | sed "s|$PWD/||" | head -40; fail=1; }
  fi
fi

[ ${#ran[@]} -eq 0 ] && { echo "no checkers installed (stylua, selene, luau-lsp)"; exit 2; }
if [ $fail -eq 0 ]; then echo "check: clean (${ran[*]})"; else echo "check: problems found (${ran[*]})"; fi
exit $fail
