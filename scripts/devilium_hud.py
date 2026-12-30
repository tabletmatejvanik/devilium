#!/usr/bin/env python3
"""
devilium_hud.py — 10 Hz live fullscreen build HUD for Devilium on HDMI-A-3 (PySide6).
"""
from __future__ import annotations

import os
import random
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QVBoxLayout, QHBoxLayout, QWidget, QFrame

OUT_DIR = Path("/home/mates/devilium/workspace/src/out/Release")
SISO_BIN = Path("/home/mates/devilium/workspace/src/brave/vendor/depot_tools/siso")
ICON_PATH = Path("/home/mates/devilium/assets/devilium_icon_source.png")
TOTAL_BASELINE = 81933  # Initial total actions from clean Release graph

QUOTES = [
    "Dirty flash. Dirty life.",
    "No wipe, no mercy — boot anyway.",
    "Unlock the bootloader. Unlock the mind.",
    "Senpai noticed your trackers and killed them all.",
    "Three hops through Tor, zero fucks given.",
    "May your kernels compile clean and your builds stay dirty.",
    "Glass UI, demon core, anime soul.",
    "Your ISP sees nothing. The devil sees everything.",
    "Born in fastboot, raised on ramen and segfaults.",
    "One browser to route them all — .onion included.",
    "No telemetry. No apologies. No brakes.",
]

SISO_RE = re.compile(r"\[(\d+)/(\d+)\s+\(remaining:\s*(\d+)\)\]")


def read_mem() -> tuple[float, float]:
    info = {}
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
        with open("/proc/loadavg", encoding="utf-8") as f:
            return f.read().split()[0]
    except Exception:
        return "?"


def read_disk_free_gb() -> float:
    return shutil.disk_usage("/home").free / (1024 ** 3)


def poll_siso_once() -> tuple[bool, int, int, str]:
    try:
        res = subprocess.run(
            [str(SISO_BIN), "ps", "-C", str(OUT_DIR)],
            capture_output=True,
            text=True,
            timeout=2,
        )
        text = res.stdout or ""
    except Exception:
        return False, 0, 0, "waiting for siso..."

    m = SISO_RE.search(text)
    if not m:
        return False, 0, 0, "idle / finishing"
    done_run = int(m.group(1))
    total_run = int(m.group(2))
    remaining = int(m.group(3))
    done_global = max(0, TOTAL_BASELINE - remaining)

    active = ""
    for line in text.splitlines():
        s = line.strip()
        if any(k in s for k in ("CXX ", "RUST ", "ACTION ", "LINK ", "STAMP ")):
            active = s
            break
    if len(active) > 105:
        active = active[:102] + "..."
    return True, done_global, remaining, active or f"run {done_run}/{total_run}"


