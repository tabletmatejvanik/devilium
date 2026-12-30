# Devilium Browser

> **Dirty flash. Dirty life.** — Real Chromium `160.0.8195.60` / Brave-core `1.104.36` fork in OLED black (`#000000`) + blood crimson (`#AF0000`) True Glass.

## Features
- **True Glass `#000000` + `#AF0000` UI** — browser chrome, dialogs, bubbles, prominent buttons (`MdTextButton`), Nala palette, WebUI CSS, error/SSL interstitials, and custom Devil NTP wallpaper.
- **Built-in Adblock** — Brave Shields (`adblock-rust`) + optional `uBOLite` bundle.
- **Automatic `.onion` Tor routing** — PAC rules + unlocked `OnionLocationNavigationThrottle`, `OnionDomainThrottle`, and `IsOnionAllowed()`.
- **Custom Internal Schemes**
  - `devilium://` & `about://devilium` — internal browser pages.
  - `demon://cavehouse` — secret local vault for notes, links, `.onion` addresses, and files/images (`localStorage` + `IndexedDB`, optional AES-GCM password lock, JSON export/import).
  - `demon://hidden` — opens a real Incognito window with a stealth secondary address bar (`ONION / TOR`, `URL`, `INTERNAL`, `SEARCH` via DuckDuckGo / Startpage / Mojeek / Ahmia).
  - `demon://demon` — **Hodný démon** website time limiter extension (`devilium-guardian`): when time runs out, a haloed devil runs in from the side with a flamethrower and burns the tab to ash.
- **150 Rotating Quotes + Seasonal Events** (*Demonween*, *Merry Chrisit*, *Happy New Fear*, *April Fools*, *Friday 13th*).
- **Discord-style compact startup splash** (`340×380`, `#000000` + `#AF0000`).

## Downloads (Releases)
- **Linux `x86_64` AppImage**: `Devilium-1.0.0-x86_64.AppImage` (`chmod +x` and run; recommends `tor` + `python3`).
- **Linux `amd64` `.deb`**: `devilium_1.0.0_amd64.deb` (`sudo apt install ./devilium_1.0.0_amd64.deb`).
- **Android `arm64` `.apk`**: buildable via `scripts/build_android.sh` (cross-compile from Linux).
- **Windows `.exe` (Portable & Installer)**: build on Windows with Chromium/Brave `target_os="win"` + MSVC/WinSDK, then package with `packaging/devilium_installer.nsi` (NSIS).

## Note on `demon://cavehouse` & `demon://hidden` paths
In v1.0.0 binaries, `demon://demon` works portably on any Linux system via the bundled extension ID `obookehabfnifmbgpacebnmbkfnojbin`. `demon://cavehouse` and `demon://hidden` currently reference `file:///home/mates/devilium/assets/{cavehouse,hidden}.html` — on other machines, open `assets/cavehouse.html` or `assets/hidden.html` from `/opt/devilium/assets/` (to be converted to a bundled `chrome-extension://` origin in v1.1.0).

## Repository Layout
- `assets/` — `cavehouse.html`, `hidden.html`, `devilium-guardian/` (MV3 extension), `devilium-neon-theme/`, icon, wallpaper, NTP HTML.
- `scripts/` — branding, Linux/Android build helpers, startup splash, HDMI build monitor HUD.
- `quotes/` — 150 rotating quotes + seasonal event config.
- `patches/` — `devilium-brave.patch` (against `brave-core 1.104.36`) and `chromium-overrides/` (against `Chromium 160.0.8195.60`).
- `packaging/` — Windows NSIS installer script (`devilium_installer.nsi`).
