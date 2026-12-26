#!/usr/bin/env bash
# ==============================================================================
# 7 Days: Salvation - PC Linux Launcher (Native Window)
# ==============================================================================
# Runs the official Soft3D PC x86 build of 7 Days: Salvation on Linux.
# Strictly contained within /media/a1/game p/7-Days-Salvation_Symbian_EN
# No root access required. No files written to /home or /root.
# ==============================================================================

set -e

BASE_DIR="/media/a1/game p/7-Days-Salvation_Symbian_EN"
cd "$BASE_DIR"

# If command line arguments were provided, pass them directly to the native launcher binary
if [ "$#" -gt 0 ]; then
    exec "$BASE_DIR/7days_salvation" "$@"
fi

echo "================================================================="
echo "        7 Days: Salvation - PC Linux Launcher                    "
echo "================================================================="
echo "Select Version:"
echo "  1) English PC Build (208x154, English text) [Default]"
echo "  2) High-Res PC Build (320x240, Chinese text)"
echo ""
read -r -p "Enter version choice [1-2, default 1]: " VER_CHOICE
VER_CHOICE=${VER_CHOICE:-1}

if [ "$VER_CHOICE" = "2" ]; then
    exec "$BASE_DIR/7days_salvation" --cn
else
    exec "$BASE_DIR/7days_salvation" --en
fi

