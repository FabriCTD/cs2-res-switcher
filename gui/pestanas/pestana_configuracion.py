import sys
from PySide6.QtWidgets import QWidget, QVBoxLayout, QCheckBox, QGroupBox, QLabel, QHBoxLayout, QPushButton, QComboBox
from PySide6.QtCore import Qt

class PestanaConfiguracion(QWidget):
    """
    Pestaña para ajustes generales del sistema (Autostart, modo minimizado, etc).
    """
    def __init__(self, configuracion, tr):
        super().__init__()
        self.configuracion = configuracion
        self.tr = tr
        self._inicializar_ui()

    def _inicializar_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)

        # --- Grupo: Arranque y Comportamiento ---
        grupo_sistema = QGroupBox(self.tr("group_system"))
        layout_sistema = QVBoxLayout()
        layout_sistema.setSpacing(10)

        # Auto-arranque
        self.check_auto_arranque = QCheckBox(self.tr("chk_autostart"))
        self.check_auto_arranque.setChecked(self.configuracion.get_bool("Sistema", "auto_arranque", False))
        self.check_auto_arranque.stateChanged.connect(self._al_cambiar_autoarranque)
        layout_sistema.addWidget(self.check_auto_arranque)

        # Iniciar minimizado
        self.check_minimizado = QCheckBox(self.tr("chk_minimized"))
        self.check_minimizado.setChecked(self.configuracion.get_bool("Sistema", "iniciar_minimizado", False))
        self.check_minimizado.stateChanged.connect(self._al_cambiar_minimizado)
        layout_sistema.addWidget(self.check_minimizado)

        # Idioma
        fila_idioma = QHBoxLayout()
        lbl_idioma = QLabel(self.tr("lbl_language"))
        self.combo_idioma = QComboBox()
        self.combo_idioma.addItems(["Español", "English", "Français", "Português"])
        
        mapa_idx = {"es": 0, "en": 1, "fr": 2, "pt": 3}
        idx = mapa_idx.get(self.configuracion.get("Sistema", "idioma"), 0)
        self.combo_idioma.setCurrentIndex(idx)
        self.combo_idioma.currentIndexChanged.connect(self._al_cambiar_idioma)
        
        fila_idioma.addWidget(lbl_idioma)
        fila_idioma.addWidget(self.combo_idioma)
        fila_idioma.addStretch()
        layout_sistema.addLayout(fila_idioma)

        # Advertencia de reinicio
        self.lbl_reinicio = QLabel(self.tr("lbl_restart_required"))
        self.lbl_reinicio.setStyleSheet("color: #FFB300; font-size: 11px;")
        self.lbl_reinicio.setVisible(False)
        layout_sistema.addWidget(self.lbl_reinicio)

        grupo_sistema.setLayout(layout_sistema)
        layout.addWidget(grupo_sistema)

        # --- Información de Archivos ---
        grupo_info = QGroupBox("Información")
        layout_info = QVBoxLayout()
        
        lbl_ruta = QLabel(f"Archivo de configuración guardado en:\n{self.configuracion.config_file}")
        lbl_ruta.setWordWrap(True)
        lbl_ruta.setStyleSheet("color: #888888; font-size: 11px;")
        layout_info.addWidget(lbl_ruta)
        
        grupo_info.setLayout(layout_info)
        layout.addWidget(grupo_info)

        layout.addStretch()
        self.setLayout(layout)

    def _al_cambiar_autoarranque(self, estado):
        habilitar = estado == Qt.CheckState.Checked.value
        self.configuracion.set("Sistema", "auto_arranque", habilitar)
        self.configuracion.guardar()
        
        # Aplicar el cambio real en el registro de Windows
        import os
        # sys.executable apuntaría a python.exe si ejecutamos desde fuente, o al .exe si está empaquetado.
        # Es recomendable detectar si está congelado con cx_freeze o pyinstaller.
        if getattr(sys, 'frozen', False):
            ruta_ejecutable = sys.executable
        else:
            # Para scripts, ejecutamos con pythonw.exe (sin consola) y main.py
            directorio_base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            ruta_main = os.path.join(directorio_base, "principal.py")
            pythonw = sys.executable.replace("python.exe", "pythonw.exe")
            ruta_ejecutable = f"{pythonw} \"{ruta_main}\""
            
        self.configuracion.aplicar_auto_arranque(habilitar, ruta_ejecutable)

    def _al_cambiar_minimizado(self, estado):
        habilitar = estado == Qt.CheckState.Checked.value
        self.configuracion.set("Sistema", "iniciar_minimizado", habilitar)
        self.configuracion.guardar()

    def _al_cambiar_idioma(self, index):
        mapa = {0: "es", 1: "en", 2: "fr", 3: "pt"}
        self.configuracion.set("Sistema", "idioma", mapa[index])
        self.configuracion.guardar()
        self.lbl_reinicio.setVisible(True)
