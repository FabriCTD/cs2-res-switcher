import ctypes
from ctypes import wintypes
import math
from typing import List, Dict, Optional

# --- Definición de Constantes y Estructuras de Win32 API ---
# Referencia: https://learn.microsoft.com/en-us/windows/win32/api/wingdi/
ENUM_CURRENT_SETTINGS = -1
ENUM_REGISTRY_SETTINGS = -2
CDS_UPDATEREGISTRY = 0x00000001
CDS_TEST = 0x00000002
DISP_CHANGE_SUCCESSFUL = 0

DM_PELSWIDTH = 0x00080000
DM_PELSHEIGHT = 0x00100000
DM_DISPLAYFREQUENCY = 0x00400000
DM_DISPLAYFIXEDOUTPUT = 0x20000000

DMDFO_STRETCH = 1

CCHDEVICENAME = 32
CCHFORMNAME = 32

class DEVMODEW(ctypes.Structure):
    _fields_ = [
        ("dmDeviceName", wintypes.WCHAR * CCHDEVICENAME),
        ("dmSpecVersion", wintypes.WORD),
        ("dmDriverVersion", wintypes.WORD),
        ("dmSize", wintypes.WORD),
        ("dmDriverExtra", wintypes.WORD),
        ("dmFields", wintypes.DWORD),
        ("dmPositionX", wintypes.LONG),
        ("dmPositionY", wintypes.LONG),
        ("dmDisplayOrientation", wintypes.DWORD),
        ("dmDisplayFixedOutput", wintypes.DWORD),
        ("dmColor", ctypes.c_short),
        ("dmDuplex", ctypes.c_short),
        ("dmYResolution", ctypes.c_short),
        ("dmTTOption", ctypes.c_short),
        ("dmCollate", ctypes.c_short),
        ("dmFormName", wintypes.WCHAR * CCHFORMNAME),
        ("dmLogPixels", wintypes.WORD),
        ("dmBitsPerPel", wintypes.DWORD),
        ("dmPelsWidth", wintypes.DWORD),
        ("dmPelsHeight", wintypes.DWORD),
        ("dmDisplayFlags", wintypes.DWORD),
        ("dmDisplayFrequency", wintypes.DWORD),
        ("dmICMMethod", wintypes.DWORD),
        ("dmICMIntent", wintypes.DWORD),
        ("dmMediaType", wintypes.DWORD),
        ("dmDitherType", wintypes.DWORD),
        ("dmReserved1", wintypes.DWORD),
        ("dmReserved2", wintypes.DWORD),
        ("dmPanningWidth", wintypes.DWORD),
        ("dmPanningHeight", wintypes.DWORD),
    ]

class DISPLAY_DEVICEW(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("DeviceName", wintypes.WCHAR * CCHDEVICENAME),
        ("DeviceString", wintypes.WCHAR * 128),
        ("StateFlags", wintypes.DWORD),
        ("DeviceID", wintypes.WCHAR * 128),
        ("DeviceKey", wintypes.WCHAR * 128),
    ]

# Carga de la librería user32
user32 = ctypes.windll.user32

