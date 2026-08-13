from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, 
    QPushButton, QGroupBox, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import Qt
from nucleo.gestor_pantalla import GestorPantalla

class PestanaPrincipal(QWidget):
    """
    Pestaña principal de la aplicación.
    Permite seleccionar el monitor, la resolución objetivo y forzar el cambio manualmente.
    Muestra el estado actual del proceso CS2.
    """
    def __init__(self, configuracion, tr):
        super().__init__()
        self.configuracion = configuracion
        self.tr = tr
        self.resoluciones_cache = []
        self._inicializar_ui()
        self._cargar_monitores()

    def _inicializar_ui(self):
        layout_principal = QVBoxLayout()
        layout_principal.setSpacing(15)

        # --- Grupo: Estado de CS2 ---
        grupo_estado = QGroupBox(self.tr("group_status"))
        layout_estado = QHBoxLayout()
        
        lbl_titulo_estado = QLabel(self.tr("lbl_cs2_title"))
        self.lbl_estado = QLabel(self.tr("lbl_status_stopped"))
        self.lbl_estado.setObjectName("lbl_estado_error") # Estilo rojo por defecto
        
        layout_estado.addWidget(lbl_titulo_estado)
        layout_estado.addWidget(self.lbl_estado)
        layout_estado.addStretch()
        grupo_estado.setLayout(layout_estado)
        layout_principal.addWidget(grupo_estado)

        # --- Grupo: Configuración CS2 ---
        grupo_cs2 = QGroupBox(self.tr("group_cs2_config"))
        layout_cs2 = QVBoxLayout()
        layout_cs2.setSpacing(10)

        # Fila 1: Selección de Monitor
        fila_monitor = QHBoxLayout()
        lbl_monitor = QLabel(self.tr("lbl_monitor"))
        self.combo_monitor = QComboBox()
        self.combo_monitor.currentIndexChanged.connect(self._al_cambiar_monitor)
        fila_monitor.addWidget(lbl_monitor)
        fila_monitor.addWidget(self.combo_monitor, stretch=1)
        layout_cs2.addLayout(fila_monitor)

        # Fila 2: Relación de Aspecto
        fila_ratio = QHBoxLayout()
        lbl_ratio = QLabel(self.tr("lbl_format"))
        self.combo_ratio = QComboBox()
        self.combo_ratio.currentIndexChanged.connect(self._al_cambiar_ratio)
        fila_ratio.addWidget(lbl_ratio)
        fila_ratio.addWidget(self.combo_ratio, stretch=1)
        layout_cs2.addLayout(fila_ratio)

        # Fila 3: Resolución
        fila_res = QHBoxLayout()
        lbl_res = QLabel(self.tr("lbl_res"))
        self.combo_res = QComboBox()
        self.combo_res.currentIndexChanged.connect(self._al_cambiar_resolucion)
        fila_res.addWidget(lbl_res)
        fila_res.addWidget(self.combo_res, stretch=1)
        layout_cs2.addLayout(fila_res)

        # Fila 4: Hz
        fila_hz = QHBoxLayout()
        lbl_hz = QLabel(self.tr("lbl_hz"))
        self.combo_hz = QComboBox()
        self.combo_hz.currentIndexChanged.connect(self._guardar_configuracion)
        fila_hz.addWidget(lbl_hz)
        fila_hz.addWidget(self.combo_hz, stretch=1)
        layout_cs2.addLayout(fila_hz)

        grupo_cs2.setLayout(layout_cs2)
        layout_principal.addWidget(grupo_cs2)

        # --- Botones de Acción ---
        layout_botones = QHBoxLayout()
        layout_botones.addStretch() # Empujar a la derecha
        
        self.btn_aplicar_cs2 = QPushButton(self.tr("btn_test_res"))
        self.btn_aplicar_cs2.setObjectName("btn_accion_primaria")
        self.btn_aplicar_cs2.setMinimumWidth(200) # Hacerlo más ancho
        
        layout_botones.addWidget(self.btn_aplicar_cs2)
        
        layout_principal.addLayout(layout_botones)
        
        # Espaciador final
        espaciador = QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding)
        layout_principal.addItem(espaciador)

        self.setLayout(layout_principal)

    def actualizar_estado(self, esta_corriendo):
        if esta_corriendo:
            self.lbl_estado.setText(self.tr("lbl_status_running"))
            self.lbl_estado.setObjectName("lbl_estado_ok")
        else:
            self.lbl_estado.setText(self.tr("lbl_status_stopped"))
            self.lbl_estado.setObjectName("lbl_estado_error")
        # Forzar re-evaluación del estilo
        self.lbl_estado.style().unpolish(self.lbl_estado)
        self.lbl_estado.style().polish(self.lbl_estado)

    def _cargar_monitores(self):
        """Carga la lista de monitores físicos disponibles en el sistema."""
        self.combo_monitor.blockSignals(True)
        self.combo_monitor.clear()
        
        monitores = GestorPantalla.obtener_monitores()
        monitor_guardado = self.configuracion.get("Pantalla", "monitor_cs2", "")
        
        idx_seleccionar = 0
        for i, m in enumerate(monitores):
            nombre = m["nombre_dispositivo"]
            amigable = m["nombre_amigable"]
            self.combo_monitor.addItem(f"{nombre} - {amigable}", nombre)
            if nombre == monitor_guardado:
                idx_seleccionar = i
                
        if self.combo_monitor.count() > 0:
            self.combo_monitor.setCurrentIndex(idx_seleccionar)
            
        self.combo_monitor.blockSignals(False)
        self._al_cambiar_monitor()

    def _al_cambiar_monitor(self):
        """Al cambiar el monitor, se cargan sus resoluciones disponibles."""
        nombre_dispositivo = self.combo_monitor.currentData()
        if not nombre_dispositivo:
            return
            
        self.resoluciones_cache = GestorPantalla.obtener_resoluciones(nombre_dispositivo)
        categorias = GestorPantalla.categorizar_resoluciones(self.resoluciones_cache)
        
        self.combo_ratio.blockSignals(True)
        self.combo_ratio.clear()
        for ratio in categorias.keys():
            self.combo_ratio.addItem(ratio)
        self.combo_ratio.blockSignals(False)
        
        # Pre-seleccionar la categoría "4:3" si existe, ya que es común en CS2
        idx_43 = self.combo_ratio.findText("4:3")
        if idx_43 >= 0:
            self.combo_ratio.setCurrentIndex(idx_43)
        elif self.combo_ratio.count() > 0:
            self.combo_ratio.setCurrentIndex(0)
            
        self._al_cambiar_ratio()

    def _al_cambiar_ratio(self):
        """Filtra y muestra resoluciones basadas en el aspect ratio seleccionado."""
        ratio_seleccionado = self.combo_ratio.currentText()
        if not ratio_seleccionado:
            return
            
        categorias = GestorPantalla.categorizar_resoluciones(self.resoluciones_cache)
        resoluciones_ratio = categorias.get(ratio_seleccionado, [])
        
        # Extraer resoluciones únicas (sin contar Hz)
        res_unicas = {}
        for r in resoluciones_ratio:
            clave = f'{r["ancho"]}x{r["alto"]}'
            if clave not in res_unicas:
                res_unicas[clave] = {"ancho": r["ancho"], "alto": r["alto"]}
                
        self.combo_res.blockSignals(True)
        self.combo_res.clear()
        
        ancho_guardado = self.configuracion.get_int("Pantalla", "ancho_cs2", 1280)
        alto_guardado = self.configuracion.get_int("Pantalla", "alto_cs2", 960)
        res_str_guardada = f"{ancho_guardado}x{alto_guardado}"
        
        idx_seleccionar = 0
        for i, (clave, res) in enumerate(res_unicas.items()):
            self.combo_res.addItem(clave, res)
            if clave == res_str_guardada:
                idx_seleccionar = i
                
        if self.combo_res.count() > 0:
            self.combo_res.setCurrentIndex(idx_seleccionar)
            
        self.combo_res.blockSignals(False)
        self._al_cambiar_resolucion()

    def _al_cambiar_resolucion(self):
        """Muestra los Hz disponibles para la resolución seleccionada."""
        res_seleccionada = self.combo_res.currentData()
        if not res_seleccionada:
            return
            
        ancho = res_seleccionada["ancho"]
        alto = res_seleccionada["alto"]
        
        hz_disponibles = [r["hz"] for r in self.resoluciones_cache if r["ancho"] == ancho and r["alto"] == alto]
        # Eliminar duplicados y ordenar de mayor a menor
        hz_disponibles = sorted(list(set(hz_disponibles)), reverse=True)
        
        self.combo_hz.blockSignals(True)
        self.combo_hz.clear()
        
        hz_guardado = self.configuracion.get_int("Pantalla", "hz_cs2", 144)
        idx_seleccionar = 0
        
        for i, hz in enumerate(hz_disponibles):
            self.combo_hz.addItem(f"{hz} Hz", hz)
            if hz == hz_guardado:
                idx_seleccionar = i
                
        if self.combo_hz.count() > 0:
            self.combo_hz.setCurrentIndex(idx_seleccionar)
            
        self.combo_hz.blockSignals(False)
        self._guardar_configuracion()

    def _guardar_configuracion(self):
        """Guarda la configuración seleccionada en memoria."""
        if self.combo_monitor.count() == 0 or self.combo_res.count() == 0 or self.combo_hz.count() == 0:
            return
            
        monitor = self.combo_monitor.currentData()
        res = self.combo_res.currentData()
        hz = self.combo_hz.currentData()
        
        if monitor and res and hz:
            self.configuracion.set("Pantalla", "monitor_cs2", monitor)
            self.configuracion.set("Pantalla", "ancho_cs2", res["ancho"])
            self.configuracion.set("Pantalla", "alto_cs2", res["alto"])
            self.configuracion.set("Pantalla", "hz_cs2", hz)
            self.configuracion.guardar()
