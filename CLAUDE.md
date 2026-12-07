# CLAUDE.md — dotfiles operational notes

Short, factual notes so a future session can redo things fast. Deep setup/disaster
docs live in `SETUP-NOTES.md`; this file is the "how it's wired now" quick reference.

## Config sync system (both machines)

**Goal:** every machine's config lives in the repo and auto-syncs, so either host
can see + reuse the other's setup (this was added after the laptop couldn't see the
desktop's waybar `local.jsonc`).

- **Deploy model:** stow folds at the **directory** level — `~/.config/hypr` and
  `~/.config/waybar` are symlinks INTO the repo (`readlink ~/.config/hypr` →
  `../dotfiles/hypr/.config/hypr`). So **editing live config IS editing the repo**
  (same inode); there is no copy step and no drift. Files inside read as regular
  files but are the repo files.
- **Per-host config is tracked, namespaced by hostname.** The shared configs
  include the bare `local.conf` / `local.jsonc`, which are host-selected **symlinks**
  → this host's tracked `local.<hostname>.{conf,jsonc}` (laptop hostname `fedora`,
  desktop `brandon-fedora`). Bare names stay gitignored; `local.<host>.*` are
  committed. Resolver: `scripts/apply-host-local.sh` (idempotent; run by install.sh
  after stow; seeds a new host from `*.example`).
- **Auto commit+push:** `scripts/dotfiles-sync.sh` does `pull --rebase --autostash`
  → `add -A` → `commit "auto(<host>): …"` → `push`. Skips cleanly when offline.
  Driven by user timer `dotfiles-sync.timer` (unit source in `systemd/`, deployed to
  `~/.config/systemd/user/`): ~2 min after enable, 3 min after login, then every
  15 min; `Persistent=true` catches up after suspend. Run by hand:
  `systemctl --user start dotfiles-sync.service`. No sudo (user systemd).
- **New machine:** `./install.sh` handles it (stow → apply-host-local.sh → enable
  timer). Existing machine, manual: `cp systemd/dotfiles-sync.* ~/.config/systemd/user/
  && systemctl --user daemon-reload && systemctl --user enable --now dotfiles-sync.timer`.

## Cross-machine WORK sync (~/code via Syncthing) — both machines

**Goal:** projects (incl. uncommitted WIP) mirror between laptop & desktop, and each
machine can see what the other was last doing. Config sync (above) is separate.

- **Transport:** Syncthing (P2P, no cloud), user service `syncthing.service`,
  sharing `~/code` as folder id `code`. GUI at `http://127.0.0.1:8384`.
- **Convention:** projects live under `~/code` — that whole tree syncs both ways.
- **Awareness:** each host writes ONLY its own heartbeat to
  `~/code/.sync-status/<host>.status` (project / branch / last-touched file /
  timestamps — no write conflicts by design; Syncthing carries the files).
  Writer: `scripts/work-status.sh update`, driven by `work-heartbeat.timer`
  (every 5 min; unit source in `systemd/`, deployed to `~/.config/systemd/user/`).
  Reader: `work-status` (zsh alias → `scripts/work-status.sh`) prints all hosts.
- **New machine:** install.sh does everything except pairing. Manual on an
  existing machine: install syncthing (`--exclude=gdm`!), `mkdir -p ~/code`,
  `systemctl --user enable --now syncthing.service`,
  `syncthing cli config folders add --id code --label code --path ~/code`,
  `cp systemd/work-heartbeat.* ~/.config/systemd/user/ && systemctl --user
  daemon-reload && systemctl --user enable --now work-heartbeat.timer`.
- **One-time device pairing (needs both machines up):** on each GUI
  (127.0.0.1:8384) → Add Remote Device (IDs: `syncthing cli show system | rg myID`),
  accept on the other side, then share folder `code` with the new device and
  accept the folder on the receiving end (point it at `~/code`).
  Laptop `fedora` device ID: `YNY5WM2-XC2PYS3-XKKGQOK-HFCELUE-ASMFA3N-63QIK7N-FG6WTCN-VKZLEAF`.

## Framework Laptop 13 (host `fedora`, Ryzen AI 7 350)

### Bluetooth
- **Packages:** `blueman` (+ deps `nautilus-python`, `blueman-nautilus`). Always
  `dnf … --exclude=gdm` (GDM install once locked the user out).
- **Services:** `bluetooth.service` (system, already enabled). `blueman-applet`
  autostarts via `exec-once = blueman-applet` in `hypr/.config/hypr/local.fedora.conf`
  (laptop-only — the shared `hyprland.conf` stays applet-free so the desktop is
  unaffected). Provides the waybar systray BT menu.
- **Pair headphones (CLI):**
  ```
  bluetoothctl
  > power on          # already on
  > scan on           # note the device MAC, then: scan off
  > pair  <MAC>
  > trust <MAC>       # trust = auto-reconnect forever
  > connect <MAC>
  ```
  Or use the blueman tray icon. AirPods need the case **setup button** held until it
  blinks white to enter pairing mode (they pair by iCloud proximity on Apple devices,
  but a non-Apple host requires that button — no CLI workaround).
- **A2DP vs HSP gotcha:** if audio is tinny/mono, the device is on the HSP/HFP
  headset profile. Switch to stereo:
  `pactl set-card-profile bluez_card.<MAC_underscored> a2dp-sink`
  (or blueman → right-click device → Audio Profile → High Fidelity Playback A2DP).

