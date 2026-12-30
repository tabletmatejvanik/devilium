#!/usr/bin/env python3
"""
devilium_hud.py — 10 Hz live multi-build fullscreen HUD for Devilium on HDMI-A-3 (#000000 + #AF0000).
"""
from __future__ import annotations

import json
import os
import random
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

DEVILIUM_ROOT = Path(os.environ.get("DEVILIUM_ROOT", str(Path.home() / "devilium")))
SRC_OUT = DEVILIUM_ROOT / "workspace/src/out"
SISO_BIN = DEVILIUM_ROOT / "workspace/src/brave/vendor/depot_tools/siso"
ICON_PATH = DEVILIUM_ROOT / "assets/devilium_icon_source.png"
QUOTES_PATH = DEVILIUM_ROOT / "quotes/devilium_quotes_150.json"
DIST_DIR = DEVILIUM_ROOT / "dist"

BUILDS = [
    ("LINUX x86_64", SRC_OUT / "Release", "brave"),
    ("ANDROID arm64 (APK + AAB)", SRC_OUT / "android_Release_arm64", "apks/ChromePublic.aab"),
]

SISO_RE = re.compile(r"\[(\d+)/(\d+)\s+\(remaining:\s*(\d+)\)\]")


def load_quotes() -> list[str]:
    try:
        data = json.loads(QUOTES_PATH.read_text(encoding="utf-8"))
        qs = data.get("quotes") or []
        if qs:
            return qs
    except Exception:
        pass
    return [
        "Dirty flash. Dirty life.",
        "Compiled on 10 cores, fueled by pure spite.",
        "Three hops through Tor, zero fucks given.",
        "OLED black so deep it absorbs complaints.",
    ]


QUOTES = load_quotes()


