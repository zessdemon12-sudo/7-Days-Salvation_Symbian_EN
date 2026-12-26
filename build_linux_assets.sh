#!/usr/bin/env bash
# ==============================================================================
# 7 Days: Salvation - Complete Linux Build & Extraction Pipeline
# ==============================================================================
# Strictly contained within /media/a1/game p/7-Days-Salvation_Symbian_EN
# Zero writes to /home or /root
# ==============================================================================

set -e

BASE_DIR="/media/a1/game p/7-Days-Salvation_Symbian_EN"
cd "$BASE_DIR"

echo "================================================================="
echo "   7 Days: Salvation - Master Linux Build & Extraction Suite    "
echo "================================================================="

# 1. Compile Native Linux Executable
echo "[1/4] Compiling native Linux executable (7days_salvation)..."
gcc -O2 -Wall launcher.c -o 7days_salvation
chmod +x 7days_salvation
echo "      -> Built native binary: $BASE_DIR/7days_salvation"

# 2. Extract SIS Package
echo "[2/4] Verifying and extracting Symbian SIS package..."
python3 extract_sis.py

# 3. Extract SPK Game Assets
echo "[3/4] Extracting 3,322 internal assets from res.spk..."
python3 extract_spk.py

# 4. Status Check
echo "[4/4] Verifying PC game build directories..."
if [ -d "$BASE_DIR/pc_win32_en" ]; then
    echo "      -> English PC build ready in pc_win32_en/"
fi
if [ -d "$BASE_DIR/pc_win32_cn_320x240" ]; then
    echo "      -> High-Res Chinese PC build ready in pc_win32_cn_320x240/"
fi

echo "================================================================="
echo "Build and extraction complete!"
echo "Run the game anytime using:"
echo "  $BASE_DIR/7days_salvation"
echo "================================================================="
