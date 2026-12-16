#!/usr/bin/env bash
# hive_init.sh — scaffold a Vision Quest hive workspace in the current project.
#
# Creates .vision-quest/ with the shared blackboard + a mailbox and memory file per agent
# (from roster.json). Vision owns the blackboard; each agent writes only its own mailbox/memory.
#
# Usage:
#   hive_init.sh --goal "Build the clinic dashboard and harden it"
#   hive_init.sh --goal "..." --root .vision-quest --roster /path/to/roster.json --force
#
#   --goal    seeds the blackboard's objective (optional but recommended).
#   --root    hive directory (default: .vision-quest).
#   --roster  roster.json (default: the one shipped beside this script).
#   --force   overwrite an existing blackboard (default: keep it).
set -euo pipefail

GOAL=""; ROOT=".vision-quest"; FORCE=0
SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROSTER="$SELF_DIR/roster.json"
while [ $# -gt 0 ]; do
  case "$1" in
    --goal)   GOAL="${2:?}"; shift 2 ;;
    --root)   ROOT="${2:?}"; shift 2 ;;
    --roster) ROSTER="${2:?}"; shift 2 ;;
    --force)  FORCE=1; shift ;;
    -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
    -*) echo "Unknown option: $1" >&2; exit 2 ;;
    *)  echo "Unexpected arg: $1" >&2; exit 2 ;;
  esac
done
[ -f "$ROSTER" ] || { echo "error: roster not found: $ROSTER" >&2; exit 3; }
command -v python3 >/dev/null || { echo "error: python3 required to read the roster." >&2; exit 3; }

# slug<TAB>name  per agent, plus the orchestrator slug
mapfile -t AGENTS < <(python3 -I -c '
import json,sys
r=json.load(open(sys.argv[1]))
for a in r["agents"]:
    print(a["slug"]+"\t"+a["name"])
' "$ROSTER")
ORCH="$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1])).get("orchestrator","vision"))' "$ROSTER")"

mkdir -p "$ROOT/mailbox" "$ROOT/memory"

bb="$ROOT/blackboard.md"
if [ -f "$bb" ] && [ "$FORCE" -ne 1 ]; then
  echo "kept existing $bb (use --force to reset)"
else
  {
    echo "# Vision Quest — blackboard"
    echo
    echo "> Single-writer: only **$ORCH** edits this file. Agents read it; they write their own mailbox/memory."
    echo
    echo "## Objective"
    echo "${GOAL:-_(set the goal)_}"
    echo
    echo "## Plan (from J.A.R.V.I.S.)"
    echo "- _(pending)_"
    echo
    echo "## Decisions"
    echo "- _(none yet)_"
    echo
    echo "## Who's doing what"
    for line in "${AGENTS[@]}"; do
      nm="${line#*$'\t'}"; sl="${line%%$'\t'*}"
      echo "- **$nm** (\`$sl\`): idle"
    done
    echo
    echo "## Open threads"
    echo "- _(none)_"
    echo
    echo "## Approval gates pending"
    echo "- _(none)_"
  } > "$bb"
  echo "wrote $bb"
fi

for line in "${AGENTS[@]}"; do
  sl="${line%%$'\t'*}"; nm="${line#*$'\t'}"
  mb="$ROOT/mailbox/$sl.md"; mm="$ROOT/memory/$sl.md"
  [ -f "$mb" ] || { printf '# Inbox / outbox — %s (%s)\n\n_Assignments from Vision go here; append your reports below._\n' "$nm" "$sl" > "$mb"; }
  [ -f "$mm" ] || { printf '# Memory — %s (%s)\n\n_Durable things %s has learned on this project._\n' "$nm" "$sl" "$nm" > "$mm"; }
done

echo "hive ready at $ROOT/  (${#AGENTS[@]} agents, orchestrator: $ORCH)"
