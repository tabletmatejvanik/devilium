#!/usr/bin/env python3
"""
apply_branding.py — Rebrands a brave-core / chromium checkout into Devilium.

Usage:
    python3 apply_branding.py /path/to/brave-browser/src
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

DEVILIUM_ROOT = Path(__file__).resolve().parent.parent
ICON_SOURCE = DEVILIUM_ROOT / "assets" / "devilium_icon_source.png"
QUOTES_JSON = DEVILIUM_ROOT / "quotes" / "devilium_quotes.json"


def resize_and_save_icons(src_root: Path) -> int:
    try:
        from PIL import Image
    except ImportError:
        print("[Devilium] Pillow not installed; skipping icon resize.")
        return 0

    if not ICON_SOURCE.exists():
        print(f"[Devilium] Icon source missing: {ICON_SOURCE}")
        return 0

    base = Image.open(ICON_SOURCE).convert("RGBA")
    replaced = 0

    # Replace Brave Linux & general product logo PNGs preserving exact dimensions
    search_dirs = [
        src_root / "brave" / "app" / "theme" / "brave",
        src_root / "brave" / "app" / "theme" / "default_100_percent" / "brave",
        src_root / "brave" / "app" / "theme" / "default_200_percent" / "brave",
        src_root / "brave" / "android" / "java" / "res",
    ]
    targets = (
        "product_logo_",
        "app_icon",
        "ic_launcher",
        "brave_logo",
    )
    for d in search_dirs:
        if not d.exists():
            continue
        for png in d.rglob("*.png"):
            name = png.name.lower()
            if not any(name.startswith(t) for t in targets):
                continue
            try:
                with Image.open(png) as cur:
                    size = cur.size
                if size[0] < 8 or size[1] < 8:
                    continue
                resized = base.resize(size, Image.Resampling.LANCZOS)
                resized.save(png, "PNG")
                replaced += 1
            except Exception as exc:
                print(f"[Devilium] Skipping {png}: {exc}")

    print(f"[Devilium] Replaced {replaced} icon PNGs with Devilium devil icon.")
    return replaced


def patch_strings(src_root: Path) -> int:
    brave_app = src_root / "brave" / "app"
    if not brave_app.exists():
        print(f"[Devilium] {brave_app} not found yet (run npm run init first).")
        return 0

    replacements = [
        ("Brave Browser", "Devilium"),
        ("Brave Nightly", "Devilium"),
        ("Brave Beta", "Devilium"),
        ("Brave Dev", "Devilium"),
        ("Brave Shields", "Devilium Shields"),
        ("New Private Window with Tor", "New Dark Net Window (Tor)"),
        ("Private Window with Tor", "Dark Net Window (Tor)"),
        ("About Brave", "About Devilium"),
    ]
    patched = 0
    for ext in ("*.grd", "*.grdp"):
        for f in brave_app.rglob(ext):
            if "strings" not in f.name.lower() and "brave_generated" not in f.name.lower() and "chromium_strings" not in f.name.lower():
                continue
            try:
                orig = f.read_text(encoding="utf-8")
                updated = orig
                for old, new in replacements:
                    updated = updated.replace(old, new)
                if updated != orig:
                    f.write_text(updated, encoding="utf-8")
                    patched += 1
            except Exception as exc:
                print(f"[Devilium] Skipping {f}: {exc}")

    print(f"[Devilium] Patched {patched} string resource files.")
    return patched


def copy_quotes_asset(src_root: Path) -> None:
    if not QUOTES_JSON.exists():
        return
    data = json.loads(QUOTES_JSON.read_text(encoding="utf-8"))
    out_dir = src_root / "brave" / "components" / "brave_new_tab_ui" / "devilium"
    if (src_root / "brave" / "components" / "brave_new_tab_ui").exists():
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "devilium_quotes.json").write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"[Devilium] Installed quotes asset into {out_dir}")


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: apply_branding.py /path/to/brave-browser/src")
        return 1
    src_root = Path(sys.argv[1]).resolve()
    if not src_root.exists():
        print(f"[Devilium] Source root does not exist: {src_root}")
        return 1

    resize_and_save_icons(src_root)
    patch_strings(src_root)
    copy_quotes_asset(src_root)
    print("[Devilium] Branding pass finished.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
