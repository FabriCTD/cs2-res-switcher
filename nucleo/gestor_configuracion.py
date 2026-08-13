import os
import configparser
import winreg

# Ruta base por defecto
APP_NAME = "CS2ResSwitcher"
DEV_NAME = "FabriCTD_Software"

class GestorConfiguracion:
    """
    Gestiona la carga y guardado de la configuración en formato INI.
    Además, permite añadir o quitar la aplicación del arranque de Windows
    mediante el Registro.
    """
    def __init__(self):
        self.config = configparser.ConfigParser()
        
        # Determinar la ruta a AppData y el archivo de configuración
        appdata_path = os.getenv('APPDATA')
        if not appdata_path:
            appdata_path = os.path.expanduser("~")
            
        self.config_dir = os.path.join(appdata_path, DEV_NAME, APP_NAME)
        self.config_file = os.path.join(self.config_dir, "config.ini")
        
        self.cargar_o_crear_por_defecto()

    def cargar_o_crear_por_defecto(self):
        """Carga la configuración desde el archivo INI si existe, sino crea una por defecto."""
        if os.path.exists(self.config_file):
            try:
                self.config.read(self.config_file, encoding='utf-8')
            except Exception as e:
                print(f"Error al cargar la configuración INI: {e}")
                self._crear_por_defecto()
        else:
            self._crear_por_defecto()
            
    def _crear_por_defecto(self):
        self.config['Pantalla'] = {
            'monitor_cs2': '',
            'ancho_cs2': '1280',
            'alto_cs2': '960',
            'hz_cs2': '144',
            'monitor_escritorio': '',
            'ancho_escritorio': '1920',
            'alto_escritorio': '1080',
            'hz_escritorio': '60',
            'primera_vez': 'True'
        }
        self.config['Sistema'] = {
            'auto_arranque': 'False',
            'iniciar_minimizado': 'False'
        }
        self.config['Vibrance'] = {
            'habilitado': 'False',
            'nivel_vibrance': '50'
        }
        self.guardar()

    def guardar(self):
        """Guarda la configuración actual en el archivo INI."""
        os.makedirs(self.config_dir, exist_ok=True)
        try:
            with open(self.config_file, 'w', encoding='utf-8') as configfile:
                self.config.write(configfile)
        except Exception as e:
            print(f"Error al guardar la configuración: {e}")

    def get(self, seccion: str, clave: str, fallback=None):
        """Obtiene un valor de la configuración."""
        return self.config.get(seccion, clave, fallback=fallback)
        
    def get_bool(self, seccion: str, clave: str, fallback=False) -> bool:
        """Obtiene un valor booleano de la configuración."""
        try:
            return self.config.getboolean(seccion, clave, fallback=fallback)
        except ValueError:
            return fallback

    def get_int(self, seccion: str, clave: str, fallback=0) -> int:
        """Obtiene un valor entero de la configuración."""
        try:
            return self.config.getint(seccion, clave, fallback=fallback)
        except ValueError:
            return fallback

    def set(self, seccion: str, clave: str, valor):
        """Modifica un valor de la configuración (no la guarda automáticamente)."""
        if not self.config.has_section(seccion):
            self.config.add_section(seccion)
        self.config.set(seccion, clave, str(valor))

    # --- Manejo del Autostart en el Registro ---
    def aplicar_auto_arranque(self, habilitar: bool, ruta_ejecutable: str):
        """
        Añade o remueve el ejecutable actual de la clave "Run" del Registro.
        """
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE | winreg.KEY_READ)
            if habilitar:
                comando = f'"{ruta_ejecutable}"'
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, comando)
            else:
                try:
                    winreg.DeleteValue(key, APP_NAME)
                except FileNotFoundError:
                    pass
            winreg.CloseKey(key)
        except Exception as e:
            print(f"Error al modificar el registro para el auto-arranque: {e}")
