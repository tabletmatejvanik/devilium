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

## License & Source Code Availability
- **Devilium & Brave-core modifications:** [`MPL-2.0`](LICENSE) (upstream `brave/brave-core` `1.104.36` + [`patches/devilium-brave.patch`](patches/devilium-brave.patch)).
- **Chromium modifications:** [`BSD-3-Clause`](LICENSE.chromium) (upstream `chromium/src` `160.0.8195.60` `c63758ea99` + [`patches/chromium-overrides/`](patches/chromium-overrides/)).
- **Bundled `uBOLite` extension (in release binaries):** `GPL-3.0` (https://github.com/uBlockOrigin/uBOL-home).
- Full attribution and trademark/non-affiliation notices: [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
- Corresponding source code for the modifications in released binaries is published directly in this repository's `patches/`, `assets/`, and `scripts/` directories.

> **Note:** Devilium is an independent fork and is not affiliated with or endorsed by Brave Software, Inc., Google LLC / The Chromium Project, Mozilla Foundation, or The Tor Project.

## Repository Layout
- `assets/` — `cavehouse.html`, `hidden.html`, `devilium-guardian/` (built-in Guardian module), `devilium-neon-theme/`, icon, wallpaper, NTP HTML.
- `scripts/` — branding, Linux/Android build helpers, startup splash, HDMI multi-build HUD.
- `quotes/` — 150 rotating quotes + seasonal event config.
- `patches/` — `devilium-brave.patch` and `chromium-overrides/`.
- `packaging/` — Windows NSIS installer script (`devilium_installer.nsi`).
