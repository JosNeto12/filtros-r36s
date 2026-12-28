# Cambios

La versión está en `ports/filtros/VERSION`. Se usa `mayor.menor.arreglo`.

## 0.9.1 (28 dic 2026) · beta

- Arreglado: no se detectaban los emuladores extra de ArkOS porque su lista de sistemas trae una línea mal escrita. El filtro no se aplicaba si usabas uno de ellos.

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
