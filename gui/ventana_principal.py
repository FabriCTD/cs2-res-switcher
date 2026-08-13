import sys
from PySide6.QtWidgets import (
    QMainWindow, QTabWidget, QSystemTrayIcon, QMenu, QMessageBox, QApplication
)
from PySide6.QtGui import QIcon, QAction
from PySide6.QtCore import Qt
import os

from nucleo.gestor_pantalla import GestorPantalla
from gui.pestanas.pestana_principal import PestanaPrincipal
from gui.pestanas.pestana_configuracion import PestanaConfiguracion
from gui.pestanas.pestana_acerca_de import PestanaAcercaDe
from gui.pestanas.pestana_vibrance import PestanaVibrance
from gui.notificacion_osd import NotificacionOSD

class VentanaPrincipal(QMainWindow):
    """
    Ventana principal de la aplicación.
    Coordina la UI, el monitor del proceso CS2 y los gestores (Pantalla, Vibrance, Config).
    """
    def __init__(self, app, configuracion, monitor_cs2, gestor_vibrance, tr):
        super().__init__()
        self.app = app
        self.configuracion = configuracion
        self.monitor_cs2 = monitor_cs2
        self.gestor_vibrance = gestor_vibrance
        self.tr = tr
        
        
        self.setWindowTitle("CS2 Resolution Switcher")
        ruta_icono = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "icon.ico")
        self.icono_app = QIcon(ruta_icono)
        self.setWindowIcon(self.icono_app)
        self.resize(500, 400)
        
        # Verificar primera ejecución
        self._verificar_primera_ejecucion()

        self.notificacion_osd = NotificacionOSD(self.tr)

        self._inicializar_ui()
        self._inicializar_bandeja_sistema()
        self._conectar_senales()

        # Iniciar el hilo de monitoreo
        self.monitor_cs2.start()

    def _verificar_primera_ejecucion(self):
        if self.configuracion.get_bool("Pantalla", "primera_vez", True):
            # Auto-detectar la configuración del escritorio actual
            monitores = GestorPantalla.obtener_monitores()
            if monitores:
                monitor_ppal = monitores[0]["nombre_dispositivo"]
                res_actual = GestorPantalla.obtener_resolucion_actual(monitor_ppal)
                
                if res_actual:
                    self.configuracion.set("Pantalla", "monitor_escritorio", monitor_ppal)
                    self.configuracion.set("Pantalla", "ancho_escritorio", res_actual["ancho"])
                    self.configuracion.set("Pantalla", "alto_escritorio", res_actual["alto"])
                    self.configuracion.set("Pantalla", "hz_escritorio", res_actual["hz"])
                    
                    # Para CS2, sugerimos el mismo monitor por defecto, pero el usuario debe elegir su res
                    self.configuracion.set("Pantalla", "monitor_cs2", monitor_ppal)
            
            self.configuracion.set("Pantalla", "primera_vez", False)
            self.configuracion.guardar()
            
            QMessageBox.information(
                self, 
                "Primera Ejecución", 
                "Se ha detectado la resolución de tu escritorio actual.\n"
                "Por favor, selecciona en la pestaña principal qué resolución deseas usar al abrir CS2."
            )

    def _inicializar_ui(self):
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        # Crear Pestañas pasándoles tr
        self.tab_principal = PestanaPrincipal(self.configuracion, self.tr)
        self.tab_vibrance = PestanaVibrance(self.configuracion, self.gestor_vibrance, self.tr)
        self.tab_config = PestanaConfiguracion(self.configuracion, self.tr)
        self.tab_acerca = PestanaAcercaDe(self.tr)

        # Añadir Pestañas
        self.tabs.addTab(self.tab_principal, self.tr("tab_main"))
        self.tabs.addTab(self.tab_vibrance, self.tr("tab_vibrance"))
        self.tabs.addTab(self.tab_config, self.tr("tab_config"))
        self.tabs.addTab(self.tab_acerca, self.tr("tab_about"))

        # Conectar botones de la pestaña principal a las acciones manuales
        self.tab_principal.btn_aplicar_cs2.clicked.connect(self._forzar_resolucion_cs2)

    def _inicializar_bandeja_sistema(self):
        self.bandeja = QSystemTrayIcon(self)
        self.bandeja.setIcon(self.icono_app)
        self.bandeja.setToolTip(self.tr("tray_tooltip"))
        
        self.menu_bandeja = QMenu()
        
        accion_mostrar = QAction(self.tr("tray_show_hide"), self)
        accion_mostrar.triggered.connect(self.showNormal)
        
        accion_salir = QAction(self.tr("tray_exit"), self)
        accion_salir.triggered.connect(self.salir_aplicacion)
        
        self.menu_bandeja.addAction(accion_mostrar)
        self.menu_bandeja.addSeparator()
        self.menu_bandeja.addAction(accion_salir)
        
        self.bandeja.setContextMenu(self.menu_bandeja)
        self.bandeja.activated.connect(self._al_activar_bandeja)
        self.bandeja.show()

    def _conectar_senales(self):
        self.monitor_cs2.estado_actualizado.connect(self.tab_principal.actualizar_estado)
        self.monitor_cs2.proceso_iniciado.connect(self._al_iniciar_cs2)
        self.monitor_cs2.proceso_detenido.connect(self._al_detener_cs2)

    def _al_iniciar_cs2(self):
        """Evento llamado automáticamente cuando CS2 arranca."""
        # 1. Cambiar resolución
        monitor = self.configuracion.get("Pantalla", "monitor_cs2")
        ancho = self.configuracion.get_int("Pantalla", "ancho_cs2", 1280)
        alto = self.configuracion.get_int("Pantalla", "alto_cs2", 960)
        hz = self.configuracion.get_int("Pantalla", "hz_cs2", 144)
        
        if monitor:
            exito = GestorPantalla.cambiar_resolucion(monitor, ancho, alto, hz)
            if exito and not hasattr(self, '_forzando_res'):
                self.notificacion_osd.mostrar_notificacion()
            
        # 2. Aplicar Vibrance
        if self.configuracion.get_bool("Vibrance", "habilitado", False):
            nivel = self.configuracion.get_int("Vibrance", "nivel_vibrance", 50)
            self.gestor_vibrance.aplicar_vibrance(nivel)

    def _al_detener_cs2(self):
        """Evento llamado automáticamente cuando CS2 se cierra."""
        self._restaurar_escritorio()

    def _forzar_resolucion_cs2(self):
        """Aplicar resolución manualmente para probar."""
        self._forzando_res = True
        
        def aplicar():
            self._al_iniciar_cs2()
        
        # Abrir ventana modal centrada para que no se pierda al cambiar de resolución
        from gui.ventana_prueba import VentanaPrueba
        ventana = VentanaPrueba(aplicar, self, self.tr)
        ventana.exec() # El código espera aquí hasta que se cierre la ventana
        
        self._restaurar_escritorio()
        del self._forzando_res

    def _restaurar_escritorio(self):
        """Restaura la resolución nativa y el color original."""
        monitor = self.configuracion.get("Pantalla", "monitor_escritorio")
        ancho = self.configuracion.get_int("Pantalla", "ancho_escritorio", 1920)
        alto = self.configuracion.get_int("Pantalla", "alto_escritorio", 1080)
        hz = self.configuracion.get_int("Pantalla", "hz_escritorio", 60)
        
        if monitor:
            GestorPantalla.cambiar_resolucion(monitor, ancho, alto, hz)
            
        # Restaurar color
        self.gestor_vibrance.restaurar_original()

    def _al_activar_bandeja(self, razon):
        if razon == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.showNormal()

    def closeEvent(self, event):
        """Capturar el evento de cierre de ventana."""
        if self.configuracion.get_bool("Sistema", "iniciar_minimizado", False):
            # Minimizar a la bandeja en lugar de salir si el usuario lo configuró así
            event.ignore()
            self.hide()
            self.bandeja.showMessage(
                "CS2 Res Switcher",
                "La aplicación sigue ejecutándose en segundo plano.",
                QSystemTrayIcon.MessageIcon.Information,
                2000
            )
        else:
            self.salir_aplicacion()

    def salir_aplicacion(self):
        """Cerrar todo de forma segura."""
        self._restaurar_escritorio() # Asegurar que no dejamos el PC en 4:3
        self.monitor_cs2.detener_monitoreo()
        self.monitor_cs2.wait()
        QApplication.quit()
