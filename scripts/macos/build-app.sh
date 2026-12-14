#!/usr/bin/env bash

# Build a self-contained macOS .app bundle with PyInstaller.
#
# The resulting bundle contains Python, PyQt5, LiSP, the Python dependencies
# installed in the Poetry environment, and (when available) the official
# GStreamer framework. A Homebrew GStreamer installation is used at runtime if
# it cannot be bundled.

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

if ! poetry run python -c "import pyliblo3" >/dev/null 2>&1; then
    echo "warning: pyliblo3 is not importable, so the OSC plugin will not" >&2
    echo "         be bundled. Install liblo and run 'poetry install'." >&2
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

bundle_gstreamer() {
    local destination="$APP_PATH/Contents/Frameworks/GStreamer.framework"
    local prefix="$destination/Versions/1.0"

    rm -rf "$destination"
    ditto "$GSTREAMER_FRAMEWORK" "$destination"

    # Development-only files, not needed by the runtime. The framework root
    # may only contain a Versions directory and its symlinks, otherwise
    # codesign rejects the bundle as containing "unsealed" content.
    rm -rf "$prefix/bin" "$prefix/Headers" "$prefix/Commands"
    rm -f \
        "$destination/Headers" \
        "$destination/Commands" \
        "$destination/.gitignore"

    # The compiler/launcher files and the Python plugin target the runtime's
    # own Python 3.9 installation, which is not shipped with this application.
    rm -rf "$prefix/lib/python3.9" "$prefix/lib/gst-validate-launcher"
    find "$prefix/lib/gstreamer-1.0" -name 'libgstpython.*' -delete

    echo "Bundled GStreamer from: $GSTREAMER_FRAMEWORK"
}

GSTREAMER_FRAMEWORK="${GSTREAMER_FRAMEWORK:-}"
if [[ -z "$GSTREAMER_FRAMEWORK" ]] &&
    [[ -d "/Library/Frameworks/GStreamer.framework/Versions/1.0/lib/gstreamer-1.0" ]]; then
    GSTREAMER_FRAMEWORK="/Library/Frameworks/GStreamer.framework"
fi

if [[ -n "$GSTREAMER_FRAMEWORK" ]] &&
    [[ ! -d "$GSTREAMER_FRAMEWORK/Versions/1.0/lib/gstreamer-1.0" ]]; then
    echo "warning: not a valid GStreamer framework: $GSTREAMER_FRAMEWORK" >&2
    GSTREAMER_FRAMEWORK=""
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

if [[ -n "$GSTREAMER_FRAMEWORK" ]]; then
    bundle_gstreamer
elif command -v brew >/dev/null 2>&1 &&
    [[ -d "$(brew --prefix gstreamer 2>/dev/null)/lib/gstreamer-1.0" ]]; then
    echo "warning: the GStreamer framework was not found, so it was not bundled." >&2
    echo "         The app will use the Homebrew installation at runtime." >&2
    echo "         For a self-contained bundle, install the official runtime:" >&2
    echo "         https://gstreamer.freedesktop.org/download/#macos" >&2
else
    echo "warning: GStreamer was not found and was not bundled." >&2
    echo "         Media playback will be unavailable unless GStreamer is" >&2
    echo "         installed or LISP_GSTREAMER_PREFIX points to it." >&2
fi

# Ad-hoc signing is enough for local use and is required on Apple Silicon.
if command -v codesign >/dev/null 2>&1; then
    xattr -cr "$APP_PATH"
    codesign --force --deep --sign - "$APP_PATH"
fi

echo
echo "Application bundle: $APP_PATH"
echo "Launch with:       open \"$APP_PATH\""
