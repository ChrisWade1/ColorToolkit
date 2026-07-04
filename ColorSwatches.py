import sys
from PyQt5 import uic
from PyQt5.QtWidgets import (QApplication, QMainWindow, QLabel)
from PyQt5.QtGui import QColor
from PyQt5.QtCore import QTimer
from logic.contrast_checker import get_contrast_ratio, get_wcag_rating
from colorwheelwidget import ColorWheelWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("roy_g_biv.ui", self)
        self.setWindowTitle("Color Compatability Tool")

    # Slider
        self.intensitySlider.valueChanged.connect(self.on_intensity_changed)

    # # Check Boxes
        self.complementary.toggled.connect(self.on_harmony_changed)
        self.analogous.toggled.connect(self.on_harmony_changed)
        self.triadic.toggled.connect(self.on_harmony_changed)
        self.splitcomp.toggled.connect(self.on_harmony_changed)
        self.monochrome.toggled.connect(self.on_harmony_changed)

    # Radio Buttons
        self.red.toggled.connect(self.on_base_color_changed)
        self.orange.toggled.connect(self.on_base_color_changed)
        self.yellow.toggled.connect(self.on_base_color_changed)
        self.green.toggled.connect(self.on_base_color_changed)
        self.blue.toggled.connect(self.on_base_color_changed)
        self.indigo.toggled.connect(self.on_base_color_changed)
        self.violet.toggled.connect(self.on_base_color_changed)

    # Copy HEX push buttons
        self.primaryHEX.clicked.connect(lambda: self.copy_hex(self.primaryHEX.text()))
        self.compHEX.clicked.connect(lambda: self.copy_hex(self.compHEX.text()))
        self.analogHEX.clicked.connect(lambda: self.copy_hex(self.analogHEX.text()))
        self.triadHEX.clicked.connect(lambda: self.copy_hex(self.triadHEX.text()))
        self.splitHEX.clicked.connect(lambda: self.copy_hex(self.splitHEX.text()))
        self.monoHEX.clicked.connect(lambda: self.copy_hex(self.monoHEX.text()))
        self.close_btn.clicked.connect(self.CloseMain)

    def on_intensity_changed(self, value: int):
        # print("Intensity:", value)
        self.intensity = value / 100.0
        self.update_colors()

    def on_harmony_changed(self):
    # Track active harmonies
        self.active_harmonies = {
            "complementary": self.complementary.isChecked(),
            "analogous": self.analogous.isChecked(),
            "triadic": self.triadic.isChecked(),
            "splitcomp": self.splitcomp.isChecked(),
            "monochrome": self.monochrome.isChecked(),
        }
        # print("Harmonies:", self.active_harmonies)

    # Show/hide row containers
        self.compRow.setVisible(self.complementary.isChecked())
        self.analogRow.setVisible(self.analogous.isChecked())
        self.triadRow.setVisible(self.triadic.isChecked())
        self.splitRow.setVisible(self.splitcomp.isChecked())
        self.monoRow.setVisible(self.monochrome.isChecked())
        self.update_colors()

    def on_base_color_changed(self):
        if self.red.isChecked():
            self.base_hue = 0
        elif self.orange.isChecked():
            self.base_hue = 30
        elif self.yellow.isChecked():
            self.base_hue = 60
        elif self.green.isChecked():
            self.base_hue = 120
        elif self.blue.isChecked():
            self.base_hue = 240
        elif self.indigo.isChecked():
            self.base_hue = 275
        elif self.violet.isChecked():
            self.base_hue = 300
        else:
            return

        # print("Base hue:", self.base_hue)
        # Update wheel
        self.colorWheel.setHue(self.base_hue)
        # Update swatches
        self.update_colors()

    def update_colors(self):
        # Safety: ensure we have a base hue and intensity
        if not hasattr(self, "base_hue"):
            return
        if not hasattr(self, "intensity"):
            self.intensity = 0.5

        hue = self.base_hue

        # ⭐ Update the wheel's base hue
        self.colorWheel.setHue(hue)

        intensity = self.intensity

        # Helper to convert HSL → hex string
        def make_color(h):
            c = QColor()
            c.setHsl(h, 255, int(intensity * 255))
            return c, c.name().upper()

        # --- PRIMARY COLOR ---
        color, hexval = make_color(self.base_hue)
        self.primarySwatch.setStyleSheet(f"background-color: {hexval};")
        self.primaryHEX.setText(hexval)
        self.update_contrast_label(self.primaryContrast, hexval)

        # ⭐ Build harmony hue list for the wheel
        harmony_hues = []

        if self.complementary.isChecked():
            harmony_hues.append((hue + 180) % 360)

        if self.analogous.isChecked():
            harmony_hues.append((hue + 30) % 360)
            harmony_hues.append((hue - 30) % 360)

        if self.triadic.isChecked():
            harmony_hues.append((hue + 120) % 360)
            harmony_hues.append((hue - 120) % 360)

        if self.splitcomp.isChecked():
            harmony_hues.append((hue + 150) % 360)
            harmony_hues.append((hue - 150) % 360)

        # ⭐ Send harmony markers to the wheel
        self.colorWheel.setHarmonies(harmony_hues)

        # --- COMPLEMENTARY ---
        if self.complementary.isChecked():
            h = (hue + 180) % 360
            color, hexval = make_color(h)
            self.compSwatch.setStyleSheet(f"background-color: {hexval};")
            self.compHEX.setText(hexval)
            self.update_contrast_label(self.compContrast, hexval)

        # --- ANALOGOUS ---
        if self.analogous.isChecked():
            h = (hue + 30) % 360
            color, hexval = make_color(h)
            self.analogSwatch.setStyleSheet(f"background-color: {hexval};")
            self.analogHEX.setText(hexval)
            self.update_contrast_label(self.analogContrast, hexval)

        # --- TRIADIC ---
        if self.triadic.isChecked():
            h = (hue + 120) % 360
            color, hexval = make_color(h)
            self.triadSwatch.setStyleSheet(f"background-color: {hexval};")
            self.triadHEX.setText(hexval)
            self.update_contrast_label(self.triadContrast, hexval)

        # --- SPLIT COMPLEMENTARY ---
        if self.splitcomp.isChecked():
            h = (hue + 150) % 360
            color, hexval = make_color(h)
            self.splitSwatch.setStyleSheet(f"background-color: {hexval};")
            self.splitHEX.setText(hexval)
            self.update_contrast_label(self.splitContrast, hexval)

        # --- MONOCHROME ---
        if self.monochrome.isChecked():
            color, hexval = make_color(hue)
            self.monoSwatch.setStyleSheet(f"background-color: {hexval};")
            self.monoHEX.setText(hexval)
            self.update_contrast_label(self.monoContrast, hexval)

    def update_contrast_label(self, label, hexval):
        ratio = get_contrast_ratio(hexval, "#FFFFFF")
        rating = get_wcag_rating(ratio)
        label.setText(f"{ratio:.2f}:1  {rating}")

    def copy_hex(self, hexval):
        QApplication.clipboard().setText(hexval)
        sender = self.sender()
        original = sender.text()
        sender.setText("Copied")
        QTimer.singleShot(600, lambda: sender.setText(original))

    def CloseMain(self):
        self.close()
        QApplication.quit()

app = QApplication.instance()
if app is None:
    app = QApplication(sys.argv)
window = MainWindow()
window.show()
app.exec()