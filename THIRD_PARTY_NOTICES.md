# Third-Party Notices & Licensing

Devilium Browser is a derivative work built on top of open-source projects. Each component remains under its original license:

## 1. Devilium Original Files
- **Scope:** `assets/cavehouse.html`, `assets/hidden.html`, `assets/devilium-guardian/`, `assets/devilium-neon-theme/`, `assets/devilium_ntp.html`, `scripts/`, `quotes/`, `packaging/`
- **License:** Mozilla Public License Version 2.0 (`MPL-2.0`) — see [`LICENSE`](LICENSE)
- **Copyright:** Copyright (c) 2026 Matěj Vaník

## 2. Brave Browser (`brave-core`)
- **Version:** `1.104.36`
- **Upstream Source:** https://github.com/brave/brave-core
- **License:** Mozilla Public License Version 2.0 (`MPL-2.0`) — see [`LICENSE`](LICENSE)
- **Modifications:** All text modifications made by Devilium are published in [`patches/devilium-brave.patch`](patches/devilium-brave.patch) (per MPL-2.0 Section 3.2). Original copyright notices in modified files are preserved.

## 3. Chromium
- **Version:** `160.0.8195.60` (commit `c63758ea99`)
- **Upstream Source:** https://chromium.googlesource.com/chromium/src.git
- **License:** BSD-3-Clause — see [`LICENSE.chromium`](LICENSE.chromium)
- **Modifications:** Modified upstream Chromium files are published in [`patches/chromium-overrides/`](patches/chromium-overrides/) with their original Chromium copyright headers intact.

## 4. `@brave/nala`
- **License:** Mozilla Public License Version 2.0 (`MPL-2.0`)
- **Upstream Source:** https://github.com/brave/leo
- **Modifications:** Selected Brave lion brand icons (`brave-icon-*.svg`, `social-brave-*.svg`, `brave-search-big-color.svg`, `social-leo-favicon-fullheight-color.svg`, `ic_brave_icon_*.xml`, `leo_brave_icon_*.icon`) are replaced in Devilium builds with monocolored demon vector icons.

## 5. uBlock Origin Lite (`uBOLite`) — Bundled in Release Binaries Only
- **Version bundled in Linux releases:** `2026.1228.1533`
- **Upstream Source:** https://github.com/uBlockOrigin/uBOL-home
- **License:** GNU General Public License v3.0 (`GPL-3.0`) — https://www.gnu.org/licenses/gpl-3.0.html
- **Note:** `uBOLite` source code is NOT vendored in this git repository; unmodified upstream release assets are loaded via `--load-extension` in the packaged AppImage/`.deb` releases.

## 6. Tor (External Recommended Dependency)
- **Upstream Source:** https://www.torproject.org/
- **License:** BSD-3-Clause
- **Note:** Tor is NOT bundled in Devilium releases; the launcher invokes a system-installed `tor` binary if present.

## Trademark & Non-Affiliation Notice
Devilium is an independent community fork. It is **not** affiliated with, sponsored by, or endorsed by **Brave Software, Inc.**, **Google LLC / The Chromium Project**, **Mozilla Foundation**, or **The Tor Project**.
"Brave" is a trademark of Brave Software, Inc. "Chrome" and "Chromium" are trademarks of Google LLC.