def read_mem() -> tuple[float, float]:
    info: dict[str, int] = {}
    with open("/proc/meminfo", encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 2:
                info[parts[0].rstrip(":")] = int(parts[1])
    total = info.get("MemTotal", 1) / (1024 * 1024)
    avail = info.get("MemAvailable", 0) / (1024 * 1024)
    return max(0.0, total - avail), total


def read_load() -> str:
    try:
        return Path("/proc/loadavg").read_text(encoding="utf-8").split()[0]
    except Exception:
        return "?"


def read_disk_free_gb() -> float:
    return shutil.disk_usage("/home").free / (1024 ** 3)


def poll_build(out_dir: Path, artifact: str) -> dict:
    done_art = (out_dir / artifact).exists()
    try:
        res = subprocess.run(
            [str(SISO_BIN), "ps", "-C", str(out_dir)],
            capture_output=True,
            text=True,
            timeout=2,
        )
        text = res.stdout or ""
    except Exception:
        text = ""

    m = SISO_RE.search(text)
    if m:
        done = int(m.group(1))
        total = max(1, int(m.group(2)))
        rem = int(m.group(3))
        active = ""
        for line in text.splitlines():
            s = line.strip()
            if any(k in s for k in ("CXX ", "CC ", "RUST ", "ACTION ", "LINK ", "ASM ", "STAMP ")):
                active = s
                break
        if len(active) > 96:
            active = active[:93] + "..."
        return {
            "status": "RUNNING",
            "done": done,
            "total": total,
            "rem": rem,
            "pct": (done / total) * 100.0,
            "active": active or f"{done}/{total}",
        }

    if done_art:
        sz_mb = (out_dir / artifact).stat().st_size / (1024 ** 2)
        return {
            "status": "DONE",
            "done": 1,
            "total": 1,
            "rem": 0,
            "pct": 100.0,
            "active": f"READY · {artifact} ({sz_mb:0.0f} MB)",
        }

    return {
        "status": "IDLE",
        "done": 0,
        "total": 1,
        "rem": 0,
        "pct": 0.0,
        "active": "Waiting / not started",
    }


class CrimsonBar(QWidget):
    def __init__(self, height: int = 34) -> None:
        super().__init__()
        self.pct = 0.0
        self.phase = 0.0
        self.setMinimumHeight(height)
        self.setMaximumHeight(height)

    def set_value(self, pct: float, phase: float) -> None:
        self.pct = max(0.0, min(100.0, pct))
        self.phase = phase
        self.update()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = self.rect().adjusted(1, 1, -1, -1)

        p.setBrush(QColor(14, 0, 0, 235))
        p.setPen(QPen(QColor(175, 0, 0, 145), 2))
        p.drawRoundedRect(r, r.height() // 2, r.height() // 2)

        fill_w = int(r.width() * (self.pct / 100.0))
        if fill_w > 10:
            fr = r.adjusted(3, 3, -3, -3)
            fr.setWidth(max(14, fill_w - 6))
            grad = QLinearGradient(fr.left(), 0, fr.right(), 0)
            s = self.phase % 1.0
            grad.setColorAt(0.0, QColor("#7A0000"))
            grad.setColorAt(max(0.08, min(0.92, s)), QColor("#FF2A2A"))
            grad.setColorAt(1.0, QColor("#AF0000"))
            p.setBrush(grad)
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(fr, fr.height() // 2, fr.height() // 2)


class BuildRow(QFrame):
    def __init__(self, name: str) -> None:
        super().__init__()
        self.setStyleSheet("""
            QFrame {
                background: rgba(12, 0, 0, 200);
                border: 1px solid rgba(175, 0, 0, 130);
                border-radius: 20px;
            }
            QLabel { color: #f8eeee; border: none; background: transparent; }
        """)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 18, 28, 18)
        lay.setSpacing(10)

        top = QHBoxLayout()
        self.name_lbl = QLabel(name)
        self.name_lbl.setFont(QFont("Inter", 20, QFont.Weight.Black))
        self.name_lbl.setStyleSheet("color: #ff4d4d; letter-spacing: 2px;")

        self.pct_lbl = QLabel("0.00%")
        self.pct_lbl.setFont(QFont("JetBrains Mono", 28, QFont.Weight.Black))
        self.pct_lbl.setStyleSheet("color: #ffffff;")

        top.addWidget(self.name_lbl)
        top.addStretch(1)
        top.addWidget(self.pct_lbl)
        lay.addLayout(top)

        self.bar = CrimsonBar(32)
        lay.addWidget(self.bar)

        bot = QHBoxLayout()
        self.cnt_lbl = QLabel("—")
        self.cnt_lbl.setFont(QFont("JetBrains Mono", 14, QFont.Weight.Bold))
        self.cnt_lbl.setStyleSheet("color: #ffd1d1;")

        self.act_lbl = QLabel("—")
        self.act_lbl.setFont(QFont("JetBrains Mono", 12))
        self.act_lbl.setStyleSheet("color: #c89e9e;")

        bot.addWidget(self.cnt_lbl)
        bot.addStretch(1)
        bot.addWidget(self.act_lbl)
        lay.addLayout(bot)


class DeviliumHUD(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("DEVILIUM_BUILD_HUD")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setObjectName("root")
        self.setStyleSheet("""
            QWidget#root { background: #000000; }
            QFrame#shell {
                background: rgba(8, 0, 0, 220);
                border: 2px solid #AF0000;
                border-radius: 32px;
            }
            QLabel { color: #f8eeee; background: transparent; border: none; }
        """)

        self.quote_idx = random.randrange(len(QUOTES))
        self.tick_count = 0
        self.smooth_pcts = [0.0 for _ in BUILDS]
        self.lock = threading.Lock()
        self.states = [
            {"status": "IDLE", "done": 0, "total": 1, "rem": 0, "pct": 0.0, "active": "connecting..."}
            for _ in BUILDS
        ]
        self.stop_evt = threading.Event()

        outer = QVBoxLayout(self)
        outer.setContentsMargins(64, 52, 64, 52)
        shell = QFrame()
        shell.setObjectName("shell")
        lay = QVBoxLayout(shell)
        lay.setContentsMargins(56, 44, 56, 40)
        lay.setSpacing(22)

        # Header
        head = QHBoxLayout()
        head.setSpacing(24)
        icon_lbl = QLabel()
        if ICON_PATH.exists():
            icon_lbl.setPixmap(
                QPixmap(str(ICON_PATH)).scaled(
                    96, 96, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
                )
            )
        head.addWidget(icon_lbl)
        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        t = QLabel("DEVILIUM BUILD MATRIX")
        t.setFont(QFont("Inter", 44, QFont.Weight.Black))
        t.setStyleSheet("color: #AF0000; letter-spacing: 6px;")
        s = QLabel("ALL BUILDS LIVE · 10 Hz HUD · #000000 + #AF0000 TRUE GLASS")
        s.setFont(QFont("JetBrains Mono", 13, QFont.Weight.Bold))
        s.setStyleSheet("color: #c89e9e; letter-spacing: 2px;")
        title_col.addWidget(t)
        title_col.addWidget(s)
        head.addLayout(title_col)
        head.addStretch(1)
        lay.addLayout(head)

        # Per-build cards
        self.rows: list[BuildRow] = []
        for name, _, _ in BUILDS:
            row = BuildRow(name)
            self.rows.append(row)
            lay.addWidget(row)

        # Package status strip
        pkgs = []
        if (DIST_DIR / "Devilium-1.0.0-x86_64.AppImage").exists():
            pkgs.append(f"AppImage ✓ ({(DIST_DIR / 'Devilium-1.0.0-x86_64.AppImage').stat().st_size // (1024*1024)} MB)")
        if (DIST_DIR / "devilium_1.0.0_amd64.deb").exists():
            pkgs.append(f".deb ✓ ({(DIST_DIR / 'devilium_1.0.0_amd64.deb').stat().st_size // (1024*1024)} MB)")
        pkgs.append("GitHub v1.0.0 LIVE")
        self.pkg_lbl = QLabel("   ·   ".join(pkgs))
        self.pkg_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pkg_lbl.setFont(QFont("JetBrains Mono", 16, QFont.Weight.Bold))
        self.pkg_lbl.setStyleSheet("color: #ff8a8a;")
        lay.addWidget(self.pkg_lbl)

        # System stats
        self.sys_lbl = QLabel("RAM: — · LOAD: — · NVMe FREE: —")
        self.sys_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sys_lbl.setFont(QFont("JetBrains Mono", 18, QFont.Weight.DemiBold))
        self.sys_lbl.setStyleSheet("color: #c89e9e;")
        lay.addWidget(self.sys_lbl)

        # Rotating quote
        self.quote_lbl = QLabel(f"“{QUOTES[self.quote_idx]}”")
        self.quote_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.quote_lbl.setFont(QFont("Inter", 20, QFont.Weight.Bold))
        self.quote_lbl.setStyleSheet("color: #df1a1a;")
        lay.addWidget(self.quote_lbl)

        outer.addWidget(shell)

        self.poller = threading.Thread(target=self._poll_loop, daemon=True)
        self.poller.start()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_10hz)
        self.timer.start(100)

    def _poll_loop(self) -> None:
        while not self.stop_evt.is_set():
            results = [poll_build(out_dir, art) for _, out_dir, art in BUILDS]
            with self.lock:
                self.states = results
            self.stop_evt.wait(0.25)

    def closeEvent(self, event) -> None:
        self.stop_evt.set()
        super().closeEvent(event)

    def keyPressEvent(self, event) -> None:
        if event.key() in (Qt.Key.Key_Escape, Qt.Key.Key_Q):
            self.stop_evt.set()
            QApplication.quit()

    def refresh_10hz(self) -> None:
        self.tick_count += 1
        with self.lock:
            states = [dict(x) for x in self.states]

        for i, st in enumerate(states):
            row = self.rows[i]
            target = st["pct"]
            if self.smooth_pcts[i] == 0.0:
                self.smooth_pcts[i] = target
            else:
                self.smooth_pcts[i] += (target - self.smooth_pcts[i]) * 0.35
            row.bar.set_value(self.smooth_pcts[i], self.tick_count * 0.045 + i * 0.3)

            if st["status"] == "RUNNING":
                row.pct_lbl.setText(f"{self.smooth_pcts[i]:0.2f}%")
                row.cnt_lbl.setText(
                    f"HOTOVO: {st['done']:,}  |  ZBÝVÁ: {st['rem']:,}  |  CELKEM: {st['total']:,}".replace(",", " ")
                )
            elif st["status"] == "DONE":
                row.pct_lbl.setText("DONE ✓")
                row.cnt_lbl.setText("BUILD HOTOVÝ")
            else:
                row.pct_lbl.setText("IDLE")
                row.cnt_lbl.setText("Čeká na spuštění")
            row.act_lbl.setText(st["active"])

        used, tot = read_mem()
        self.sys_lbl.setText(
            f"RAM: {used:0.1f} / {tot:0.0f} GiB   ·   LOAD: {read_load()}   ·   NVMe FREE: {read_disk_free_gb():0.0f} GB"
        )
        if self.tick_count % 100 == 0:
            self.quote_idx = (self.quote_idx + 1) % len(QUOTES)
            self.quote_lbl.setText(f"“{QUOTES[self.quote_idx]}”")


def main() -> int:
    os.environ.setdefault("QT_QPA_PLATFORM", "wayland;xcb")
    app = QApplication(sys.argv)
    hud = DeviliumHUD()
    target_screen = None
    for sc in app.screens():
        if "HDMI" in sc.name().upper():
            target_screen = sc
            break
    if target_screen is not None:
        g = target_screen.geometry()
        hud.setGeometry(g)
        hud.show()
        if hud.windowHandle():
            hud.windowHandle().setScreen(target_screen)
        hud.showFullScreen()
    else:
        hud.setGeometry(5120, 0, 1920, 1080)
        hud.showFullScreen()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
