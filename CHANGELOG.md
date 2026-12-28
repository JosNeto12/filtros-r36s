# Cambios

La versión está en `ports/filtros/VERSION`. Se usa `mayor.menor.arreglo`.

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
