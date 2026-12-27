# dotfiles

Setup and recovery detail: `SETUP-NOTES.md`. How a script works and why: the comment at its top.

- This repository is public. On both Fedora hosts `~/.config/hypr`, `~/.config/waybar` and others are symlinks into it, so editing live config edits the repo, and `dotfiles-sync.timer` commits and pushes everything here (`git add -A`) every 15 minutes. No secrets, private files or backup copies in this folder.
- Do not run `install.sh` on a working machine (full `dnf upgrade`, re-enables services). Any dnf install carries `--exclude=gdm`: a GDM install once locked the owner out.
- Per-host config is `local.<hostname>.conf` / `local.<hostname>.jsonc` (`fedora` = laptop, `brandon-fedora` = desktop). The bare `local.conf` / `local.jsonc` are gitignored symlinks made by `scripts/apply-host-local.sh`: edit the host file, and keep laptop-only things (battery, `blueman-applet`) out of the shared files.
- Waybar's `style.css` is generated: edit `style.css.base`, then run `scripts/switch-theme.sh <theme>`.
- Files in `systemd/` are copied to `~/.config/systemd/user/`, not linked: after an edit, copy again and `systemctl --user daemon-reload`.
- `~/code` syncs between the Fedora hosts with Syncthing (folder id `code`). Each host writes only its own `~/code/.sync-status/<host>.status`.
- Desktop monitors: match the AOC by `desc:AOC Q27G3WG8`, not by port; its port name has changed before (`HDMI-A-1` to `DP-2`).
- The desktop uses `tuned-ppd` (the Fedora 44 default, conflicts with `power-profiles-daemon`), so `powerprofilesctl` is missing there on purpose.
- WiFi: DU campus is `eduroam` through `scripts/setup-du-wifi.sh` (password stored in the profile, because there is no secret agent). If it connects but gets no IP: `nmcli connection modify eduroam 802-1x.phase1-auth-flags tls-1-3-disable`; the old gist value `32` means something else on NM 1.56. Login-page networks (DU Guest, hotels) are handled by `captive-portal-watch.sh`.
