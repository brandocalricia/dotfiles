# Global context

Identify this host with `hostname -s`.

- `fedora`: Framework 13 laptop, Fedora 44 + Hyprland. Restic bucket `brandon-fedora-home`.
- `brandon-fedora`: desktop, Fedora 44 + Hyprland. Restic bucket `brandon-desktop-home`.
- `Brandons-MacBook-Air-3`: Mac. No restic, no B2.

`~/Documents/BrandoObsid` is the owner's own notebook. Do not read, search or write it unless they ask; when they do, do only what was asked and add no notes of your own. Session logs do not go there.

Fedora hosts:

- Do not run `~/dotfiles/install.sh` or `dnf upgrade`. Any other dnf change carries `--exclude=gdm`. Leave the display manager, greetd, PAM and GDM alone.
- Keep the WiFi setup as it is (NetworkManager). Never print the restic secrets or the DU WiFi password.
