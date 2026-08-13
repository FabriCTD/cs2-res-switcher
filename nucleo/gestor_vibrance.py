import ctypes
from ctypes import wintypes

# Definición de estructuras y carga de librerías Win32
gdi32 = ctypes.windll.gdi32
user32 = ctypes.windll.user32

class GestorVibrance:
    """
    Gestiona el nivel de color/gamma de la pantalla utilizando SetDeviceGammaRamp.
    NOTA: Esto altera el Gamma (brillo/contraste de canales RGB) como una alternativa
    universal a la Vibrancia Digital (que requeriría dependencias específicas de NVIDIA/AMD).
    """
    def __init__(self):
        # Para restaurar el estado original
        self.gamma_original = self._obtener_gamma_actual()

    def _obtener_hdc(self):
        """Obtiene el contexto de dispositivo (HDC) principal."""
        return user32.GetDC(None)

    def _liberar_hdc(self, hdc):
        """Libera el contexto de dispositivo."""
        user32.ReleaseDC(None, hdc)

    def _obtener_gamma_actual(self):
        """Lee el Gamma Ramp actual del sistema."""
        hdc = self._obtener_hdc()
        if not hdc:
            return None

        # El GammaRamp es un array de 3 (R, G, B) x 256 WORDs
        ramp = (wintypes.WORD * 256 * 3)()
        
        exito = gdi32.GetDeviceGammaRamp(hdc, ctypes.byref(ramp))
        self._liberar_hdc(hdc)
        
        if exito:
            return ramp
        return None

    def aplicar_vibrance(self, nivel_porcentaje: int):
        """
        Aplica un nivel simulado de vibrance (basado en gamma).
        nivel_porcentaje: de 50 (normal) a 100 (muy saturado/brillante).
        """
        hdc = self._obtener_hdc()
        if not hdc:
            return False

        # Limitamos el porcentaje entre 50 y 100
        nivel_porcentaje = max(50, min(100, nivel_porcentaje))
        
        # Factor base: 50% = 1.0 (Sin cambios), 100% = 1.5 (Aumento)
        factor = 1.0 + ((nivel_porcentaje - 50) / 100.0)

        ramp = (wintypes.WORD * 256 * 3)()
        
        for i in range(256):
            # Aplicamos una curva simple
            valor = int(i * factor)
            valor = max(0, min(255, valor))
            
            # El valor real debe ser de 16-bits (0-65535)
            valor_16 = valor * 256
            
            ramp[0][i] = valor_16 # R
            ramp[1][i] = valor_16 # G
            ramp[2][i] = valor_16 # B

        exito = gdi32.SetDeviceGammaRamp(hdc, ctypes.byref(ramp))
        self._liberar_hdc(hdc)
        return bool(exito)

    def restaurar_original(self):
        """Restaura los colores al estado en que estaban al iniciar el programa."""
        if self.gamma_original:
            hdc = self._obtener_hdc()
            if hdc:
                gdi32.SetDeviceGammaRamp(hdc, ctypes.byref(self.gamma_original))
                self._liberar_hdc(hdc)
