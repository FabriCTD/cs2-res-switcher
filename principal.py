import sys
import ctypes
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon

from nucleo.gestor_configuracion import GestorConfiguracion
from nucleo.gestor_vibrance import GestorVibrance
from nucleo.monitor_proceso import MonitorProceso
from nucleo.gestor_idiomas import GestorIdiomas
from gui.ventana_principal import VentanaPrincipal
from gui.estilos import ESTILO_OSCURO
from PySide6.QtWidgets import QInputDialog

def main():
    # Establecer un AppUserModelID explícito para que Windows agrupe bien el ícono en la barra de tareas
    myappid = 'fabrictd.cs2resswitcher.1.0'
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

    # Prevenir múltiples instancias usando un Mutex de Windows
    mutex_name = "CS2ResSwitcher_Mutex_FabriCTD"
    mutex = ctypes.windll.kernel32.CreateMutexW(None, False, mutex_name)
    if ctypes.windll.kernel32.GetLastError() == 183: # ERROR_ALREADY_EXISTS
        print("La aplicación ya se está ejecutando.")
        sys.exit(0)

    app = QApplication(sys.argv)
    app.setStyleSheet(ESTILO_OSCURO)
    
    # Inicializar componentes del núcleo
    config = GestorConfiguracion()
    
    # Comprobar si el idioma ya fue seleccionado
    idioma = config.get("Sistema", "idioma")
    if not idioma:
        # Prompt en español e inglés
        items = ["Español", "English", "Français", "Português"]
        mapa_idiomas = {"Español": "es", "English": "en", "Français": "fr", "Português": "pt"}
        
        item, ok = QInputDialog.getItem(
            None, 
            "Idioma / Language", 
            "Selecciona tu idioma / Select your language:", 
            items, 0, False
        )
        if ok and item:
            idioma = mapa_idiomas[item]
        else:
            idioma = "es" # Fallback por defecto si cancela
            
        config.set("Sistema", "idioma", idioma)

    gestor_idiomas = GestorIdiomas(idioma)
    tr = gestor_idiomas.tr

    vibrance = GestorVibrance()
    monitor = MonitorProceso(nombre_proceso="cs2.exe")

    # Inicializar Ventana Principal (pasamos tr)
    ventana = VentanaPrincipal(app, config, monitor, vibrance, tr)
    
    # Manejar inicio minimizado
    if config.get_bool("Sistema", "iniciar_minimizado", False) and not config.get_bool("Pantalla", "primera_vez", True):
        # Si no es la primera vez y está minimizado, no mostrar la ventana.
        # El icono del System Tray ya se crea en el constructor.
        pass
    else:
        ventana.show()

    # Bloquea hasta que la aplicación termina
    codigo_salida = app.exec()
    
    # Cerrar handle del mutex
    ctypes.windll.kernel32.CloseHandle(mutex)
    
    sys.exit(codigo_salida)

if __name__ == "__main__":
    main()
