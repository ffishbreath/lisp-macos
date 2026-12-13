#!/usr/bin/env bash

# Build a macOS .app bundle with PyInstaller.
#
# The resulting bundle contains Python, PyQt5, LiSP and the Python
# dependencies installed in the Poetry environment. GStreamer itself is
# provided by Homebrew (or the official GStreamer macOS runtime) and is found
# at runtime by the PyInstaller hook in this directory.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
BUILD_ROOT="${BUILD_ROOT:-$PROJECT_ROOT/build/macos}"
DIST_DIR="$BUILD_ROOT/dist"
WORK_DIR="$BUILD_ROOT/work"
ICON_PATH="$BUILD_ROOT/LiSP.icns"
APP_PATH="$DIST_DIR/LiSP.app"

if [[ "$(uname -s)" != "Darwin" ]]; then
    echo "error: this script must run on macOS" >&2
    exit 1
fi

if ! command -v poetry >/dev/null 2>&1; then
    echo "error: poetry is not installed" >&2
    exit 1
fi

if ! poetry run python -c "import PyInstaller" >/dev/null 2>&1; then
    echo "error: PyInstaller is not installed in the Poetry environment" >&2
    echo "       run: poetry install --with packaging" >&2
    exit 1
fi

mkdir -p "$BUILD_ROOT"

make_icon() {
    local source="$PROJECT_ROOT/dist/linuxshowplayer.png"
    local iconset="$BUILD_ROOT/LiSP.iconset"

    if [[ ! -f "$source" ]]; then
        echo "warning: icon source not found: $source" >&2
        return
    fi

    rm -rf "$iconset"
    mkdir -p "$iconset"

    for size in 16 32 128 256 512; do
        sips -z "$size" "$size" "$source" \
            --out "$iconset/icon_${size}x${size}.png" >/dev/null
        sips -z "$((size * 2))" "$((size * 2))" "$source" \
            --out "$iconset/icon_${size}x${size}@2x.png" >/dev/null
    done

    iconutil -c icns "$iconset" -o "$ICON_PATH"
}

make_icon

VERSION="$(poetry run python -c 'import lisp; print(lisp.__version__)')"
export LISP_VERSION="$VERSION"

if [[ -n "${LISP_ICON:-}" ]]; then
    export LISP_ICON
elif [[ -f "$ICON_PATH" ]]; then
    export LISP_ICON="$ICON_PATH"
fi

GSTREAMER_PREFIX="${GSTREAMER_PREFIX:-}"
if [[ -z "$GSTREAMER_PREFIX" ]] && command -v brew >/dev/null 2>&1; then
    GSTREAMER_PREFIX="$(brew --prefix gstreamer 2>/dev/null || true)"
fi

if [[ -n "$GSTREAMER_PREFIX" ]] &&
    [[ -d "$GSTREAMER_PREFIX/lib/gstreamer-1.0" ]]; then
    echo "Using GStreamer from: $GSTREAMER_PREFIX"
    export LISP_GSTREAMER_PREFIX="$GSTREAMER_PREFIX"
else
    echo "warning: GStreamer was not found." >&2
    echo "         Install it with: brew install gstreamer" >&2
    echo "         The app will look for a system GStreamer at runtime." >&2
fi

rm -rf "$DIST_DIR" "$WORK_DIR"

poetry run pyinstaller \
    --noconfirm \
    --clean \
    --distpath "$DIST_DIR" \
    --workpath "$WORK_DIR" \
    "$SCRIPT_DIR/LinuxShowPlayer.spec"

if [[ ! -d "$APP_PATH" ]]; then
    echo "error: expected application bundle was not created: $APP_PATH" >&2
    exit 1
fi

# Ad-hoc signing is enough for local use and is required on Apple Silicon.
if command -v codesign >/dev/null 2>&1; then
    xattr -cr "$APP_PATH"
    codesign --force --deep --sign - "$APP_PATH"
fi

echo
echo "Application bundle: $APP_PATH"
echo "Launch with:       open \"$APP_PATH\""
