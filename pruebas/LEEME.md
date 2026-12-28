# Pruebas

- `todos_los_filtros.py`: abre cada filtro de RetroArch con el motor de vista previa y cuenta los que funcionan.
- `barra_drm.py` y `boton_drm.py`: prueban la barra y el menú de encendido con un juego, un botón y un control falsos. **Córrelas como root dentro de una máquina virtual** con el módulo `vkms` (`enable_overlay=1`), no en tu PC: toman la pantalla y crean aparatos de entrada.
- `juego.c`: el juego falso. `gcc -O2 -o pruebas/juego pruebas/juego.c $(pkg-config --cflags --libs libdrm)`
