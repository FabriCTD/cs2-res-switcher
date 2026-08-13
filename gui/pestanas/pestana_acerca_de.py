from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QHBoxLayout, QPushButton
from PySide6.QtCore import Qt
from PySide6.QtGui import QDesktopServices
from PySide6.QtCore import QUrl

class PestanaAcercaDe(QWidget):
    """
    Pestaña que muestra información del autor y enlaces de contacto.
    """
    def __init__(self, tr):
        super().__init__()
        self.tr = tr
        self._inicializar_ui()

    def _inicializar_ui(self):
        layout_principal = QVBoxLayout()
        layout_principal.setAlignment(Qt.AlignCenter)

        # Título
        lbl_titulo = QLabel(self.tr("about_title"))
        lbl_titulo.setStyleSheet("font-size: 24px; font-weight: bold; color: #00E676;")
        lbl_titulo.setAlignment(Qt.AlignCenter)
        layout_principal.addWidget(lbl_titulo)

        # Versión y descripción
        lbl_desc = QLabel(self.tr("about_description"))
        lbl_desc.setAlignment(Qt.AlignCenter)
        layout_principal.addWidget(lbl_desc)

        layout_principal.addSpacing(30)

        # Info del Autor
        lbl_autor = QLabel(self.tr("about_author"))
        lbl_autor.setStyleSheet("font-size: 16px; font-weight: bold;")
        lbl_autor.setAlignment(Qt.AlignCenter)
        layout_principal.addWidget(lbl_autor)
        
        lbl_discord = QLabel("Discord: fabri.ctd")
        lbl_discord.setAlignment(Qt.AlignCenter)
        layout_principal.addWidget(lbl_discord)

        layout_principal.addSpacing(20)

        # Botones de Enlaces
        layout_botones = QHBoxLayout()
        layout_botones.setAlignment(Qt.AlignCenter)

        btn_web = QPushButton(self.tr("btn_website"))
        btn_web.clicked.connect(lambda: QDesktopServices.openUrl(QUrl("https://fabrictd.com")))
        
        btn_steam = QPushButton("Steam")
        btn_steam.clicked.connect(lambda: QDesktopServices.openUrl(QUrl("https://steamcommunity.com/id/FabriCTD/")))
        
        btn_github = QPushButton(self.tr("btn_github"))
        btn_github.clicked.connect(lambda: QDesktopServices.openUrl(QUrl("https://github.com/FabriCTD/cs2-res-switcher/issues")))

        layout_botones.addWidget(btn_web)
        layout_botones.addWidget(btn_steam)
        layout_botones.addWidget(btn_github)

        layout_principal.addLayout(layout_botones)

        # Correo (Footer)
        layout_principal.addStretch()
        lbl_mail = QLabel("Contacto: contacto@fabrictd.com")
        lbl_mail.setAlignment(Qt.AlignCenter)
        lbl_mail.setStyleSheet("color: #888888; font-size: 11px;")
        layout_principal.addWidget(lbl_mail)

        self.setLayout(layout_principal)
