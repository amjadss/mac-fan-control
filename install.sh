#!/bin/bash
# Installs Mac Fan Control for Linux and everything it needs from the single package in dist/.
#   sudo bash install.sh            install (or update)
#   sudo bash install.sh --force    install even if this computer has no Apple SMC fans
set -e
cd "$(dirname "$0")"

if [ "$(id -u)" -ne 0 ]; then echo "Run with sudo:  sudo bash install.sh"; exit 1; fi
command -v apt-get >/dev/null || { echo "This installer needs apt (Ubuntu, Debian, Linux Mint, Pop!_OS...)."; exit 1; }

if [ ! -d /sys/devices/platform/applesmc.768 ] && [ "$1" != "--force" ]; then
    modprobe applesmc 2>/dev/null || true
    if [ ! -d /sys/devices/platform/applesmc.768 ]; then
        echo "STOP: the Apple SMC driver (applesmc) is not available on this computer."
        echo "      Mac Fan Control for Linux only works on Intel Macs. See COMPATIBILITY.md."
        echo "      (To install anyway: sudo bash install.sh --force)"
        exit 1
    fi
fi

DEB=$(ls dist/mac-fan-control_*_all.deb 2>/dev/null | sort -V | tail -1 || true)
if [ -z "$DEB" ]; then
    echo "No package in dist/ yet: building it."
    bash ./build-deb.sh
    DEB=$(ls dist/mac-fan-control_*_all.deb | sort -V | tail -1)
fi

# apt's download user cannot read packages inside a home folder: install from a temporary copy
TMP=$(mktemp -d /tmp/mac-fan-control.XXXXXX)
trap 'rm -rf "$TMP"' EXIT
cp "$DEB" "$TMP/"
chmod 755 "$TMP"; chmod 644 "$TMP"/*.deb

echo "=== Installing $(basename "$DEB") and its dependencies ==="
apt-get update -qq || true
DEBIAN_FRONTEND=noninteractive apt-get install -y "$TMP/$(basename "$DEB")"

echo
echo "=== Mac Fan Control for Linux is installed ==="
echo "Open 'Mac Fan Control for Linux' from the applications menu."
echo "The top bar indicator appears after you log out and log in again."
