#!/usr/bin/env bash
# Run /env-parity:parity-check daily on this (non-cloud) machine.
#   schedule-local.sh            # install, daily at 09:17 (PARITY_HOUR / PARITY_MIN to change)
#   schedule-local.sh --remove   # uninstall
# macOS → launchd, Linux → crontab. Runs a real headless claude session so the
# model's live tool list (incl. claude.ai connectors) gets captured too.
set -euo pipefail
CLAUDE="$(command -v claude || true)"
DATA="${PARITY_DATA_DIR:-$HOME/.claude/parity-data}"
LABEL="com.env-parity.check"
LOG="$HOME/.claude/parity-check.log"
HOUR="${PARITY_HOUR:-9}"; MIN="${PARITY_MIN:-17}"

[ -n "$CLAUDE" ] || { echo "claude not on PATH"; exit 1; }
mkdir -p "$DATA"

ALLOWED='Bash(python3:*) Bash(git:*) Write(.parity-tools.txt)'
RUN="cd '$DATA' && PATH='$PATH' '$CLAUDE' -p '/env-parity:parity-check' --allowedTools '$ALLOWED' >> '$LOG' 2>&1"

if [[ "$(uname)" == "Darwin" ]]; then
  PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
  if [[ "${1:-}" == "--remove" ]]; then
    launchctl unload "$PLIST" 2>/dev/null || true; rm -f "$PLIST"; echo "removed"; exit 0
  fi
  mkdir -p "$(dirname "$PLIST")"
  RUN_XML="${RUN//&/&amp;}"
  cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>/bin/bash</string><string>-lc</string><string>$RUN_XML</string></array>
  <key>StartCalendarInterval</key><dict><key>Hour</key><integer>$HOUR</integer><key>Minute</key><integer>$MIN</integer></dict>
  <key>RunAtLoad</key><false/>
</dict></plist>
EOF
  launchctl unload "$PLIST" 2>/dev/null || true
  launchctl load "$PLIST"
  echo "scheduled daily at $HOUR:$(printf %02d "$MIN") via launchd ($PLIST). log: $LOG"
else
  TAG="# env-parity-check"
  if [[ "${1:-}" == "--remove" ]]; then
    { crontab -l 2>/dev/null | grep -v "$TAG" || true; } | crontab -; echo "removed"; exit 0
  fi
  ( crontab -l 2>/dev/null | grep -v "$TAG" || true; echo "$MIN $HOUR * * * /bin/bash -lc \"$RUN\" $TAG" ) | crontab -
  echo "scheduled daily at $HOUR:$(printf %02d "$MIN") via cron. log: $LOG"
fi
echo "run it once now to check auth/push:"
echo "  cd '$DATA' && claude -p /env-parity:parity-check --allowedTools \"$ALLOWED\""
