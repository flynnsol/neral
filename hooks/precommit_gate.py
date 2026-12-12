# No-op shim. Claude Code sessions that loaded the pre-0.5 hooks.json still run this path before
# every Bash call, and a missing file makes Python exit 2, which blocks every command.
# Remove it in a later release.
