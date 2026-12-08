#!/usr/bin/env bash
# Set the AOC as XWayland primary so Wine games use its 1440p display modes
# and pointer coordinates. This does not rearrange monitors or workspaces.
set -u
for ((attempt=0; attempt<15; attempt++)); do
    output=$(/usr/bin/hyprctl monitors -j 2>/dev/null | /usr/bin/python3 -c '
import json, sys
try:
    monitors = json.load(sys.stdin)
except (ValueError, OSError):
    sys.exit(1)
for monitor in monitors:
    if monitor.get("description", "").startswith("AOC Q27G3WG8"):
        print(monitor["name"])
        break
' 2>/dev/null)
    if [[ -n "$output" ]] && /usr/bin/xrandr --output "$output" --primary; then
        exit 0
    fi
    sleep 1
done
exit 1
