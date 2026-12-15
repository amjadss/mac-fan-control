#!/bin/bash
# Removes Mac Fan Control for Linux and hands the fans back to the Mac.
#   sudo bash uninstall.sh            remove the app (keeps the saved fan mode for a later reinstall)
#   sudo bash uninstall.sh --purge    remove the app and its saved settings
set -e
if [ "$(id -u)" -ne 0 ]; then echo "Run with sudo:  sudo bash uninstall.sh"; exit 1; fi

if [ "$1" = "--purge" ]; then
    apt-get purge -y mac-fan-control
else
    apt-get remove -y mac-fan-control
fi

echo
echo "=== Mac Fan Control for Linux removed; the fans are controlled by the Mac again ==="
echo "mbpfan (installed as a dependency) is disabled. To remove it too:  sudo apt autoremove"
