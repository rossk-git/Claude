#!/usr/bin/env bash
# Plumbing for /env-parity:parity-check so the model only has to write the tool list.
#   data.sh pull                 # clone or update the parity-data checkout, print its path
#   data.sh finish [--no-push]   # snapshot + compare (+ commit + push), print the report
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
D="${PARITY_DATA_DIR:-$HOME/.env-parity}"
URL="${PARITY_REPO_URL:-https://github.com/rossk-git/Claude.git}"
BRANCH="${PARITY_BRANCH:-parity-data}"

case "${1:-}" in
pull)
  if [ -e "$D/.git" ]; then
    git -C "$D" pull --rebase --autostash -q origin "$BRANCH" 2>&1 | tail -3
  else
    mkdir -p "$(dirname "$D")"
    git clone -q --branch "$BRANCH" --single-branch "$URL" "$D" 2>&1 | tail -3 \
      || git clone -q --branch "$BRANCH" --single-branch "git@github.com:rossk-git/Claude.git" "$D" 2>&1 | tail -3
  fi
  [ -e "$D/.git" ] || { echo "ERROR: couldn't clone $URL ($BRANCH) into $D"; exit 1; }
  echo "DATA_DIR=$D"
  echo "TOOLS_FILE=$D/.parity-tools.txt"
  ;;
finish)
  TF="$D/.parity-tools.txt"
  ARGS=(--data "$D")
  if [ -s "$TF" ]; then ARGS+=(--tools-file "$TF"); else echo "warning: no tool list at $TF"; fi
  python3 "$HERE/snapshot.py" "${ARGS[@]}" || exit 1
  python3 "$HERE/compare.py" --data "$D"; RC=$?
  echo "compare_exit=$RC"
  if [ "${2:-}" != "--no-push" ]; then
    NAME="${PARITY_ENV_NAME:-$(python3 -c "import sys; sys.path.insert(0,'$HERE'); import snapshot; print(snapshot.default_name())")}"
    SNAP="snapshots/$NAME.json"
    KEEP="$(mktemp)"; cp "$D/$SNAP" "$KEEP"
    G() { git -C "$D" -c user.name="env-parity" -c user.email="env-parity@users.noreply.github.com" "$@"; }
    G rebase --abort >/dev/null 2>&1 || true
    OK=""
    for i in 1 2 3; do
      # start from whatever is on the remote now, put back only our own snapshot,
      # and rebuild the report from everyone's snapshots -> nothing can conflict
      G fetch -q origin "$BRANCH" && G reset -q --hard FETCH_HEAD || { echo "ERROR: fetch failed"; break; }
      mkdir -p "$D/snapshots"; cp "$KEEP" "$D/$SNAP"
      python3 "$HERE/compare.py" --data "$D" >/dev/null
      G add snapshots REPORT.md
      if G diff --cached --quiet; then echo "nothing changed, not committing"; OK=1; break; fi
      G commit -qm "parity: $NAME snapshot"
      if G push -q origin "HEAD:$BRANCH" 2>/dev/null; then echo "pushed"; OK=1; break; fi
      echo "push rejected (try $i), retrying"; sleep $((i * 3))
    done
    rm -f "$KEEP"
    [ -n "$OK" ] || { echo "ERROR: couldn't push to $BRANCH"; RC=3; }
  fi
  exit $RC
  ;;
*) echo "usage: data.sh pull | finish [--no-push]"; exit 64 ;;
esac
