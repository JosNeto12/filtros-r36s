# Cambios

La versión está en `ports/filtros/VERSION`. Se usa `mayor.menor.arreglo`.

## 0.13.0 (28 dic 2026) · beta

- Nuevo menú principal, "Centro de Filtros": las consolas en cuadrícula, con sus íconos. Un punto verde marca las que tienen filtro guardado.
- Nueva sección Configuración: idioma, mostrar todas las consolas o solo las que tienen juegos, y quitar todos los filtros.
- Francés, chino y japonés. En total son seis idiomas, también en "Conectar a la PC" y en el menú de encendido.
- B vuelve al menú. Si hay cambios sin guardar, avisa antes de salir.
- Para tener los idiomas nuevos en el menú de encendido, abre otra vez "Instalar barra de volumen".

## 0.12.0 (28 dic 2026) · beta

- Nuevo port "Conectar a la PC": la consola funciona como memoria USB por el puerto OTG, sin sacar la micro SD. Probado en un clon de R36S.

## 0.11.1 (28 dic 2026) · beta

- Al abrirla por primera vez, quita la app anterior ("Pantalla Game Boy") después de pasar su configuración.

## 0.11.0 (28 dic 2026) · beta

- Muestra el filtro que ya usaba cada consola, con vista previa, y no lo toca hasta que guardes otro. Al quitar, dice a cuál vuelve.
- Detecta los `.glsl` sueltos, que no tienen un `.glslp`. Las piezas de otros filtros no salen en la lista.
- Avisa cuántos filtros son de un formato que la consola no usa (`.slangp` y `.cgp`).
- Avisa si algunos juegos tienen su propio filtro, porque RetroArch les da prioridad.

## 0.10.0 (28 dic 2026) · beta

- Nuevo: Neo Geo (y Neo Geo CD) y Arcade (FBNeo, CPS 1, 2 y 3, MAME), con sus escenas. Ya son 15 sistemas.
- Los juegos verticales de arcade conservan su forma, y los efectos siguen el giro de la imagen.
- Tamaño nuevo en arcade: "La del juego", porque cada juego tiene su propia proporción.
- Arreglado: el filtro de NES no se aplicaba con el emulador FCEUmmod.

## 0.9.1 (28 dic 2026) · beta

- Arreglado: no se detectaban los emuladores extra de ArkOS porque su lista de sistemas trae una línea mal escrita.

## 0.9.0 (28 dic 2026) · beta

Primera versión para compartir. Probada en PC y en una máquina virtual; falta confirmarla en la consola.

- Filtros por consola con vista previa real: 13 sistemas y 3 escenas propias en cada uno.
- Detecta los filtros `.glslp` de RetroArch, marca los nuevos y mide cuántos milisegundos usan.
- Español, inglés y portugués.
- Toma los colores del tema de EmulationStation.
- Pantalla de inicio.
- Barra de volumen y brillo encima del juego.
- Menú de Reposo / Apagar / Cancelar al mantener el botón de encendido 2 segundos.
- Arreglado: la imagen salía corrida a un lado en RetroArch 1.20 o más nuevo.
