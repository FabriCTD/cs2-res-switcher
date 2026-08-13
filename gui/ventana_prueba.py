from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt, QTimer

class VentanaPrueba(QDialog):
    """
    Ventana flotante que aparece cuando el usuario prueba la resolución.
    Al estar siempre encima, evita que el usuario se quede atrapado 
    si la ventana principal se descoloca tras el cambio de resolución.
    """
    def __init__(self, callback_aplicar, parent=None, tr=None):
        super().__init__(parent)
        self.callback_aplicar = callback_aplicar
        self.tr = tr or (lambda x: x)
        
        # Siempre encima y sin bordes de ventana estándar
        self.setWindowFlags(
            Qt.WindowType.Window | 
            Qt.WindowType.WindowStaysOnTopHint | 
            Qt.WindowType.CustomizeWindowHint |
            Qt.WindowType.WindowTitleHint
        )
        self.setWindowTitle(self.tr("lbl_test_title"))
        self.resize(300, 150)
        
        self._inicializar_ui()
        
        # Diferir la aplicación de la resolución para permitir que la ventana se dibuje
        QTimer.singleShot(200, self._aplicar_resolucion)

    def _inicializar_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(20)

        self.lbl_info = QLabel(self.tr("lbl_applying"))
        self.lbl_info.setAlignment(Qt.AlignCenter)
        self.lbl_info.setStyleSheet("font-size: 16px; font-weight: bold; color: #00E676;")
        layout.addWidget(self.lbl_info)

        self.btn_finalizar = QPushButton(self.tr("btn_end_test"))
        self.btn_finalizar.setObjectName("btn_accion_peligro") # Botón rojo
        self.btn_finalizar.setMinimumHeight(40)
        self.btn_finalizar.setStyleSheet("font-size: 14px; font-weight: bold;")
        self.btn_finalizar.setEnabled(False) # Deshabilitado hasta que se aplique
        self.btn_finalizar.clicked.connect(self.accept) # Cierra el dialog devolviendo Accepted
        
        layout.addWidget(self.btn_finalizar)

        self.setLayout(layout)

    def _aplicar_resolucion(self):
        """Ejecuta el cambio de resolución real tras mostrar la ventana."""
        self.callback_aplicar()
        self.lbl_info.setText(self.tr("lbl_test_applied"))
        self.btn_finalizar.setEnabled(True)
