#!/bin/bash
# ==============================================================================
# 7 Days Salvation (Modern SDL3 Engine Reimplementation - Hebdomad: Seven Vigils)
# Standalone Native Linux Launcher
# ==============================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNTIME_DIR="$SCRIPT_DIR/runtime"
VITA3K="$RUNTIME_DIR/vita3k/Vita3K-x86_64.AppImage"
VITA_HOME="$RUNTIME_DIR/vita3k/vita_home"
SYSROOT="$RUNTIME_DIR/sysroot"
QEMU="$RUNTIME_DIR/bin/qemu-arm"
BIN="$SCRIPT_DIR/bin/hebdomad"
DATA="$SCRIPT_DIR/data/res.spk"

if [ ! -f "$DATA" ]; then
    echo "[!] Error: Game resource archive not found at: $DATA" >&2
    exit 1
fi

# Audio configuration (PulseAudio / PipeWire)
if [ -S "/run/user/$(id -u)/pulse/native" ]; then
    export PULSE_SERVER="unix:/run/user/$(id -u)/pulse/native"
fi
if [ -d "/run/user/$(id -u)" ]; then
    export XDG_RUNTIME_DIR="/run/user/$(id -u)"
fi

# Display configuration (Force X11/EGL to prevent KDE Wayland EGL_PLATFORM=wayland segfault)
unset WAYLAND_DISPLAY
export EGL_PLATFORM=x11
export SDL_VIDEO_DRIVER=x11
export DISPLAY="${DISPLAY:-:1}"

# Parse launcher options:
# Default: Native x86_64 Vulkan Hardware GPU via Vita3K (60 FPS, 2x Res)
# --fullscreen / -f : Launch in fullscreen mode (or press F11 in-game)
# --qemu            : Legacy ARMEL software-rendering mode (slow, ~3.5 FPS)
USE_QEMU=0
VITA_FULLSCREEN=""
GAME_ARGS=()
TARGET_BIN="$BIN"
RES_MODE="Native Vulkan GPU (60 FPS, 2x Internal Res, 960x544 Window)"

for arg in "$@"; do
    case "$arg" in
        --qemu)
            USE_QEMU=1
            ;;
        --fullscreen|-f)
            VITA_FULLSCREEN="-F"
            if [ -f "$SCRIPT_DIR/bin/hebdomad_fullscreen" ]; then
                TARGET_BIN="$SCRIPT_DIR/bin/hebdomad_fullscreen"
            fi
            GAME_ARGS+=("--fullscreen")
            RES_MODE="Fullscreen (Native Display)"
            ;;
        --hires|--native|--highres)
            ;;
        *)
            GAME_ARGS+=("$arg")
            ;;
    esac
done

# Use Vita3K Native Vulkan Hardware GPU by default (unless --qemu is requested)
if [ "$USE_QEMU" -eq 0 ] && [ -x "$VITA3K" ]; then
    # Ensure res.spk symlink exists in Vita3K ux0:data/HebdomadSevenVigils/
    VITA_DATA_DIR="$VITA_HOME/share/Vita3K/Vita3K/ux0/data/HebdomadSevenVigils"
    mkdir -p "$VITA_DATA_DIR"
    if [ ! -e "$VITA_DATA_DIR/res.spk" ]; then
        ln -sf "$DATA" "$VITA_DATA_DIR/res.spk"
    fi

    echo "===================================================================="
    echo "    7 Days Salvation (Hebdomad: Seven Vigils - Modern SDL3 Engine)"
    echo "===================================================================="
    echo "  * Architecture  : Native x86_64 Vulkan Hardware GPU (Vita3K)"
    echo "  * Data Archive  : $DATA"
    echo "  * Save Location : $VITA_DATA_DIR/saves"
    echo "  * Audio Driver  : PulseAudio / PipeWire Hardware Output"
    echo "  * Display       : $DISPLAY"
    echo "  * Performance   : 60 FPS Hardware Vulkan (2x Supersampled)"
    echo "  * Render Mode   : $RES_MODE"
    echo "--------------------------------------------------------------------"
    echo "  Default Controls:"
    echo "    - Movement    : Arrow Keys / WASD"
    echo "    - Action / OK : X / Space (Cross)"
    echo "    - Cancel/Back : C / Esc (Circle)"
    echo "    - Menu / Map  : Z (Square) / V (Triangle)"
    echo "    - Start/Pause : Enter"
    echo "    - Fullscreen  : F11"
    echo "===================================================================="
    echo ""

    export HOME="$VITA_HOME"
    export XDG_DATA_HOME="$VITA_HOME/share"
    export XDG_CONFIG_HOME="$VITA_HOME/config"
    export XDG_CACHE_HOME="$VITA_HOME/cache"

    cd "$SCRIPT_DIR/runtime/vita3k"
    exec "$VITA3K" --frontend sdl -B Vulkan $VITA_FULLSCREEN -r HBDM00001
fi

# Legacy QEMU-ARM fallback (--qemu)
if [ ! -f "$QEMU" ] || [ ! -f "$BIN" ]; then
    echo "[!] Error: Engine binaries not found in $SCRIPT_DIR" >&2
    exit 1
fi

mkdir -p "$SCRIPT_DIR/save"
export XDG_DATA_HOME="$SCRIPT_DIR/save"
CORES=$(nproc 2>/dev/null || echo 4)
export LP_NUM_THREADS="$CORES"
export MESA_DEBUG=0

echo "===================================================================="
echo "    7 Days Salvation (Hebdomad: Seven Vigils - Legacy QEMU Mode)"
echo "===================================================================="
echo "  * Display       : $DISPLAY (X11 EGL)"
echo "  * Multi-Core    : Mesa LLVMpipe Parallel Rasterizer ($CORES Threads)"
echo "  * Render Mode   : $RES_MODE"
echo "===================================================================="
echo ""

cd "$SCRIPT_DIR"

exec "$QEMU" -cpu max -tb-size 512 -L "$SYSROOT" \
    -E LD_LIBRARY_PATH="/lib:/usr/lib/arm-linux-gnueabi" \
    -E LP_NUM_THREADS="$LP_NUM_THREADS" \
    -E EGL_PLATFORM=x11 \
    -E SDL_VIDEO_DRIVER=x11 \
    -E XDG_DATA_HOME="$XDG_DATA_HOME" \
    -E PULSE_SERVER="$PULSE_SERVER" \
    -E XDG_RUNTIME_DIR="$XDG_RUNTIME_DIR" \
    "$TARGET_BIN" --spk "$DATA" "${GAME_ARGS[@]}"
