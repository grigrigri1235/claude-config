#!/bin/bash

# If the command can't be read, block it. Never let an unread command through.
if ! COMMAND=$(python3 -I -c '
import json, sys
command = json.load(sys.stdin)["tool_input"]["command"]
if not isinstance(command, str):
    sys.exit(1)
print(command)
' 2>/dev/null); then
  echo "BLOCKED: the git guardrail hook could not read this command. Check that python3 is installed and the hook input is valid JSON." >&2
  exit 2
fi

DANGEROUS_PATTERNS=(
  "git push"
  "git reset --hard"
  "git clean -fd"
  "git clean -f"
  "git branch -D"
  "git checkout \."
  "git restore \."
  "push --force"
  "reset --hard"
)

for pattern in "${DANGEROUS_PATTERNS[@]}"; do
  if echo "$COMMAND" | grep -qE "$pattern"; then
    echo "BLOCKED: '$COMMAND' matches dangerous pattern '$pattern'. The user has prevented you from doing this." >&2
    exit 2
  fi
done

exit 0
