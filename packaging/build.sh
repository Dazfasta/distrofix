#!/bin/sh
# Builds distrofix_<ver>_all.deb and distrofix-<ver>-1.noarch.rpm into OUT (default: dist/).
# Needs dpkg-deb and rpmbuild (on Ubuntu: apt install rpm). Used by .github/workflows/packages.yml.
set -e
HERE=$(cd "$(dirname "$0")/.." && pwd)
OUT=$(mkdir -p "${1:-$HERE/dist}" && cd "${1:-$HERE/dist}" && pwd)
APP=io.github.dazfasta.Distrofix
VER=$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$HERE/src/app.py")
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# ---- the files, laid out as on the installed system ----
R="$TMP/root"
mkdir -p "$R/usr/share/distrofix" "$R/usr/bin" "$R/usr/share/applications" \
         "$R/usr/share/icons/hicolor/scalable/apps" "$R/usr/share/metainfo"
cp -r "$HERE/src" "$HERE/data" "$R/usr/share/distrofix/"
find "$R" -name __pycache__ -prune -exec rm -rf {} +
printf '#!/bin/sh\nexec python3 -I /usr/share/distrofix/src/app.py "$@"\n' > "$R/usr/bin/distrofix"
chmod 755 "$R/usr/bin/distrofix"
sed "s|^Exec=.*|Exec=distrofix|" "$HERE/data/$APP.desktop" > "$R/usr/share/applications/$APP.desktop"
cp "$HERE/data/icons/hicolor/scalable/apps/$APP.svg" "$R/usr/share/icons/hicolor/scalable/apps/"
sed "s|@VERSION@|$VER|" "$HERE/packaging/$APP.metainfo.xml" > "$R/usr/share/metainfo/$APP.metainfo.xml"
chmod -R u=rwX,go=rX "$R"

SUMMARY="Fix common Linux problems with one click"
DESC="Distrofix checks your computer, tells you in plain words what is wrong and fixes it when you press a button: sound, games, drivers, Wi-Fi, updates and more. Made for people who are new to Linux."

# ---- .deb (Ubuntu, Linux Mint, Pop!_OS, Debian) ----
D="$TMP/deb"
cp -a "$R" "$D"
mkdir -p "$D/DEBIAN"
cat > "$D/DEBIAN/control" <<CTL
Package: distrofix
Version: $VER
Architecture: all
Maintainer: Dazfasta <Dazfasta@users.noreply.github.com>
Depends: python3 (>= 3.10), python3-gi, gir1.2-gtk-4.0, gir1.2-adw-1 (>= 1.5)
Recommends: pkexec | policykit-1, pciutils
Section: utils
Priority: optional
Homepage: https://github.com/Dazfasta/distrofix
Installed-Size: $(du -sk "$R" | cut -f1)
Description: $SUMMARY
 $DESC
CTL
dpkg-deb --root-owner-group --build "$D" "$OUT/distrofix_${VER}_all.deb" >/dev/null

# ---- .rpm (Fedora, openSUSE) ----
S="$TMP/rpm"
mkdir -p "$S/SPECS"
cat > "$S/SPECS/distrofix.spec" <<SPEC
Name:      distrofix
Version:   $VER
Release:   1
Summary:   $SUMMARY
License:   GPL-3.0-or-later
URL:       https://github.com/Dazfasta/distrofix
BuildArch: noarch
Requires:  python3 >= 3.10
Requires:  python3-gobject
Requires: (typelib-1_0-Gtk-4_0 if openSUSE-release)
Requires: (gtk4 or openSUSE-release)
Requires: (typelib-1_0-Adw-1 if openSUSE-release)
Requires: (libadwaita or openSUSE-release)
Recommends: pciutils

%description
$DESC

%install
cp -a $R/. %{buildroot}/

%files
/usr/bin/distrofix
/usr/share/distrofix
/usr/share/applications/$APP.desktop
/usr/share/icons/hicolor/scalable/apps/$APP.svg
/usr/share/metainfo/$APP.metainfo.xml
SPEC
rpmbuild --quiet -bb --define "_topdir $S" --define "_rpmdir $OUT" --define "_build_name_fmt %%{NAME}-%%{VERSION}-%%{RELEASE}.%%{ARCH}.rpm" \
    --define "__brp_mangle_shebangs %{nil}" --define "debug_package %{nil}" "$S/SPECS/distrofix.spec"
ls -l "$OUT"
