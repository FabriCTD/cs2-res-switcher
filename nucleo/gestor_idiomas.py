import os
import json

class GestorIdiomas:
    """
    Gestiona la carga de archivos de idioma y proporciona las traducciones.
    """
    def __init__(self, idioma_code="es"):
        self.idioma_code = idioma_code
        self.traducciones = {}
        self.traducciones_fallback = {}
        
        self.ruta_base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "idiomas")
        
        self._cargar_idioma("es", es_fallback=True)
        if idioma_code != "es":
            self._cargar_idioma(idioma_code, es_fallback=False)
            
    def _cargar_idioma(self, codigo, es_fallback=False):
        ruta_archivo = os.path.join(self.ruta_base, f"{codigo}.json")
        try:
            if os.path.exists(ruta_archivo):
                with open(ruta_archivo, 'r', encoding='utf-8') as f:
                    datos = json.load(f)
                    if es_fallback:
                        self.traducciones_fallback = datos
                        # Si el idioma principal es español, también lo ponemos como principal
                        if self.idioma_code == "es":
                            self.traducciones = datos
                    else:
                        self.traducciones = datos
            else:
                print(f"Advertencia: Archivo de idioma no encontrado: {ruta_archivo}")
        except Exception as e:
            print(f"Error al cargar idioma {codigo}: {e}")

    def tr(self, clave):
        """Devuelve la traducción para la clave dada."""
        if clave in self.traducciones:
            return self.traducciones[clave]
        # Fallback a español
        if clave in self.traducciones_fallback:
            return self.traducciones_fallback[clave]
        # Si no existe en ningún lado, devolver la clave
        return f"[{clave}]"
