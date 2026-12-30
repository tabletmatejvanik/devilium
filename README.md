# Devilium Browser

> **Dirty flash. Dirty life.** — Real Chromium `160.0.8195.60` / Brave-core `1.104.36` fork in OLED black (`#000000`) + blood crimson (`#AF0000`) True Glass.

## Features
- **True Glass `#000000` + `#AF0000` UI** — browser chrome, dialogs, bubbles, prominent buttons (`MdTextButton`), Nala palette, WebUI CSS, error/SSL interstitials, and custom Devil NTP wallpaper.
- **Monocolored `#AF0000` demon icons** — NTP, `Nová karta` tab favicon, Brave Shields toolbar button & panel.
- **Built-in Adblock** — Brave Shields (`adblock-rust`) + optional `uBOLite` bundle.
- **Quick JavaScript `ON / OFF` toggle** — right under the Shields toggle in the Shields panel.
- **Automatic `.onion` Tor routing** — PAC rules + unlocked `OnionLocationNavigationThrottle`, `OnionDomainThrottle`, and `IsOnionAllowed()`.
- **Privacy hardening** — WebRTC IP leak protection (`--force-webrtc-ip-handling-policy --webrtc-ip-handling-policy=disable_non_proxied_udp`), `Sec-CH-UA` / `navigator.userAgentData` reporting `Devilium`, `navigator.brave.isBrave()` returning `false`, Brave Sidebar disabled by default (`kShowNever`).
- **Custom Internal Schemes**
  - `devilium://` & `about://devilium` — internal browser pages.
  - `devil://cavehouse` — secret local vault for notes, links, `.onion` addresses, and files/images (`localStorage` + `IndexedDB`, optional AES-GCM password lock, JSON export/import).
  - `devil://hidden` — opens a real Incognito window with a stealth secondary address bar (`ONION / TOR`, `URL`, `INTERNAL`, `SEARCH` via DuckDuckGo / Startpage / Mojeek / Ahmia).
  - `devil://demon` — **Hodný démon** website time limiter (`devilium-guardian`, hidden from `devilium://extensions` and toolbar): when time runs out, a haloed devil runs in from the side with a flamethrower and burns the tab to ash.
- **150 Rotating Quotes + Seasonal Events** (*Demonween*, *Merry Chrisit*, *Happy New Fear*, *April Fools*, *Friday 13th*).
- **Discord-style compact startup splash** (`340×380`, `#000000` + `#AF0000`).

## Downloads (Releases)
- **Linux `x86_64` AppImage**: `Devilium-1.1.0-x86_64.AppImage` (`chmod +x` and run; recommends `tor` + `python3`).
- **Linux `amd64` `.deb`**: `devilium_1.1.0_amd64.deb` (`sudo apt install ./devilium_1.1.0_amd64.deb`).
- **Android `arm64` `.apk` / `.aab`**: buildable via `scripts/build_android.sh` (cross-compile from Linux).
- **Windows `.exe` (Portable & Installer)**: build on Windows with Chromium/Brave `target_os="win"` + MSVC/WinSDK, then package with `packaging/devilium_installer.nsi` (NSIS).

## Known Limitations (`v1.0.0` / `v1.1.0`)
- **`devil://cavehouse` & `devil://hidden` (formerly `demon://`) local path:** In `v1.0.0` and `v1.1.0` binaries, these two pages still resolve to a local `file:///.../devilium/assets/{cavehouse,hidden}.html` path rather than an internal `chrome-extension://` or WebUI origin. On systems without those files at that path, open `assets/cavehouse.html` or `assets/hidden.html` directly from the installation directory (`/opt/devilium/assets/` in `.deb` / AppImage). Full migration to a portable internal/extension origin is planned for the next release.
- **`devil://demon` (`devilium-guardian`)** already uses a deterministic bundled extension origin (`obookehabfnifmbgpacebnmbkfnojbin`) and is hidden from `devilium://extensions`.

## Credits & Licenses
Devilium Browser is a fork / derivative build based on:
- **`brave-core` (`1.104.36`)** — [Mozilla Public License 2.0 (`MPL-2.0`)](LICENSE). All Brave-core text modifications are published in [`patches/devilium-brave.patch`](patches/devilium-brave.patch) per MPL-2.0 Section 3.2.
- **Chromium (`160.0.8195.60`, `c63758ea99`)** — [BSD-style license (`BSD-3-Clause`)](LICENSE.chromium). Modified upstream files with intact copyright headers are published in [`patches/chromium-overrides/`](patches/chromium-overrides/).
- **Devilium original code & assets** (`assets/`, `scripts/`, `quotes/`, `packaging/`) — [`MPL-2.0`](LICENSE), Copyright © 2026 Matěj Vaník.
- **Bundled release-only extension `uBOLite`** (`2026.1228.1533`) — `GPL-3.0` (https://github.com/uBlockOrigin/uBOL-home). Not vendored in this repository; loaded unmodified in binary releases.
- **Tor** (external recommended dependency, not bundled) — `BSD-3-Clause` (https://www.torproject.org/).
- Full attribution details: [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

### Trademarks
Third-party names, logos, and trademarks — including **Brave** (Brave Software, Inc.), **Chrome** / **Chromium** (Google LLC), **Mozilla**, and **Tor** (The Tor Project) — are the property of their respective owners and are **not** owned by Devilium. Devilium is an independent project and is not affiliated with or endorsed by any of those organizations.

### Reproducible Source Build vs. Locally Packaged Binaries
- **Reproducible source build:** Starts from the pinned upstream versions (`chromium/src` `160.0.8195.60` + `brave/brave-core` `1.104.36`), applies `patches/devilium-brave.patch` and `patches/chromium-overrides/`, runs `scripts/apply_branding.py`, and compiles with the scripts in `scripts/`.
- **Locally packaged binary releases (`AppImage`, `.deb`, `.apk`/`.aab`, NSIS `.exe`):** Convenience packages built locally from the compiled output directory plus `assets/` and `scripts/` (and, on Linux, unmodified `uBOLite` release assets). They are **not** hermetic/bit-for-bit reproducible builds without matching upstream toolchains, host environment, and signing keys.

## Repository Layout
- `assets/` — `cavehouse.html`, `hidden.html`, `devilium-guardian/` (built-in Guardian module), `devilium-neon-theme/`, icon, wallpaper, NTP HTML.
- `scripts/` — branding, Linux/Android build helpers, startup splash, HDMI multi-build HUD.
- `quotes/` — 150 rotating quotes + seasonal event config.
- `patches/` — `devilium-brave.patch` and `chromium-overrides/`.
- `packaging/` — Windows NSIS installer script (`devilium_installer.nsi`).
