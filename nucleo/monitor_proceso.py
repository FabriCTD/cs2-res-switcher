import time
import psutil
from PySide6.QtCore import QThread, Signal

class MonitorProceso(QThread):
    """
    Hilo dedicado a monitorear la ejecución del proceso objetivo (por defecto cs2.exe).
    Utiliza psutil para escanear de forma eficiente los procesos activos sin bloquear
    la interfaz gráfica.
    """
    
    # Señales emitidas a la interfaz gráfica
    proceso_iniciado = Signal()
    proceso_detenido = Signal()
    estado_actualizado = Signal(bool) # True = Corriendo, False = Detenido

    def __init__(self, nombre_proceso: str = "cs2.exe", intervalo_segundos: int = 2):
        super().__init__()
        self.nombre_proceso = nombre_proceso.lower()
        self.intervalo_segundos = intervalo_segundos
        self.ejecutandose = False
        self._detener = False
        self._proceso_activo = False

    def run(self):
        """
        Ciclo principal del hilo. Comprueba la lista de procesos periódicamente.
        """
        self.ejecutandose = True
        self._detener = False
        
        # Emite el estado inicial (probablemente detenido)
        self.estado_actualizado.emit(self._proceso_activo)
        
        while not self._detener:
            proceso_encontrado = self._buscar_proceso()
            
            if proceso_encontrado and not self._proceso_activo:
                # El proceso acaba de iniciar
                self._proceso_activo = True
                self.proceso_iniciado.emit()
                self.estado_actualizado.emit(True)
            elif not proceso_encontrado and self._proceso_activo:
                # El proceso acaba de terminar
                self._proceso_activo = False
                self.proceso_detenido.emit()
                self.estado_actualizado.emit(False)
                
            # Dormir para evitar saturar el CPU (psutil.process_iter ya es bastante rápido)
            time.sleep(self.intervalo_segundos)
            
        self.ejecutandose = False

    def detener_monitoreo(self):
        """
        Pide al hilo que termine en la próxima iteración del bucle.
        """
        self._detener = True

    def _buscar_proceso(self) -> bool:
        """
        Itera sobre los procesos actuales buscando el ejecutable objetivo.
        Retorna True si lo encuentra, False de lo contrario.
        """
        try:
            # Iteramos con los atributos mínimos necesarios por razones de rendimiento
            for p in psutil.process_iter(['name']):
                if p.info['name'] and p.info['name'].lower() == self.nombre_proceso:
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            # Excepciones comunes al escanear procesos que cambian de estado rápidamente
            pass
        return False