class NeonBar(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.pct = 0.0
        self.phase = 0.0
        self.setMinimumHeight(44)
        self.setMaximumHeight(44)

    def set_value(self, pct: float, phase: float) -> None:
        self.pct = max(0.0, min(100.0, pct))
        self.phase = phase
        self.update()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = self.rect().adjusted(2, 2, -2, -2)

        p.setBrush(QColor(18, 18, 30, 220))
        p.setPen(QPen(QColor(255, 255, 255, 36), 2))
        p.drawRoundedRect(r, 20, 20)

        fill_w = int(r.width() * (self.pct / 100.0))
        if fill_w > 8:
            fr = r.adjusted(3, 3, -3, -3)
            fr.setWidth(max(12, fill_w - 6))
            grad = QLinearGradient(fr.left(), 0, fr.right(), 0)
            s = (self.phase % 1.0)
            grad.setColorAt(0.0, QColor("#FF1E3C"))
            grad.setColorAt(max(0.05, min(0.95, s)), QColor("#FF66AA"))
            grad.setColorAt(1.0, QColor("#B026FF"))
            p.setBrush(grad)
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(fr, 16, 16)


class DeviliumHUD(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("DEVILIUM_BUILD_HUD")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.quote_idx = random.randrange(len(QUOTES))
        self.tick_count = 0
        self.display_pct = 0.0
        self.lock = threading.Lock()
        self.state = (True, 0, TOTAL_BASELINE, "connecting to siso...")
        self.stop_evt = threading.Event()

        self.setStyleSheet("""
            QWidget#root {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #07070b, stop:0.5 #100b18, stop:1 #160718
                );
            }
            QFrame#card {
                background: rgba(18, 18, 30, 175);
                border: 2px solid rgba(255, 30, 60, 120);
                border-radius: 36px;
            }
            QLabel { color: #f2f2f7; background: transparent; border: none; }
        """)
        self.setObjectName("root")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(72, 64, 72, 64)
        outer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setObjectName("card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(72, 56, 72, 56)
        lay.setSpacing(22)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        head = QHBoxLayout()
        head.setSpacing(28)
        head.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon_lbl = QLabel()
        if ICON_PATH.exists():
            pm = QPixmap(str(ICON_PATH)).scaled(
                118, 118, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
            )
            icon_lbl.setPixmap(pm)
        head.addWidget(icon_lbl)

        title_col = QVBoxLayout()
        title_col.setSpacing(4)
        title = QLabel("DEVILIUM")
        title.setFont(QFont("Inter", 64, QFont.Weight.Black))
        title.setStyleSheet("color: #ff2b4a; letter-spacing: 8px;")
        sub = QLabel("CHROMIUM 160 · BRAVE SHIELDS · TOR AUTO-.ONION · 10 Hz HUD")
        sub.setFont(QFont("JetBrains Mono", 14, QFont.Weight.DemiBold))
        sub.setStyleSheet("color: #b08cff; letter-spacing: 2px;")
        title_col.addWidget(title)
        title_col.addWidget(sub)
        head.addLayout(title_col)
        lay.addLayout(head)

        self.pct_lbl = QLabel("0.00%")
        self.pct_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pct_lbl.setFont(QFont("JetBrains Mono", 136, QFont.Weight.Black))
        self.pct_lbl.setStyleSheet("color: #ffffff;")
        lay.addWidget(self.pct_lbl)

        self.bar = NeonBar()
        self.bar.setMinimumWidth(1150)
        lay.addWidget(self.bar)

        self.count_lbl = QLabel("HOTOVO: —  |  ZBÝVÁ: —  |  CELKEM: 81 933")
        self.count_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.count_lbl.setFont(QFont("JetBrains Mono", 28, QFont.Weight.Bold))
        self.count_lbl.setStyleSheet("color: #ffd1d9;")
        lay.addWidget(self.count_lbl)

        self.sys_lbl = QLabel("RAM: —  ·  LOAD: —  ·  NVMe FREE: —")
        self.sys_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sys_lbl.setFont(QFont("JetBrains Mono", 21, QFont.Weight.Medium))
        self.sys_lbl.setStyleSheet("color: #9da0bd;")
        lay.addWidget(self.sys_lbl)

        self.active_lbl = QLabel("Siso running...")
        self.active_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.active_lbl.setFont(QFont("JetBrains Mono", 14))
        self.active_lbl.setStyleSheet("color: #d68cff;")
        lay.addWidget(self.active_lbl)

        self.quote_lbl = QLabel(f"“{QUOTES[self.quote_idx]}”")
        self.quote_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.quote_lbl.setFont(QFont("Inter", 24, QFont.Weight.Bold))
        self.quote_lbl.setStyleSheet("color: #ff4765; margin-top: 12px;")
        lay.addWidget(self.quote_lbl)

        outer.addWidget(card)

        self.poller = threading.Thread(target=self._poll_loop, daemon=True)
        self.poller.start()

        # True 10 Hz UI refresh (100 ms)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_10hz)
        self.timer.start(100)

    def _poll_loop(self) -> None:
        while not self.stop_evt.is_set():
            st = poll_siso_once()
            with self.lock:
                self.state = st
            self.stop_evt.wait(0.25)  # 4 Hz background siso poll (light on CPU)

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
            running, done, rem, active = self.state

        if running:
            total = max(TOTAL_BASELINE, done + rem)
            target_pct = (done / total) * 100.0
            if self.display_pct == 0.0:
                self.display_pct = target_pct
            else:
                self.display_pct += (target_pct - self.display_pct) * 0.35
            self.pct_lbl.setText(f"{self.display_pct:0.2f}%")
            self.bar.set_value(self.display_pct, self.tick_count * 0.04)
            self.count_lbl.setText(
                f"HOTOVO: {done:,}   |   ZBÝVÁ: {rem:,}   |   CELKEM: {total:,}".replace(",", " ")
            )
            self.active_lbl.setText(active)
        else:
            self.pct_lbl.setText("DONE / IDLE")
            self.bar.set_value(100.0 if (OUT_DIR / "brave").exists() else 0.0, self.tick_count * 0.04)
            self.count_lbl.setText("Siso není aktivní (build skončil nebo čeká)")
            self.active_lbl.setText(active)

        used, tot = read_mem()
        self.sys_lbl.setText(
            f"RAM: {used:0.1f} / {tot:0.0f} GiB   ·   LOAD: {read_load()}   ·   NVMe FREE: {read_disk_free_gb():0.0f} GB"
        )
        if self.tick_count % 100 == 0:  # Rotate quote every 10s
            self.quote_idx = (self.quote_idx + 1) % len(QUOTES)
            self.quote_lbl.setText(f"“{QUOTES[self.quote_idx]}”")


def main() -> int:
    os.environ.setdefault("QT_QPA_PLATFORM", "wayland;xcb")
    app = QApplication(sys.argv)
    hud = DeviliumHUD()
    hud.setGeometry(5120, 0, 1920, 1080)
    hud.showFullScreen()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
