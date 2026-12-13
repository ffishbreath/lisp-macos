# macOS application bundle

This directory builds a native `LiSP.app` bundle with PyInstaller.

## Requirements

- macOS 11 or newer
- Xcode command-line tools (`xcode-select --install`)
- [Homebrew](https://brew.sh/)
- Python 3.9 through 3.15
- Poetry

Install the GStreamer runtime and the native libraries used by optional
plugins:

```shell
brew install gstreamer liblo jack
```

Install the Python dependencies and the packaging tools:

```shell
poetry install --with packaging
```

## Build

From the repository root:

```shell
./scripts/macos/build-app.sh
```

The bundle is written to `build/macos/dist/LiSP.app`. Launch it with:

```shell
open build/macos/dist/LiSP.app
```

The build is ad-hoc signed. It is suitable for local use and testing, but it
is not notarized for distribution to other machines.

## GStreamer

Media playback requires a GStreamer runtime on the machine that runs the
application. When GStreamer's GObject introspection files are available during
the build, PyInstaller's GStreamer hook embeds the libraries, typelibs and
plugins in the application.

Otherwise, the application looks for an installed GStreamer at startup in:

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
