# CS2 Resolution Switcher

CS2 Resolution Switcher es una herramienta ligera y eficiente diseñada específicamente para jugadores de Counter-Strike 2. Permite cambiar automáticamente la resolución de tu pantalla y la intensidad de los colores (Vibrance/Gamma) **solo cuando el juego está abierto**, restaurando tu escritorio a la normalidad al cerrarlo o minimizarlo.

Olvídate de jugar en 4:3 estirado y tener que sufrir un escritorio deformado o colores saturados al navegar por internet.

## Características Principales

- **Cambio Automático de Resolución**: Juega en tu resolución competitiva favorita (ej. 1280x960 4:3) y vuelve a tu resolución nativa (ej. 1920x1080) automáticamente.
- **Integración Vibrance (Color/Gamma)**: Aumenta la saturación de los colores de forma nativa a través de la API de Windows cuando juegas para mejorar la visibilidad, sin depender de drivers de NVIDIA o AMD.
- **Soporte Multi-Idioma (i18n)**: Disponible en Español, Inglés, Francés y Portugués.
- **Modo Silencioso**: Puede configurarse para arrancar automáticamente con Windows e iniciar minimizado en la bandeja del sistema.
- **Notificaciones OSD**: HUD de notificaciones sin bordes que te avisa de forma elegante cuando la resolución se ha aplicado con éxito.
- **Modo de Prueba Seguro**: Prueba tu configuración de pantalla de manera segura con una ventana que evita que te quedes atrapado en una resolución no soportada.

## Instalación

Tienes dos opciones para usar CS2 Resolution Switcher:

### Opción 1: Versión Portable (No requiere instalación)
1. Ve a la página de [Releases](../../releases).
2. Descarga `CS2ResSwitcher_Portable.exe`.
3. Guárdalo donde prefieras y ejecútalo.

### Opción 2: Instalador Persistente
1. Ve a la página de [Releases](../../releases).
2. Descarga `CS2ResSwitcher_Setup.exe`.
3. Ejecuta el instalador, el cual creará los accesos directos y añadirá el programa a tu PC de forma permanente.

## ¿Cómo funciona?

1. Al abrir la aplicación por primera vez, detectará automáticamente la resolución actual de tu monitor.
2. Selecciona la resolución y tasa de refresco (Hz) que deseas utilizar en **Counter-Strike 2**.
3. Deja el programa abierto (o minimizado en la bandeja). 
4. Abre CS2. ¡La magia sucederá sola! Al cerrar el juego, tu PC volverá a su estado original.

## Compilación desde el código fuente

Si deseas compilar la aplicación por ti mismo:

1. Clona el repositorio:
   ```bash
   git clone https://github.com/FabriCTD/cs2-res-switcher.git
   cd cs2-res-switcher
   ```
2. Crea un entorno virtual e instala los requerimientos (PySide6, win32api, etc).
3. Asegúrate de tener tu icono en `assets/icon.ico`.
4. Ejecuta el script de compilación (requiere `PyInstaller`):
   ```bash
   .\compilar.bat
   ```
5. Si deseas generar el instalador, utiliza Inno Setup para compilar el archivo `instalador.iss`.

## Autor

Desarrollado por **FabriCTD** - [Sitio Web](https://fabrictd.com)

## Licencia MIT

Este proyecto es de uso libre para la comunidad de CS2.
