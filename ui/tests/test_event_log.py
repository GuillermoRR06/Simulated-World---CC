"""Historial gráfico, filtros, exportación y seguimiento."""
import os
from PySide6.QtWidgets import QApplication
from ui.log_panel import LogPanel


def test_event_log():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    panel = LogPanel()
    panel.show()
    app.processEvents()
    for i in range(20):
        panel.append_event(i, "Sistema", f"Paso {i}")
    app.processEvents()
    scroll = panel.view.verticalScrollBar()
    assert scroll.maximum() > 0 and scroll.value() == scroll.maximum()
    panel.follow.setChecked(False)
    scroll.setValue(2)
    panel.append_event(20, "Combate", "Ataque · −5 PV")
    app.processEvents()
    assert scroll.value() == 2
    panel.filter.setCurrentText("Combate")
    assert panel.count.text() == "1 / 21"
    assert panel.export_text() == "[Tick 000020] [Combate] Ataque · −5 PV\n"
    panel.append_event(21, "Comunicación", "¡Atención!")
    assert panel.view.topLevelItemCount() == 1
    panel.filter.setCurrentIndex(0)
    assert "¡Atención!" in panel.export_text()
    panel.follow.setChecked(True)
    assert scroll.value() == scroll.maximum()
    panel.filter.setCurrentText("Sistema")
    for i in range(1000):
        panel.append_event(i, "Movimiento", "Paso")
    assert panel.count.text() == "0 / 1000"
    panel.filter.setCurrentIndex(0)
    assert panel.view.topLevelItemCount() == 1000
    panel.clear_button.click()
    assert not panel.history and not panel.export_text()
    panel.close()


if __name__ == "__main__":
    test_event_log()
