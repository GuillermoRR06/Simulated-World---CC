"""Prueba gráfica sin pantalla de las fuentes de INSTINCT."""

import os
import warnings

from PySide6.QtGui import QFontInfo, QRawFont
from PySide6.QtWidgets import QApplication, QLabel, QPlainTextEdit, QWidget

from ui.theme import apply_theme


def test_theme_fonts():
    # El modo offscreen es exclusivo de la prueba; ui.app conserva su modo normal.
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        apply_theme(app)

    window = QWidget()
    cases = (
        (QLabel("INSTINCT", window), "gameTitleLabel", "Cormorant Garamond", True),
        (QLabel("Tick: 0", window), "tickLabel", "Noto Sans Mono", True),
        (QLabel("Estado: PREPARATION", window), "stateLabel", "Inter", False),
        (QPlainTextEdit(window), "", "Noto Sans Mono", False),
        (QLabel("Preparación", window), "", "Inter", False),
    )

    for widget, name, family, bold in cases:
        widget.setObjectName(name)
        widget.ensurePolished()
        info = QFontInfo(widget.font())
        assert info.family() == family, (name, info.family(), family)
        assert info.bold() == bold, (name, info.bold(), bold)
        raw_font = QRawFont.fromFont(widget.font())
        assert raw_font.isValid()
        assert raw_font.familyName() == family
        assert all(raw_font.supportsCharacter(ord(ch)) for ch in "áéíóúñüÁÑ0123"), family

    window.close()
    print("Fuentes del tema verificadas correctamente.")


if __name__ == "__main__":
    test_theme_fonts()
