<p align="center">
    <img src="https://github.com/FrancescoCeruti/linux-show-player/blob/develop/dist/linuxshowplayer.png?raw=true" alt="Logo" width="100" height=100>
</p>
<h1 align="center">Linux Show Player (macOS fork)</h1>
<h3 align="center">Cue player for stage productions</h3>

<p align="center">
    <a href="https://github.com/ffishbreath/lisp-macos/blob/master/LICENSE"><img alt="License: GPL" src="https://img.shields.io/badge/license-GPL-blue.svg"></a>
    <a href="https://github.com/ffishbreath/lisp-macos/actions/workflows/build-macos.yml"><img alt="Build macOS app" src="https://github.com/ffishbreath/lisp-macos/actions/workflows/build-macos.yml/badge.svg"></a>
    <a href="https://github.com/FrancescoCeruti/linux-show-player/releases/latest"><img src="https://img.shields.io/github/release/FrancescoCeruti/linux-show-player.svg?maxAge=2592000&label=upstream%20release" alt="Upstream release" /></a>
    <a href="https://github.com/astral-sh/ruff"><img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json&label=code%20style" alt="Code style: ruff"></a>
</p>

---
This fork adds experimental macOS support and was made with the assistance of artificial intelligence. It may be less stable than the original Linux version.
---

Linux Show Player, LiSP for short, is a free cue player, primarily intended for sound-playback during stage productions.
The ultimate goal is to provide a complete playback software for musical plays, theatre shows, and similar.

This repository is a macOS-focused fork of [FrancescoCeruti/linux-show-player](https://github.com/FrancescoCeruti/linux-show-player).
For upstream bugs, requests, and discussion, use the upstream
[issues](https://github.com/FrancescoCeruti/linux-show-player/issues),
[discussions](https://github.com/FrancescoCeruti/linux-show-player/discussions), or
[gitter/matrix](https://gitter.im/linux-show-player/linux-show-player) chat.

Upstream Linux Show Player is developed and tested for **GNU/Linux**. This fork adds an experimental macOS app bundle build.

---

## 🧑‍💻 Installation

Full instructions (including Linux/Flatpak/source builds) are in the upstream
<a href="https://linux-show-player-users.readthedocs.io/en/latest/installation.html">user manual</a>.

### 🍎 macOS (this fork)

Prebuilt macOS bundles are published manually on this fork’s
[Releases](https://github.com/ffishbreath/lisp-macos/releases) page, usually
after an upstream Linux Show Player release. Download the `LiSP-*-macos-*.zip`
asset for your Mac (`x86_64` for Intel, `arm64` for Apple Silicon), unzip it,
then open `LiSP.app`.

Development/CI builds are also available as
[GitHub Actions](https://github.com/ffishbreath/lisp-macos/actions/workflows/build-macos.yml)
artifacts.

These builds include an embedded GStreamer framework and ad-hoc code signing.
They are not notarized.

To build locally:

```shell
poetry install --with packaging
./scripts/macos/build-app.sh
open build/macos/dist/LiSP.app
```

See [scripts/macos/README.md](scripts/macos/README.md) for prerequisites and details.

### 📦 Flatpak (upstream Linux)

<a href='https://flathub.org/apps/org.linuxshowplayer.LinuxShowPlayer'>
    <img width='180' alt='Get it on Flathub' src='https://flathub.org/api/badge?locale=en'/>
</a>

Or you can get the latest upstream **development** builds here:
 * [Master](https://github.com/FrancescoCeruti/linux-show-player/releases/tag/ci-master) - Generally stable
 * [Development](https://github.com/FrancescoCeruti/linux-show-player/releases/tag/ci-develop) - Preview features, might be unstable and untested

### 🐧 From your distribution repository (upstream Linux)

For some GNU/Linux distributions you can install a native package.<br>
Keeping in mind that it might not be the latest version, you can find a list on [repology.org](https://repology.org/metapackage/linux-show-player).

---

## 📖 Usage

The user manual can be [viewed online](http://linux-show-player-users.readthedocs.io/en/latest/index.html)

### ⌨️ Command line:

```
usage: linux-show-player [-h] [-f [FILE]] [-l {debug,info,warning}]
                         [--locale LOCALE]

Cue player for stage productions.

optional arguments:
  -h, --help            show this help message and exit
  -f [FILE], --file [FILE]
                        Session file to open
  -l {debug,info,warning}, --log {debug,info,warning}
                        Change output verbosity. default: warning
  --locale LOCALE       Force specified locale/language
```