class GestorPantalla:
    """
    Clase encargada de interactuar con la API nativa de Windows (Win32)
    para consultar y modificar resoluciones y frecuencias de actualización
    de las pantallas conectadas.
    """

    @staticmethod
    def obtener_monitores() -> List[Dict[str, str]]:
        """
        Enumera los dispositivos de visualización activos y devuelve una lista.
        Retorna:
            List[Dict]: Lista de diccionarios con la información del monitor (nombre, id).
        """
        monitores = []
        i = 0
        display_device = DISPLAY_DEVICEW()
        display_device.cb = ctypes.sizeof(display_device)

        while user32.EnumDisplayDevicesW(None, i, ctypes.byref(display_device), 0):
            # StateFlags 1 significa DISPLAY_DEVICE_ATTACHED_TO_DESKTOP
            if display_device.StateFlags & 1:
                monitores.append({
                    "nombre_dispositivo": display_device.DeviceName,
                    "nombre_amigable": display_device.DeviceString
                })
            i += 1
            
        return monitores

    @staticmethod
    def obtener_resoluciones(nombre_dispositivo: str) -> List[Dict[str, int]]:
        """
        Obtiene todas las combinaciones posibles de resolución y Hz para un monitor específico.
        """
        resoluciones = []
        modos_vistos = set()
        i = 0
        devmode = DEVMODEW()
        devmode.dmSize = ctypes.sizeof(devmode)

        while user32.EnumDisplaySettingsW(nombre_dispositivo, i, ctypes.byref(devmode)):
            ancho = devmode.dmPelsWidth
            alto = devmode.dmPelsHeight
            hz = devmode.dmDisplayFrequency
            bpp = devmode.dmBitsPerPel

            # Solo nos interesan las resoluciones de 32 bits (color verdadero)
            if bpp == 32:
                modo = (ancho, alto, hz)
                if modo not in modos_vistos:
                    modos_vistos.add(modo)
                    resoluciones.append({
                        "ancho": ancho,
                        "alto": alto,
                        "hz": hz
                    })
            i += 1

        # Ordenar resoluciones de mayor a menor (primero ancho, luego alto, luego hz)
        resoluciones.sort(key=lambda x: (x["ancho"], x["alto"], x["hz"]), reverse=True)
        return resoluciones

    @staticmethod
    def obtener_resolucion_actual(nombre_dispositivo: str) -> Optional[Dict[str, int]]:
        """
        Obtiene la resolución y Hz actuales de un monitor específico.
        """
        devmode = DEVMODEW()
        devmode.dmSize = ctypes.sizeof(devmode)
        
        exito = user32.EnumDisplaySettingsW(nombre_dispositivo, ENUM_CURRENT_SETTINGS, ctypes.byref(devmode))
        if exito:
            return {
                "ancho": devmode.dmPelsWidth,
                "alto": devmode.dmPelsHeight,
                "hz": devmode.dmDisplayFrequency
            }
        return None

    @staticmethod
    def cambiar_resolucion(nombre_dispositivo: str, ancho: int, alto: int, hz: int) -> bool:
        """
        Intenta aplicar la resolución y Hz especificados en un monitor dado.
        """
        devmode = DEVMODEW()
        devmode.dmSize = ctypes.sizeof(devmode)
        
        # Primero poblamos la estructura con la configuración actual
        user32.EnumDisplaySettingsW(nombre_dispositivo, ENUM_CURRENT_SETTINGS, ctypes.byref(devmode))
        
        # Sobrescribimos los valores necesarios
        devmode.dmPelsWidth = ancho
        devmode.dmPelsHeight = alto
        devmode.dmDisplayFrequency = hz
        devmode.dmDisplayFixedOutput = DMDFO_STRETCH
        devmode.dmFields = DM_PELSWIDTH | DM_PELSHEIGHT | DM_DISPLAYFREQUENCY | DM_DISPLAYFIXEDOUTPUT

        # CDS_UPDATEREGISTRY hace el cambio de forma dinámica pero temporal (hasta reiniciar) si no se guarda en el registro.
        # Aquí usamos CDS_UPDATEREGISTRY para que el juego lo reconozca de inmediato.
        resultado = user32.ChangeDisplaySettingsExW(
            nombre_dispositivo,
            ctypes.byref(devmode),
            None,
            CDS_UPDATEREGISTRY,
            None
        )

        return resultado == DISP_CHANGE_SUCCESSFUL

    @staticmethod
    def categorizar_resoluciones(resoluciones: List[Dict[str, int]]) -> Dict[str, List[Dict[str, int]]]:
        """
        Agrupa una lista de resoluciones por su relación de aspecto.
        """
        categorias = {
            "16:9": [],
            "16:10": [],
            "4:3": [],
            "5:4": [],
            "Otras": []
        }

        for res in resoluciones:
            ancho = res["ancho"]
            alto = res["alto"]
            ratio = ancho / alto

            # Manejo de aproximaciones flotantes para aspect ratios
            if math.isclose(ratio, 16/9, rel_tol=0.01):
                categorias["16:9"].append(res)
            elif math.isclose(ratio, 16/10, rel_tol=0.01):
                categorias["16:10"].append(res)
            elif math.isclose(ratio, 4/3, rel_tol=0.01):
                categorias["4:3"].append(res)
            elif math.isclose(ratio, 5/4, rel_tol=0.01):
                categorias["5:4"].append(res)
            else:
                categorias["Otras"].append(res)
                
        # Filtrar categorías vacías para no ensuciar la interfaz
        return {k: v for k, v in categorias.items() if len(v) > 0}
