# Estilo principal de la aplicación (QSS) para PySide6
# Colores basados en una temática gaming oscura premium (Gris oscuro, negro, acentos verdes vibrantes)

ESTILO_OSCURO = """
/* Ventana principal y diálogos */
QMainWindow, QDialog {
    background-color: #121215;
}

QWidget {
    color: #E2E2E2;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}

/* Pestañas (Tab Widget) */
QTabWidget::pane {
    border: 1px solid #2A2A35;
    background: #18181C;
    border-radius: 8px;
    margin-top: -1px;
}

QTabBar::tab {
    background: #1F1F26;
    color: #8C8C9A;
    padding: 10px 20px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 4px;
    font-weight: bold;
}

QTabBar::tab:selected {
    background: #18181C;
    color: #FFFFFF;
    border-bottom: 3px solid #00E676; /* Acento verde neón */
}

QTabBar::tab:hover:!selected {
    background: #282833;
    color: #D0D0D0;
}

/* Botones */
QPushButton {
    background-color: #262630;
    border: 1px solid #3A3A4A;
    color: #FFFFFF;
    padding: 8px 20px;
    border-radius: 6px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #32323F;
    border-color: #4A4A5C;
}

QPushButton:pressed {
    background-color: #1A1A22;
}

QPushButton#btn_accion_primaria {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00C853, stop:1 #00E676);
    border: none;
    color: #0F291E;
    font-size: 14px;
}

QPushButton#btn_accion_primaria:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00E676, stop:1 #69F0AE);
}

QPushButton#btn_accion_peligro {
    background-color: #D32F2F;
    border: 1px solid #F44336;
}

QPushButton#btn_accion_peligro:hover {
    background-color: #F44336;
}

/* Menús Desplegables (ComboxBox) */
QComboBox {
    background-color: #1F1F26;
    border: 1px solid #3A3A4A;
    border-radius: 6px;
    padding: 6px 12px;
    color: #FFFFFF;
    font-weight: 500;
}

QComboBox:hover {
    border: 1px solid #00E676;
    background-color: #25252E;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 25px;
    border-left: none;
}

QComboBox::down-arrow {
    image: none; /* En un escenario ideal tendríamos un SVG aquí */
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 5px solid #8C8C9A;
    margin-right: 10px;
}

QComboBox QAbstractItemView {
    background-color: #1F1F26;
    border: 1px solid #00E676;
    border-radius: 4px;
    selection-background-color: #2A2A35;
    selection-color: #00E676;
    outline: none;
}

/* Casillas de verificación */
QCheckBox {
    spacing: 10px;
    font-weight: 500;
    background: transparent;
}

QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border: 2px solid #3A3A4A;
    background-color: #1F1F26;
    border-radius: 4px;
}

QCheckBox::indicator:checked {
    background-color: #00E676;
    border: 2px solid #00E676;
}

QCheckBox::indicator:hover {
    border: 2px solid #00E676;
}

/* Sliders */
QSlider {
    background: transparent;
}

QSlider::groove:horizontal {
    border: none;
    height: 6px;
    background: #2A2A35;
    border-radius: 3px;
}

QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00C853, stop:1 #00E676);
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: #FFFFFF;
    border: 2px solid #00E676;
    width: 14px;
    height: 14px;
    margin: -5px 0;
    border-radius: 9px;
}

QSlider::handle:horizontal:hover {
    background: #00E676;
    border: 2px solid #FFFFFF;
}

/* Agrupaciones (Group Box) */
QGroupBox {
    border: 1px solid #2A2A35;
    border-radius: 8px;
    margin-top: 20px;
    padding: 15px;
    background-color: #16161A;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 15px;
    padding: 0 8px;
    color: #00E676;
    font-weight: bold;
    font-size: 14px;
    background-color: #16161A; /* Para tapar la línea de borde */
    border-radius: 4px;
}

/* Etiquetas generales */
QLabel {
    color: #D0D0D0;
    background: transparent;
}

QLabel#lbl_estado_ok {
    color: #00E676;
    font-weight: bold;
    font-size: 14px;
    padding: 4px 10px;
    background-color: rgba(0, 230, 118, 0.1);
    border-radius: 4px;
    border: 1px solid rgba(0, 230, 118, 0.3);
}

QLabel#lbl_estado_error {
    color: #FF5252;
    font-weight: bold;
    font-size: 14px;
    padding: 4px 10px;
    background-color: rgba(255, 82, 82, 0.1);
    border-radius: 4px;
    border: 1px solid rgba(255, 82, 82, 0.3);
}

/* Separadores */
QFrame[frameShape="4"] /* QFrame.HLine */ {
    color: #2A2A35;
}

QFrame[frameShape="5"] /* QFrame.VLine */ {
    color: #2A2A35;
}
"""
