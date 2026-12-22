#!/bin/zsh
# Run one headless Blender at a time on this computer, whoever asks (Claude, any
# subagent, any session). Usage, from the repo root:
#   scripts/blender_queue.sh --python scripts/build_prop.py -- crate --seed 1
# Waits its turn (BLENDER_QUEUE_WAIT seconds, 540 by default; exit 3 when it gave
# up), then runs at low priority. Blender's exit code is passed on. The person's
# own open Blender window is left alone and does not count.
lock="${TMPDIR:-/tmp}/lowpoly-blender.lock"
app=/Applications/Blender.app/Contents/MacOS/Blender
limit=${BLENDER_QUEUE_WAIT:-540}; n=0
while true; do
  if mkdir "$lock" 2>/dev/null; then echo $$ > "$lock/pid"; break; fi
  owner=$(cat "$lock/pid" 2>/dev/null)
  # A holder that died leaves its lock behind: move it away in one step, so that
  # two waiting callers cannot both take it.
  if [[ -n "$owner" ]] && ! kill -0 $owner 2>/dev/null; then
    [[ "$(cat "$lock/pid" 2>/dev/null)" == "$owner" ]] && mv "$lock" "$lock.dead.$$" 2>/dev/null && rm -rf "$lock.dead.$$"
    continue
  fi
  sleep 1; n=$((n + 1))
  if (( n > limit )); then echo "Blender queue: still busy after ${limit}s, not started" >&2; exit 3; fi
done
trap '[[ "$(cat "$lock/pid" 2>/dev/null)" == "$$" ]] && rm -rf "$lock"' EXIT
trap 'kill $child 2>/dev/null; wait $child 2>/dev/null; exit 130' INT TERM
# A headless Blender started without the queue still counts.
headless() { ps -axo args= | grep -qE '^[^ ]*MacOS/Blender .*(-b|--background)( |$)'; }
while headless; do
  sleep 1; n=$((n + 1))
  if (( n > limit )); then echo "Blender queue: another headless Blender still runs, not started" >&2; exit 3; fi
done
nice -n 15 "$app" -b --factory-startup --python-exit-code 1 "$@" &
child=$!
wait $child
