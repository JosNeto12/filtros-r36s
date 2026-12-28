#!/bin/bash
# Filtros: elige como se ve cada consola en RetroArch, con vista previa.
P="$(cd "$(dirname "$0")" && pwd)"; D="$P/filtros"; H="$(dirname "$P")/tools/R36S"
sudo chmod 666 /dev/tty1 2>/dev/null
printf '\033c' > /dev/tty1 2>/dev/null
# Logo desde el primer instante, antes de que abra el programa
if [ "$(cat /sys/class/graphics/fb0/bits_per_pixel 2>/dev/null)" = 32 ] && [ "$(cut -d, -f1 /sys/class/graphics/fb0/virtual_size 2>/dev/null)" = 640 ]; then
  printf '\033[?25l' > /dev/tty1 2>/dev/null
  zcat "$D/inicio.fb.gz" 2>/dev/null | sudo tee /dev/fb0 > /dev/null 2>&1
fi
[ -f "$D/error.txt" ] && rm -f "$D/error.txt"
if ! PYTHONDONTWRITEBYTECODE=1 python3 "$D/filtros.py" > "$D/salida.txt" 2>&1; then
  printf 'No pude abrir Filtros / Could not start.\nports/filtros/error.txt\n' > /dev/tty1 2>/dev/null; sleep 6
elif grep -q '"v": 3' "$D/ajustes.json" 2>/dev/null; then
  # La configuracion de "Pantalla Game Boy" (la version anterior) ya se paso a esta app: se quita
  rm -f "$P/Pantalla Game Boy.sh" "$H/Pantalla Game Boy.sh"
  [ -f "$P/pantalla_gb/pantalla_gb.py" ] && rm -rf "$P/pantalla_gb"
fi
printf '\033c' > /dev/tty1 2>/dev/null
