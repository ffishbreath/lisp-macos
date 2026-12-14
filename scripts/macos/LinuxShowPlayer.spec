# -*- mode: python ; coding: utf-8 -*-

import os
import sys
from importlib.util import find_spec
from pathlib import Path

from PyInstaller.utils.hooks import (
    collect_data_files,
    collect_dynamic_libs,
    collect_submodules,
)

spec_dir = Path(SPECPATH).resolve()
project_root = spec_dir.parent.parent

# collect_data_files() imports the package metadata to locate it, and the
# source tree is not necessarily installed in the active environment.
sys.path.insert(0, str(project_root))

version = os.environ.get("LISP_VERSION", "0.0.0")
icon_path = os.environ.get("LISP_ICON", "")

hiddenimports = collect_submodules("lisp")
hiddenimports += collect_submodules("mido")

# OSC support is optional. When pyliblo3 is available, make sure its compiled
# extension (and any liblo shared library shipped with the wheel) is bundled.
binaries = []
if find_spec("pyliblo3") is not None:
    hiddenimports += collect_submodules("pyliblo3")
    binaries += collect_dynamic_libs("pyliblo3")

hiddenimports += [
    # Used by the GStreamer backend, which may not be importable at build
    # time when GStreamer itself is not installed.
    "numpy",
    "gi.repository.Gst",
    "gi.repository.GstApp",
    "gi.repository.GstController",
    "gi.repository.GstPbutils",
]

# Include every source file, even the modules that cannot be imported at
# build time (for example the GStreamer plugins when GStreamer is not
# installed). LiSP discovers those modules by scanning the package directory
# at runtime, so they must be present in the bundle.
datas = collect_data_files(
    "lisp",
    include_py_files=True,
    excludes=["i18n/ts/**", "**/__pycache__/**"],
)
datas.append((str(project_root / "LICENSE"), "."))

bundle_options = {
    "name": "LiSP.app",
    "bundle_identifier": "org.linuxshowplayer.LinuxShowPlayer",
    "version": version,
    "info_plist": {
        "CFBundleName": "Linux Show Player",
        "CFBundleDisplayName": "Linux Show Player",
        "CFBundleShortVersionString": version,
        "CFBundleVersion": version,
        "CFBundleIdentifier": "org.linuxshowplayer.LinuxShowPlayer",
        "LSApplicationCategoryType": "public.app-category.music",
        "LSMinimumSystemVersion": "11.0",
        "NSHighResolutionCapable": True,
        "NSHumanReadableCopyright": "GPLv3 - Linux Show Player contributors",
        "CFBundleDocumentTypes": [
            {
                "CFBundleTypeName": "Linux Show Player session",
                "CFBundleTypeRole": "Editor",
                "LSHandlerRank": "Owner",
                "CFBundleTypeExtensions": ["lsp"],
                "LSItemContentTypes": ["org.linuxshowplayer.session"],
            }
        ],
        "UTExportedTypeDeclarations": [
            {
                "UTTypeIdentifier": "org.linuxshowplayer.session",
                "UTTypeDescription": "Linux Show Player session",
                "UTTypeConformsTo": ["public.json", "public.data"],
                "UTTypeTagSpecification": {
                    "public.filename-extension": ["lsp"],
                    "public.mime-type": ["application/x-linuxshowplayer"],
                },
            }
        ],
    },
}

if icon_path:
    bundle_options["icon"] = icon_path

a = Analysis(
    [str(spec_dir / "launcher.py")],
    pathex=[str(project_root)],
    binaries=binaries,
    datas=datas,
    hiddenimports=sorted(set(hiddenimports)),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "pyalsa",
        "tkinter",
    ],
    # LiSP discovers plugins and settings pages by scanning package
    # directories at runtime, so the package must exist as files rather than
    # only inside the PyInstaller archive.
    module_collection_mode={"lisp": "py"},
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="LiSP",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="LiSP",
)

app = BUNDLE(coll, **bundle_options)
