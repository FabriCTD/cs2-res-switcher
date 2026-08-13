from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QGraphicsOpacityEffect
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect

class NotificacionOSD(QWidget):
    """
    Una notificación superpuesta (OSD) sin bordes que aparece en la esquina 
    superior izquierda de la pantalla para indicar que el cambio fue exitoso.
    """
    def __init__(self, tr):
        super().__init__()
        self.tr = tr
        
        # Configurar ventana sin bordes, siempre visible y que no robe el foco
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint | 
            Qt.WindowType.Tool |
            Qt.WindowType.WindowTransparentForInput
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self._inicializar_ui()
        
        # Efecto de opacidad para la animación
        self.efecto_opacidad = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.efecto_opacidad)
        
        self.animacion = QPropertyAnimation(self.efecto_opacidad, b"opacity")
        self.animacion.setEasingCurve(QEasingCurve.Type.InOutQuad)
        
        # Posicionar arriba a la izquierda
        self.setGeometry(50, 50, 400, 80)

    def _inicializar_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        
        self.lbl_mensaje = QLabel(self.tr("osd_applied"))
        # Estilo moderno tipo HUD
        estilo = """
            QLabel {
                background-color: rgba(20, 20, 25, 220);
                color: #00E676;
                font-family: 'Segoe UI', Arial;
                font-size: 16px;
                font-weight: bold;
                padding: 15px 25px;
                border: 2px solid #00C853;
                border-radius: 8px;
            }
        """
        self.lbl_mensaje.setStyleSheet(estilo)
        self.lbl_mensaje.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(self.lbl_mensaje)
        self.setLayout(layout)

    def mostrar_notificacion(self):
        """Muestra la notificación con un efecto de fade-in y fade-out."""
        self.efecto_opacidad.setOpacity(0.0)
        self.show()
        
        # Fade In
        self.animacion.setDuration(500) # 500ms
        self.animacion.setStartValue(0.0)
        self.animacion.setEndValue(1.0)
        
        # Conectar el final del Fade In para empezar el temporizador de Fade Out
        self.animacion.finished.connect(self._iniciar_temporizador_ocultar)
        self.animacion.start()
        
    def _iniciar_temporizador_ocultar(self):
        self.animacion.finished.disconnect() # Desconectar para no crear bucle
        QTimer.singleShot(3000, self._ocultar_notificacion) # Esperar 3 segundos

    def _ocultar_notificacion(self):
        # Fade Out
        self.animacion.setDuration(500)
        self.animacion.setStartValue(1.0)
        self.animacion.setEndValue(0.0)
        self.animacion.finished.connect(self.hide)
        self.animacion.start()
