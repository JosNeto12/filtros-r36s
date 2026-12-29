# Filtros R36S

[![versión](https://img.shields.io/badge/versión-0.13.0_beta-5b6cff)](CHANGELOG.md) [![licencia](https://img.shields.io/badge/licencia-MIT-lightgrey)](LICENSE)

**Español** · [English](README.en.md)

Elige cómo se ve cada consola en tu R36S, con vista previa y sin salir a los menús de RetroArch. Incluye una barra de volumen y brillo, y un menú para el botón de encendido.

![Menú principal](docs/centro.png) ![Filtros de Super Nintendo](docs/filtros.png)

> **Beta.** Funciona completa en un clon de R36S con ArkOS (placa R36S-V12) y está probada en PC con RetroArch 1.18 y 1.22. Falta probarla en más modelos: respalda tu micro SD antes de instalar y [cuéntanos cómo te fue](../../issues/new/choose).

## Qué hace

### Centro de Filtros
- **Menú principal:** tus consolas en cuadrícula, con su ícono y el filtro que tiene cada una. Entras a una y cambias su filtro ahí.
- **Configuración:** idioma, qué consolas mostrar y quitar todos los filtros de una vez.
- **Idiomas:** español, inglés, portugués, francés, chino y japonés.
- **Colores:** toma los del tema que tengas puesto en EmulationStation, claro u oscuro.
- **15 sistemas:** Game Boy, Game Boy Color, Game Boy Advance, NES, Super Nintendo, Mega Drive, Neo Geo, Arcade, Master System, Game Gear, PlayStation, PC Engine, Neo Geo Pocket Color, WonderSwan Color y Atari Lynx. Muestra los que tienen juegos, o todos si lo cambias en Configuración.
- **Filtros propios:** 12 paletas para Game Boy, y color de pantalla, rejilla LCD, scanlines y televisor de tubo para los demás.
- **Filtros de RetroArch:** encuentra los `.glslp` y los `.glsl` sueltos que tengas, aunque sean caseros, y marca los que agregues después. De los 625 de la [colección oficial](https://github.com/libretro/glsl-shaders) funcionan 529; el resto usa funciones que el chip de la consola no tiene.
- **Lo que ya tenías:** muestra el filtro que usaba cada consola y no lo cambia hasta que guardes otro.
- **Velocidad:** mide los milisegundos de cada filtro y avisa si puede ir lento.
- **Juegos verticales de arcade:** conservan su forma y el efecto sigue el giro de la imagen.
- **Tamaño:** píxel perfecto, alto o ancho completo, o pantalla completa.

![Con un tema claro](docs/claro.png) ![En japonés](docs/japones.png)

![Los sistemas con filtros distintos](docs/consolas.png)

![Lista de filtros](docs/lista.png) ![Arcade vertical](docs/arcade.png)

### Extras (opcionales)
- **Barra de volumen y brillo** encima del juego, sin tocar el emulador.
- **Botón de encendido:** un toque deja la consola en reposo; mantenerlo 2 segundos pausa el juego y abre un menú con Reposo, Apagar y Cancelar.

![Barra de volumen](docs/barra.png) ![Menú de encendido](docs/apagado.png)

<sub>Las dos últimas imágenes son montajes hechos con los gráficos reales.</sub>

### Conectar a la PC
Convierte la consola en una memoria USB para copiar juegos sin sacar la micro SD.

![Conectar a la PC](docs/conectar.png)

1. Abre **Ports > Conectar a la PC** y conecta un cable USB **de datos** al puerto **OTG**.
2. Copia lo que quieras. La PC solo ve la partición de juegos, y no se puede jugar mientras tanto.
3. Al terminar, **expulsa la unidad en la PC**. La consola vuelve sola al menú.

Funciona en un clon de R36S con ArkOS y kernel 5.10. En otros modelos puede que el puerto no lleve datos. Necesita la carpeta `ports/filtros`. Si algo falla, el registro queda en `tools/R36S/usb_log.txt`.

## Requisitos
- R36S o clon con **ArkOS** o un derivado, y pantalla de 640×480.
- RetroArch con `video_driver = "gl"`, que es lo normal en ArkOS.
- Para los extras: **kernel 5.6 o más nuevo**. Con uno anterior, el volumen sale como mensaje de texto y el menú de encendido no se abre. Puedes verlo con `uname -r`.

## Instalación
1. Descarga el zip de [Releases](../../releases).
2. Copia `ports` y `tools` a la partición de juegos de la micro SD y acepta combinar.
3. En la consola, abre **Ports > Filtros**.
4. Si quieres los extras, abre una vez **Ports > Instalar barra de volumen** y reinicia. También instala el menú de encendido.

## Controles

En el menú principal: **A** abre la consola, **START** abre Configuración y **B** sale. Dentro de una consola:

| Botón | Acción |
|---|---|
| L1 / R1 | Cambiar de consola |
| Cruceta | Moverse y cambiar valores |
| A | Abrir la lista de filtros |
| X | Ocultar el panel |
| Y | Cambiar de escena |
| START | Guardar |
| SELECT | Quitar el filtro de esa consola |
| B | Volver al menú |

El filtro se aplica al abrir el siguiente juego.

## Agregar filtros
Copia archivos `.glslp` con sus carpetas, o `.glsl` sueltos, en `ports/filtros/extra` o en la carpeta de shaders de RetroArch. Salen la próxima vez que abras la lista.

Los `.slangp` y `.cgp` no sirven con el video `gl` de ArkOS; la app dice cuántos encontró.

## Desinstalar
- **Filtros:** en la app, **Configuración > Quitar todos los filtros**. Si ya tenías una configuración propia, se restaura. Después borra `ports/Filtros.sh` y `ports/filtros`.
- **Extras:** abre **Opciones > Tools > R36S > Quitar mejoras** y reinicia.

## Si algo falla
**[Reporta un error o manda una sugerencia](../../issues/new/choose)** (necesitas una cuenta de GitHub). Ayudan mucho estos archivos, si existen:
- `ports/filtros/error.txt` y `ports/filtros/salida.txt`
- `tools/R36S/barra_log.txt` y `tools/R36S/mejoras_log.txt`

Revísalos antes de publicarlos.

## Cómo funciona
- **Filtros:** la app está en Python con SDL2 y OpenGL ES, sin instalar nada más. Guarda un preset y un ajuste por carpeta de juegos en la configuración de RetroArch, y antes respalda los que ya tuvieras como `.antes`.
- **Barra y menú:** se dibujan en una capa aparte de la pantalla (DRM), usando un momento la conexión del programa que está al frente.
- **Botón:** el servicio lo toma en exclusiva. Si el servicio se cierra, el sistema lo recupera.

| Carpeta | Contenido |
|---|---|
| `ports`, `tools` | Lo que se copia a la consola |
| `arte` | Programas que generan las escenas, los íconos y la fuente |
| `pruebas` | Pruebas para PC |

## Sistemas que faltan
- **Se pueden agregar:** Atari 2600, 5200 y 7800, MSX, ColecoVision, SG-1000, Super Game Boy y Virtual Boy.
- **Poco viables:** Nintendo 64, Dreamcast, Saturn y PSP ya exigen mucho al chip. Nintendo DS no usa RetroArch, así que estos filtros no le aplican.

## Traducir
Los textos de la app están en `ports/filtros/textos.py`. Agrega tu idioma a `IDIOMAS` y una columna en cada texto. La fuente solo lleva las letras que se usan: ejecuta `python3 arte/escenas.py fuente` para volver a generarla. El menú de encendido se traduce en `arte/inicio_y_menu.py`. El francés, el chino y el japonés no los ha revisado todavía una persona que los hable; las correcciones son bienvenidas.

## Licencia
Código y dibujos: [MIT](LICENSE). Fuentes Outfit y Noto Sans CJK: [SIL OFL 1.1](ports/filtros/OFL.txt). No incluye juegos, BIOS ni filtros de otros autores. Los nombres de consolas pertenecen a sus dueños y este proyecto no está afiliado con ellos.

Hecho por [JosNeto12](https://github.com/JosNeto12) con ayuda de Claude.
