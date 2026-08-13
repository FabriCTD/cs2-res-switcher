from PySide6.QtWidgets import QWidget, QVBoxLayout, QCheckBox, QSlider, QLabel, QHBoxLayout, QGroupBox
from PySide6.QtCore import Qt

class PestanaVibrance(QWidget):
    """
    Pestaña para controlar la saturación/vibrancia (simulada por Gamma).
    Funciona incrementando el nivel de Gamma/Color cuando CS2 está activo.
    """
    def __init__(self, configuracion, gestor_vibrance, tr):
        super().__init__()
        self.configuracion = configuracion
        self.gestor_vibrance = gestor_vibrance
        self.tr = tr
        self._inicializar_ui()

    def _inicializar_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)

        grupo_vibrance = QGroupBox(self.tr("group_vibrance"))
        layout_vibrance = QVBoxLayout()
        layout_vibrance.setSpacing(15)

        # Checkbox Habilitar
        self.check_habilitar = QCheckBox(self.tr("lbl_intensity"))
        self.check_habilitar.setChecked(self.configuracion.get_bool("Vibrance", "habilitado", False))
        self.check_habilitar.stateChanged.connect(self._al_cambiar_habilitado)
        layout_vibrance.addWidget(self.check_habilitar)

        # Slider Nivel
        fila_slider = QHBoxLayout()
        lbl_slider_txt = QLabel(self.tr("lbl_intensity"))
        
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setMinimum(50)
        self.slider.setMaximum(100)
        self.slider.setValue(self.configuracion.get_int("Vibrance", "nivel_vibrance", 50))
        self.slider.setEnabled(self.check_habilitar.isChecked())
        self.slider.valueChanged.connect(self._al_mover_slider)
        self.slider.sliderReleased.connect(self._al_soltar_slider) # Para guardar al soltar y no saturar I/O
        
        self.lbl_valor_slider = QLabel(f"{self.slider.value()}%")
        self.lbl_valor_slider.setMinimumWidth(40)
        
        fila_slider.addWidget(lbl_slider_txt)
        fila_slider.addWidget(self.slider)
        fila_slider.addWidget(self.lbl_valor_slider)
        
        layout_vibrance.addLayout(fila_slider)
        
        # Nota explicativa
        lbl_nota = QLabel(self.tr("lbl_warning_vibrance"))
        lbl_nota.setStyleSheet("color: #888888; font-size: 11px;")
        layout_vibrance.addWidget(lbl_nota)

        grupo_vibrance.setLayout(layout_vibrance)
        layout.addWidget(grupo_vibrance)

        layout.addStretch()
        self.setLayout(layout)

    def _al_cambiar_habilitado(self, estado):
        habilitar = estado == Qt.CheckState.Checked.value
        self.slider.setEnabled(habilitar)
        self.configuracion.set("Vibrance", "habilitado", habilitar)
        self.configuracion.guardar()
        
        # Si desactivamos mientras el juego NO está corriendo, deberíamos asegurarnos
        # de que el color esté normal. El coordinador principal lo manejará al cerrar
        # o podemos forzar restaurar.
        if not habilitar:
            self.gestor_vibrance.restaurar_original()

    def _al_mover_slider(self, valor):
        self.lbl_valor_slider.setText(f"{valor}%")
        # Previsualizar en tiempo real
        if self.check_habilitar.isChecked():
            self.gestor_vibrance.aplicar_vibrance(valor)

    def _al_soltar_slider(self):
        valor = self.slider.value()
        self.configuracion.set("Vibrance", "nivel_vibrance", valor)
        self.configuracion.guardar()
        # Restaurar al valor normal después de previsualizar, a menos que el juego esté abierto
        # (Idealmente aquí solo restauramos para no dejar el escritorio saturado)
        self.gestor_vibrance.restaurar_original()
