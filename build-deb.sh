#!/bin/bash
# Builds the single install package:  dist/mac-fan-control_<version>_all.deb
# Run on Debian/Ubuntu (needs dpkg-deb and python3). No root needed.
set -euo pipefail
cd "$(dirname "$0")"

VERSION=$(tr -d ' \r\n' < VERSION)
PKG=mac-fan-control
OUT="dist/${PKG}_${VERSION}_all.deb"

command -v dpkg-deb >/dev/null || { echo "dpkg-deb not found: build this on Debian or Ubuntu."; exit 1; }
command -v python3  >/dev/null || { echo "python3 not found."; exit 1; }

STAGE=$(mktemp -d)
trap 'rm -rf "$STAGE"' EXIT
chmod 0755 "$STAGE"        # this folder becomes "/" inside the package: it must not carry mktemp's private mode

put() { install -D -m "$1" "$2" "$STAGE/$3"; }

put 0755 src/macfan-control      usr/bin/macfan-control
put 0755 src/macfan-indicator    usr/bin/macfan-indicator
put 0755 src/macfan-helper       usr/sbin/macfan-helper
put 0755 src/macfan-fixed        usr/sbin/macfan-fixed
put 0644 src/macfan_common.py    usr/share/mac-fan-control/macfan_common.py
put 0644 data/macfan-fixed.service        usr/lib/systemd/system/macfan-fixed.service
put 0644 data/local.macfan.helper.policy  usr/share/polkit-1/actions/local.macfan.helper.policy
put 0644 data/macfan-control.desktop      usr/share/applications/macfan-control.desktop
put 0644 data/macfan-indicator.desktop    etc/xdg/autostart/macfan-indicator.desktop
put 0644 data/macfan-control.svg          usr/share/icons/hicolor/scalable/apps/macfan-control.svg
put 0644 README.md                        usr/share/doc/mac-fan-control/README.md
put 0644 README.ar.md                     usr/share/doc/mac-fan-control/README.ar.md
put 0644 COMPATIBILITY.md                 usr/share/doc/mac-fan-control/COMPATIBILITY.md
put 0644 COMPATIBILITY.ar.md              usr/share/doc/mac-fan-control/COMPATIBILITY.ar.md
put 0644 LICENSE                          usr/share/doc/mac-fan-control/copyright

# One version number everywhere
sed -i "s/^VERSION = .*/VERSION = \"${VERSION}\"/" "$STAGE/usr/share/mac-fan-control/macfan_common.py"

# Refuse to package anything that does not compile or that has Windows line endings
for f in usr/bin/macfan-control usr/bin/macfan-indicator usr/sbin/macfan-helper usr/sbin/macfan-fixed \
         usr/share/mac-fan-control/macfan_common.py; do
    python3 - "$STAGE/$f" <<'PY'
import sys
src = open(sys.argv[1], "rb").read()
if b"\r" in src:
    sys.exit(f"{sys.argv[1]}: Windows line endings")
compile(src, sys.argv[1], "exec")
PY
done

if grep -rlI $'\r' "$STAGE/etc" "$STAGE/usr/lib" "$STAGE/usr/share/applications" "$STAGE/usr/share/polkit-1"; then
    echo "The files listed above have Windows line endings"; exit 1
fi

mkdir -p "$STAGE/DEBIAN"
for s in preinst postinst prerm postrm; do
    if grep -q $'\r' "debian/$s"; then echo "debian/$s: Windows line endings"; exit 1; fi
    install -m 0755 "debian/$s" "$STAGE/DEBIAN/$s"
done
echo "/etc/xdg/autostart/macfan-indicator.desktop" > "$STAGE/DEBIAN/conffiles"
SIZE=$(du -sk --exclude=DEBIAN "$STAGE" | cut -f1)
sed -e "s/@VERSION@/${VERSION}/" -e "s/@SIZE@/${SIZE}/" debian/control.in > "$STAGE/DEBIAN/control"

mkdir -p dist
dpkg-deb --root-owner-group --build "$STAGE" "$OUT" >/dev/null
echo "Built $OUT"
dpkg-deb --info "$OUT" | sed -n 's/^ \(Package\|Version\|Depends\|Installed-Size\):/\1:/p'
