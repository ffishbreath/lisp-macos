# This file is part of Linux Show Player
#
# Copyright 2026 Linux Show Player contributors
#
# Linux Show Player is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Linux Show Player is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Linux Show Player.  If not, see <http://www.gnu.org/licenses/>.

"""macOS-specific runtime configuration for frozen application bundles."""

import ctypes
import logging
import os
import sys
from pathlib import Path

logger = logging.getLogger(__name__)


def _prepend_path(variable, directories):
    """Prepend existing directories to a path-like environment variable."""
    entries = [str(directory) for directory in directories]
    current = os.environ.get(variable, "")

    if current:
        entries.extend(current.split(os.pathsep))

    # Remove empty entries and duplicates while preserving order.
    entries = list(dict.fromkeys(filter(None, entries)))
    if entries:
        os.environ[variable] = os.pathsep.join(entries)


def _gstreamer_prefixes(meipass):
    configured = os.environ.get("LISP_GSTREAMER_PREFIX")
    if configured:
        yield Path(configured).expanduser()

    yield meipass / "GStreamer.framework" / "Versions" / "1.0"
    yield meipass / "Frameworks" / "GStreamer.framework" / "Versions" / "1.0"
    yield meipass / "Resources" / "GStreamer.framework" / "Versions" / "1.0"

    # Official GStreamer macOS runtime.
    yield Path("/Library/Frameworks/GStreamer.framework/Versions/1.0")
    # Homebrew on Apple Silicon and Intel.
    yield Path("/opt/homebrew/opt/gstreamer")
    yield Path("/usr/local/opt/gstreamer")


def _find_gstreamer_prefix(meipass):
    for prefix in _gstreamer_prefixes(meipass):
        try:
            if (prefix / "lib" / "gstreamer-1.0").is_dir():
                return prefix
        except OSError:
            continue

    return None


def _preload_gstreamer(prefix):
    """Load GStreamer libraries before GObject introspection.

    The typelibs reference their libraries by plain file name, which cannot be
    resolved from a framework path at runtime (DYLD_* variables are only read
    when the process starts). Loading them in advance makes the libraries
    available to ``gi.repository``.
    """
    names = (
        "libgstreamer-1.0.0.dylib",
        "libgstapp-1.0.0.dylib",
        "libgstcontroller-1.0.0.dylib",
        "libgstpbutils-1.0.0.dylib",
    )
    loaded = False

    for name in names:
        library = prefix / "lib" / name
        if not library.is_file():
            continue

        try:
            ctypes.CDLL(str(library), mode=ctypes.RTLD_GLOBAL)
            loaded = True
        except OSError:
            logger.debug("Failed to preload GStreamer library: %s", name)

    if not loaded:
        logger.debug("GStreamer libraries not found in %s", prefix / "lib")


def configure_gstreamer_environment():
    """Configure GStreamer discovery for a frozen macOS application.

    Prefer a GStreamer framework copied into the application bundle, and fall
    back to an installed GStreamer runtime. PyInstaller's own GStreamer hook is
    used when GObject introspection files were available at build time.
    """
    if sys.platform != "darwin" or not getattr(sys, "frozen", False):
        return

    meipass = Path(sys._MEIPASS)

    # Keep the registry outside the application bundle, which may be read-only
    # when installed in /Applications.
    registry_dir = (
        Path.home() / "Library" / "Caches" / "LinuxShowPlayer" / "gstreamer-1.0"
    )
    try:
        registry_dir.mkdir(parents=True, exist_ok=True)
        os.environ["GST_REGISTRY"] = str(registry_dir / "registry.bin")
    except OSError:
        logger.debug("Cannot create GStreamer registry directory")

    os.environ["GST_REGISTRY_FORK"] = "no"

    bundled_typelib = meipass / "gi_typelibs" / "Gst-1.0.typelib"
    if bundled_typelib.is_file():
        # PyInstaller bundled GStreamer at build time; keep its plugin paths.
        return

    prefix = _find_gstreamer_prefix(meipass)
    if prefix is None:
        logger.warning(
            "GStreamer was not found; media playback will be unavailable"
        )
        return

    logger.debug("Using GStreamer from: %s", prefix)

    plugin_dir = prefix / "lib" / "gstreamer-1.0"
    typelib_dir = prefix / "lib" / "girepository-1.0"

    # PyInstaller's runtime hook points these at the application directory,
    # which contains unrelated shared libraries. Use only the GStreamer
    # plugins from the selected prefix instead.
    os.environ["GST_PLUGIN_PATH"] = str(plugin_dir)
    os.environ["GST_PLUGIN_SYSTEM_PATH"] = str(plugin_dir)
    # Inherited by the GStreamer plugin scanner subprocess.
    _prepend_path("DYLD_FALLBACK_LIBRARY_PATH", [prefix / "lib"])

    if typelib_dir.is_dir():
        _prepend_path("GI_TYPELIB_PATH", [typelib_dir])

    _preload_gstreamer(prefix)

    for scanner in (
        prefix / "libexec" / "gstreamer-1.0" / "gst-plugin-scanner",
        prefix / "bin" / "gst-plugin-scanner",
    ):
        if scanner.is_file():
            os.environ.setdefault("GST_PLUGIN_SCANNER", str(scanner))
            break
