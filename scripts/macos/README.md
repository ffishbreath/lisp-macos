# macOS application bundle

This directory builds a native `LiSP.app` bundle with PyInstaller.

## Requirements

- macOS 11 or newer
- Xcode command-line tools (`xcode-select --install`)
- Python 3.9 through 3.15
- Poetry
- The [official GStreamer runtime](https://gstreamer.freedesktop.org/download/#macos)
  (recommended; it is embedded in the application bundle)

Install the native libraries for the OSC and JACK plugins:

```shell
brew install liblo jack
```

`liblo` is also needed to compile `pyliblo3` on Intel Macs, where no
pre-built wheel is available.

The official GStreamer runtime is the simplest way to get a self-contained
bundle. Homebrew's GStreamer formula can also be used, but it is not embedded
and must remain installed on the machine that runs the application.

If Homebrew packages are unavailable on your system, install the native
libraries manually before `poetry install`. For liblo, build and install the
runtime shared library (for example, with CMake using
`-DCMAKE_INSTALL_NAME_DIR=/usr/local/lib`) so `pyliblo3` can link against it.

Install the Python dependencies and the packaging tools:

```shell
poetry install --with packaging
```

## Build

From the repository root:

```shell
./scripts/macos/build-app.sh
```

The script:

1. creates `build/macos/LiSP.icns` from `dist/linuxshowplayer.png`;
2. runs PyInstaller with `scripts/macos/LinuxShowPlayer.spec`;
3. collects the `lisp` package, `mido`, and `pyliblo3` (including the `liblo`
   shared library) when available;
4. copies the official GStreamer framework into
   `LiSP.app/Contents/Frameworks/GStreamer.framework` and removes
   development-only files;
5. ad-hoc signs the final bundle.

The bundle is written to `build/macos/dist/LiSP.app`. Launch it with:

```shell
open build/macos/dist/LiSP.app
```

For a quick smoke test without opening a window:

```shell
QT_QPA_PLATFORM=offscreen build/macos/dist/LiSP.app/Contents/MacOS/LiSP --help
```

The build is ad-hoc signed. It is suitable for local use and testing, but it
is not notarized for distribution to other machines.

## GStreamer

When the official framework is available, the build copies it into
`LiSP.app/Contents/Frameworks/GStreamer.framework` and removes development-only
files. The application then uses the bundled libraries, typelibs, plugins and
plugin scanner, so it does not need a system GStreamer installation.

The framework is discovered automatically in:

1. `GSTREAMER_FRAMEWORK`,
2. `/Library/Frameworks/GStreamer.framework`.

If no framework is found, the app looks for an installed GStreamer at startup
in:

1. `LISP_GSTREAMER_PREFIX`,
2. a `GStreamer.framework` copied into the bundle,
3. `/Library/Frameworks/GStreamer.framework` (official runtime),
4. `/opt/homebrew/opt/gstreamer` (Homebrew on Apple Silicon),
5. `/usr/local/opt/gstreamer` (Homebrew on Intel).

If GStreamer is missing, the rest of the application can still start, but the
GStreamer backend and media playback will be unavailable.

## Notes

- Logs are written to `~/Library/Logs/LinuxShowPlayer/0.6/lisp.log`.
- Session files use the `.lsp` extension and are registered with the bundle.
- macOS MIDI hot-plug detection uses the polling fallback from the MIDI
  plugin.
- The build output directory is ignored by Git through the existing `build/`
  rule.
