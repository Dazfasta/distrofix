#!/bin/sh
# Distrofix installer – installs for the current user only (no admin needed).
#   ./install.sh            install or update
#   ./install.sh uninstall  remove everything again
set -e
APP=io.github.dazfasta.Distrofix
HERE=$(cd "$(dirname "$0")" && pwd)
DEST="$HOME/.local/share/distrofix"
BIN="$HOME/.local/bin/distrofix"
DESKTOP="$HOME/.local/share/applications/$APP.desktop"
ICON="$HOME/.local/share/icons/hicolor/scalable/apps/$APP.svg"

if [ "$1" = "uninstall" ]; then
    rm -rf "$DEST" "$BIN" "$DESKTOP" "$ICON"
    systemctl --user disable --now distrofix-check.timer 2>/dev/null || true
    rm -f "$HOME/.config/systemd/user/distrofix-check.service" "$HOME/.config/systemd/user/distrofix-check.timer"
    echo "Distrofix removed. Your settings are in ~/.config/distrofix (delete it if you like)."
    exit 0
fi

# GTK 4 + libadwaita for Python – install them if they're missing
if ! python3 -c 'import gi; gi.require_version("Gtk","4.0"); gi.require_version("Adw","1"); from gi.repository import Adw' 2>/dev/null; then
    . /etc/os-release
    case " $ID $ID_LIKE " in
        *" arch "*)   CMD="pacman -S --needed --noconfirm python-gobject gtk4 libadwaita" ;;
        *" debian "*|*" ubuntu "*) CMD="apt-get install -y python3-gi gir1.2-gtk-4.0 gir1.2-adw-1" ;;
        *" fedora "*) CMD="dnf install -y python3-gobject gtk4 libadwaita" ;;
        *suse*)       CMD="zypper --non-interactive install python3-gobject typelib-1_0-Gtk-4_0 typelib-1_0-Adw-1" ;;
        *) echo "Please install: Python GObject, GTK 4 and libadwaita"; exit 1 ;;
    esac
    echo "Installing GTK 4 and libadwaita (needs your password)…"
    if command -v pkexec >/dev/null; then pkexec $CMD; else sudo $CMD; fi
fi

rm -rf "$DEST"
mkdir -p "$DEST" "$(dirname "$BIN")" "$(dirname "$DESKTOP")" "$(dirname "$ICON")"
cp -r "$HERE/src" "$HERE/data" "$DEST/"
find "$DEST" -name __pycache__ -prune -exec rm -rf {} +
printf '#!/bin/sh\nexec python3 -I "%s/src/app.py" "$@"\n' "$DEST" > "$BIN"
chmod +x "$BIN"
sed "s|^Exec=.*|Exec=$BIN|" "$HERE/data/$APP.desktop" > "$DESKTOP"
cp "$HERE/data/icons/hicolor/scalable/apps/$APP.svg" "$ICON"
update-desktop-database "$(dirname "$DESKTOP")" 2>/dev/null || true
gtk-update-icon-cache -f -t "$HOME/.local/share/icons/hicolor" 2>/dev/null || true
echo "Distrofix is installed – find it in your app menu."