### Caffeine / idle-inhibit waybar toggle — DONE 2026-07-18 (shared)
Implemented as **shared** config (both machines), not per-host: the `custom/caffeine`
module lives in `waybar/config.jsonc`, its amber-chip CSS in `style.css.base`, and the
toggle in `hypr/.config/hypr/caffeine-toggle.sh` (stow-linked to `~/.config/hypr/`).
The toggle **kills/relaunches `hypridle`** (ON = hypridle killed, so NO idle timers
exist → no blank/lock/suspend; OFF = relaunch via `hyprctl dispatch exec` for a clean
Wayland connection). It signals waybar with `SIGRTMIN+9` after flipping state. The only
per-host bit is putting `"custom/caffeine"` in each host's `modules-right`
(`local.<host>.jsonc`) — both hosts now have it. `hypridle` is installed + autostarted
(`hyprland.conf` exec-once → `run-hypridle.sh`) on both. Laptop `fedora` uses
MacBook Air idle: 2 min display-off on battery, 10 min on AC (touch wakes with
no password); lock only on suspend 1 min later or lid close. `idle-power-watch.sh`
swaps profiles on plug/unplug. Desktop keeps
5 min blank/lock, 15 min suspend. For the amber styling to render, run
`scripts/switch-theme.sh <theme>` once (regenerates `style.css` from `.base`).

### Captive-portal WiFi login popup — DONE 2026-07-18 (shared)
Hotels / airports / **DU Guest** gate the internet behind a login page. Hyprland has
**no DE agent** to pop that page (macOS/GNOME/KDE do), so NM detected the portal but
nothing showed it → "connected", no internet, no popup. That was the Framework
airport failure. Fix is **shared** (both hosts):
`hypr/.config/hypr/captive-portal-watch.sh` (stow-linked to `~/.config/hypr/`), launched
from the shared `hyprland.conf` `exec-once`. It follows `nmcli monitor` and on a rising
edge into `portal` runs `notify-send` + `xdg-open http://neverssl.com` (plain-HTTP →
gateway hijacks it to the real login page). Rising-edge debounce (fires once, re-arms
after login); self-restarts if `nmcli monitor` dies. **Manual fallback:** right-click
the waybar wifi module (`wifi-login.sh`) if NM doesn't flag `portal`. **No sudo/config
needed** — NM's connectivity check is already on (`NetworkManager-config-connectivity-fedora`,
`nmcli networking connectivity`). Testing hooks: `CAPTIVE_PORTAL_DRYRUN=1` +
`CAPTIVE_PORTAL_LOG=<path>` log the action instead of opening a browser. Proven test
(no airport needed): override the connectivity-check `response=` to a non-matching
string → NM reports `portal` exactly like a real gateway; self-revert after. Verified
end-to-end against real NM state. Live-start without a Hypr restart:
`hyprctl dispatch exec "~/.config/hypr/captive-portal-watch.sh"`.

### DU campus WiFi (eduroam) — 2026-08-27 (shared script, run once on the laptop)
Student/staff network is **eduroam**, not a login page (DU Guest is the portal one).
WPA-Enterprise PEAP/MSCHAPv2; username = full DU email. Hyprland has no NM secret
agent (no nm-applet / gnome-keyring), and nmtui does not prompt for EAP fields on
first activate, so a stored profile is required. One-shot:
`bash ~/dotfiles/scripts/setup-du-wifi.sh` (creates/updates the `eduroam` NM
connection, password stored in the profile, MAC = permanent, autoconnect). Does
**not** need the SSID in range — run at home, it associates on campus. If it
associates but never gets an IP: `nmcli connection modify eduroam 802-1x.phase1-auth-flags tls-1-3-disable`
then `nmcli connection up eduroam` (Fedora TLS-1.3 vs old RADIUS). On NM 1.56,
`32` is `tls-1-0-enable` — do not use the old Fedora 39 gist value. DU is not on
cat.eduroam.org. Waybar wifi click still opens `nmtui` to pick a network.

### Power daemon — desktop keeps `tuned-ppd` (2026-07-18)
On `brandon-fedora`, `install-qol.sh`'s `power-profiles-daemon` install silently fails:
Fedora 44 ships **`tuned-ppd`** (active), which owns the same power-profiles D-Bus
service and conflicts with ppd. Left as-is — tuned-ppd is the F44 default and the DE/
waybar widgets talk to the same D-Bus API. Consequence: **no `powerprofilesctl` CLI**
on the desktop (harmless — battery-less). To force ppd instead:
`sudo dnf swap tuned-ppd power-profiles-daemon`. The laptop is likely on tuned-ppd too.

## Laptop vs desktop differences
- **waybar:** laptop `modules-right` includes `battery`; desktop omits it.
- **hypr:** monitor (`eDP-1 2880x1920@120 2x` vs desktop `DP-1` + the AOC, matched
  by `desc:AOC Q27G3WG8` since 2026-12-06 because its port name changed from
  `HDMI-A-1` to `DP-2`; waybar `persistent-workspaces` lists both names); file
  manager bind (`nautilus` vs `dolphin`); laptop has the `blueman-applet` exec-once.
- Per-host files: `local.fedora.*` (laptop) vs `local.brandon-fedora.*` (desktop).
