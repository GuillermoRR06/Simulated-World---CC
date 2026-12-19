from pathlib import Path
import warnings

from PySide6.QtGui import QColor, QPalette, QFontDatabase, QFont
from PySide6.QtWidgets import QApplication


_FONT_FILES = (
    "Inter-Regular.ttf",
    "Inter-Bold.ttf",
    "CormorantGaramond-Bold.ttf",
    "NotoSansMono-Regular.ttf",
    "NotoSansMono-Bold.ttf",
)


def _load_fonts() -> None:
    """Registra las fuentes incluidas con el proyecto."""
    fonts_dir = Path(__file__).resolve().parents[1] / "assets" / "fonts"

    for filename in _FONT_FILES:
        font_path = fonts_dir / filename
        font_id = QFontDatabase.addApplicationFont(str(font_path))

        if font_id == -1:
            warnings.warn(
                f"No se pudo cargar la fuente: {font_path}",
                RuntimeWarning,
                stacklevel=2,
            )


def apply_theme(app: QApplication) -> None:
    """Aplica el tema de la interfaz después de crear QApplication."""
    _load_fonts()

    app.setStyle("Fusion")
    app.setFont(QFont("Inter", 10))

    palette = QPalette()
    role = QPalette.ColorRole

    colors = {
        role.Window: "#101820",
        role.WindowText: "#EEE8D5",
        role.Base: "#101D27",
        role.AlternateBase: "#1C2B36",
        role.Text: "#EEE8D5",
        role.Button: "#283E4C",
        role.ButtonText: "#EEE8D5",
        role.Highlight: "#355D4A",
        role.HighlightedText: "#FFFFFF",
        role.ToolTipBase: "#263A47",
        role.ToolTipText: "#EEE8D5",
        role.Light: "#506572",
        role.Midlight: "#3B515F",
        role.Mid: "#243744",
        role.Dark: "#0C141B",
        role.Shadow: "#080E13",
    }

    for color_role, color in colors.items():
        palette.setColor(color_role, QColor(color))

    disabled = QPalette.ColorGroup.Disabled

    for color_role in (role.WindowText, role.Text, role.ButtonText):
        palette.setColor(disabled, color_role, QColor("#83939F"))

    palette.setColor(disabled, role.Highlight, QColor("#293B46"))
    palette.setColor(disabled, role.HighlightedText, QColor("#A9B8C0"))

    app.setPalette(palette)

    theme_path = (
        Path(__file__).resolve().parent / "styles" / "dark.qss"
    )

    app.setStyleSheet(theme_path.read_text(encoding="utf-8"))
