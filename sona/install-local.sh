#!/usr/bin/env bash
# Install Arrow Shooter for just you on Sona. Run: sona/install-local.sh
# It appears in the menu under Games. To remove it: sona/install-local.sh remove
# Your settings and high scores stay in ~/.local/share/SonaGroop/ArrowShooter.
set -euo pipefail
cd "$(dirname "$0")/.."
SHARE=${XDG_DATA_HOME:-$HOME/.local/share}
LINK=$SHARE/arrow-shooter/app
if [ "${1:-}" = remove ]; then
  rm -f "$LINK" "$SHARE/applications/arrow-shooter.desktop"
  echo "Arrow Shooter removed from the menu."
  exit 0
fi
mkdir -p "$SHARE/arrow-shooter" "$SHARE/applications"
nix-build default.nix -o "$LINK" >/dev/null
sed "s|^Exec=.*|Exec=$LINK/bin/arrow-shooter|" sona/arrow-shooter.desktop > "$SHARE/applications/arrow-shooter.desktop"
command -v update-desktop-database >/dev/null && update-desktop-database "$SHARE/applications" 2>/dev/null || true
echo "Arrow Shooter installed. Find it in the menu under Games."
