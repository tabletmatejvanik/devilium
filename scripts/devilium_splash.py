#!/usr/bin/env python3
"""
devilium_splash.py — Compact Discord-style (#000000 + #AF0000) startup splash for Devilium.
"""
from __future__ import annotations

import os
import random
import sys
import time
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QRectF
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen, QPixmap, QRadialGradient
from PySide6.QtWidgets import QApplication, QWidget

DEVILIUM_ROOT = Path(os.environ.get("DEVILIUM_ROOT", str(Path.home() / "devilium")))
ICON_PATH = DEVILIUM_ROOT / "assets/devilium_icon_source.png"
QUOTES = [
    "DIRTY FLASH. DIRTY LIFE.",
    "HAPPY NEW FEAR.",
    "ARMING TOR CIRCUIT...",
    "SUMMONING DEVILIUM...",
    "BLOCKING TRACKERS...",
]


class DiscordSplash(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Devilium")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.SplashScreen
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(340, 380)
        self.start_t = time.monotonic()
        self.duration = 2.6
        self.quote = random.choice(QUOTES)
        self.icon = (
            QPixmap(str(ICON_PATH)).scaled(
                104, 104, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
            )
            if ICON_PATH.exists()
            else QPixmap()
        )
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(16)

    def _tick(self) -> None:
        if time.monotonic() - self.start_t >= self.duration:
            QApplication.quit()
            return
        self.update()

    def paintEvent(self, _event) -> None:
        elapsed = time.monotonic() - self.start_t
        t = min(1.0, elapsed / self.duration)
        fade_in = min(1.0, elapsed / 0.2)
        fade_out = 1.0 if t < 0.82 else max(0.0, 1.0 - (t - 0.82) / 0.18)

        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setOpacity(fade_in * fade_out)

        card = QRectF(8, 8, self.width() - 16, self.height() - 16)
        p.setBrush(QColor(0, 0, 0, 244))
        p.setPen(QPen(QColor("#AF0000"), 2.0))
        p.drawRoundedRect(card, 22, 22)

        cx, cy = self.width() / 2.0, 142.0
        glow = QRadialGradient(cx, cy, 105)
        glow.setColorAt(0.0, QColor(175, 0, 0, 95))
        glow.setColorAt(1.0, QColor(0, 0, 0, 0))
        p.setBrush(glow)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QRectF(cx - 105, cy - 105, 210, 210))

        # Rotating #AF0000 arc ring
        angle = (elapsed * 300.0) % 360.0
        ring = QRectF(cx - 64, cy - 64, 128, 128)
        p.setBrush(Qt.BrushStyle.NoBrush)
        pen = QPen(QColor("#AF0000"), 3.5)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.drawArc(ring, int(-angle * 16), 120 * 16)
        p.drawArc(ring, int((-angle + 180) * 16), 120 * 16)

        if not self.icon.isNull():
            p.drawPixmap(int(cx - 52), int(cy - 52), self.icon)

        p.setFont(QFont("Inter", 26, QFont.Weight.Black))
        p.setPen(QColor("#AF0000"))
        p.drawText(QRectF(16, 228, self.width() - 32, 42), Qt.AlignmentFlag.AlignCenter, "DEVILIUM")

        status = "STARTING TOR CIRCUIT..." if t < 0.55 else "READY — LAUNCHING..."
        p.setFont(QFont("JetBrains Mono", 9, QFont.Weight.Bold))
        p.setPen(QColor(240, 225, 225, 225))
        p.drawText(QRectF(16, 272, self.width() - 32, 24), Qt.AlignmentFlag.AlignCenter, status)

        p.setFont(QFont("Inter", 9, QFont.Weight.DemiBold))
        p.setPen(QColor(175, 110, 110, 220))
        p.drawText(QRectF(16, 300, self.width() - 32, 22), Qt.AlignmentFlag.AlignCenter, self.quote)

        # Progress bar
        bar_rect = QRectF(44, 336, self.width() - 88, 4)
        p.setBrush(QColor(40, 10, 10))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(bar_rect, 2, 2)
        fw = max(6.0, bar_rect.width() * min(1.0, t / 0.85))
        grad = QLinearGradient(bar_rect.left(), 0, bar_rect.right(), 0)
        grad.setColorAt(0.0, QColor("#AF0000"))
        grad.setColorAt(1.0, QColor("#ff2626"))
        p.setBrush(grad)
        p.drawRoundedRect(QRectF(bar_rect.left(), bar_rect.top(), fw, 4), 2, 2)


def main() -> int:
    os.environ.setdefault("QT_QPA_PLATFORM", "wayland;xcb")
    app = QApplication(sys.argv)
    w = DiscordSplash()
    screen = app.primaryScreen()
    if screen:
        g = screen.geometry()
        w.move(g.center().x() - w.width() // 2, g.center().y() - w.height() // 2)
    w.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
