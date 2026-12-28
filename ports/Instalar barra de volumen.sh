#!/bin/bash
# Se abre UNA sola vez. Pone la barra de volumen y brillo, el menu del boton de encendido, quita el video de inicio
# y guarda los scripts ya usados en Opciones > Tools > R36S.
main() {
P="$(cd "$(dirname "$0")" && pwd)"; R="$PRUEBA"; S=sudo; [ -n "$R" ] && S=
H="${PRUEBA_TOOLS:-/roms/tools}/R36S"; mkdir -p "$H"; LOG="$H/mejoras_log.txt"; mal=0
$S chmod 666 /dev/tty1 2>/dev/null; [ -w /dev/tty1 ] && printf '\033c' > /dev/tty1
di() { echo "$1" >> "$LOG"; echo "$1"; [ -w /dev/tty1 ] && printf '%s\n' "$1" > /dev/tty1; }
echo "== barra $(cat "$P/filtros/VERSION" 2>/dev/null) $(date)" >> "$LOG"
poner() { $S mkdir -p "$(dirname "$2")" && $S cp "$1" "$2.nuevo" && cmp -s "$1" "$2.nuevo" && $S chmod "$3" "$2.nuevo" && $S mv -f "$2.nuevo" "$2"; }
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
# 1. avisos
cat > "$T/u" <<'U'
[Unit]
Description=Barra de volumen, brillo y menu de encendido (R36S)

[Service]
ExecStart=/usr/bin/python3 /usr/local/bin/r36s_avisos.py
Nice=10
Restart=always
RestartSec=15
ExecStopPost=-/bin/sh -c 'kill -CONT $(cat /run/r36s_parado) 2>/dev/null; rm -f /run/r36s_parado'

[Install]
WantedBy=multi-user.target
U
if [ -f "$P/filtros/barra/r36s_avisos.py" ] && poner "$P/filtros/barra/r36s_avisos.py" "$R/usr/local/bin/r36s_avisos.py" 755 && poner "$P/filtros/barra/r36s_boton.py" "$R/usr/local/bin/r36s_boton.py" 644 && poner "$P/filtros/barra/menu.zip" "$R/usr/local/share/r36s/menu.zip" 644 && poner "$T/u" "$R/etc/systemd/system/r36s_avisos.service" 644; then
  E="$R/usr/local/etc/avisos_r36s"
  for c in "$R/home/ark/.config/retroarch/retroarch.cfg" "$R/home/ark/.config/retroarch32/retroarch.cfg"; do
    [ -f "$c" ] || continue
    for k in network_cmd_enable menu_enable_widgets; do
      v="$(sed -n -E "s|^$k = \"([a-z]+)\".*|\1|p" "$c" | head -1)"
      [ "$v" = true ] && continue
      if [ -n "$v" ]; then sed -i -E "s|^$k = .*|$k = \"true\"|" "$c"; else echo "$k = \"true\"" >> "$c"; fi
      echo "$k ${v:-false} $c" >> "$T/e"
    done
  done
  [ -f "$T/e" ] && [ ! -f "$E" ] && { $S mkdir -p "$(dirname "$E")"; $S cp "$T/e" "$E"; }
  $S systemctl daemon-reload >> "$LOG" 2>&1; $S systemctl enable r36s_avisos.service >> "$LOG" 2>&1; $S systemctl restart r36s_avisos.service >> "$LOG" 2>&1
  sleep ${ESPERA:-3}
  if systemctl is-active --quiet r36s_avisos.service; then di "Barra de volumen y menu de encendido: puestos"; else mal=1; di "La barra no arranco; detalle en mejoras_log.txt"; $S journalctl -u r36s_avisos.service -n 25 --no-pager >> "$LOG" 2>&1; fi
else mal=1; di "ERROR al copiar la barra"; fi
# 2. video de inicio: el menu lo volvia a pedir aunque estuviera desactivado
if [ -f "$R/etc/systemd/system/play-video.service" ] && [ -f "$R/usr/local/etc/optimizado_r36s" ]; then
  printf '[Unit]\nConditionPathExists=!/usr/local/etc/optimizado_r36s\n' > "$T/v"
  poner "$T/v" "$R/etc/systemd/system/play-video.service.d/r36s.conf" 644 && $S systemctl daemon-reload >> "$LOG" 2>&1 && di "Video de inicio: se omite al encender" || { mal=1; di "ERROR con el video de inicio"; }
fi
# 3. datos para revisar
{ for b in /usr/local/bin/retroarch /usr/local/bin/retroarch32 /opt/retroarch/bin/retroarch /opt/retroarch/bin/retroarch32; do [ -f "$b" ] && echo "$b $(grep -c SHOW_MSG "$b")"; done
  timeout 5 /usr/local/bin/retroarch --version 2>&1 | head -3
  grep -hE '^(video_driver|video_font_enable|menu_enable_widgets|network_cmd_enable|auto_overrides_enable|auto_shaders_enable|aspect_ratio_index|global_core_options|rgui_config_directory) ' "$R"/home/ark/.config/retroarch/retroarch.cfg
  grep -hE '^gambatte_gb_(colorization|internal)' "$R"/home/ark/.config/retroarch/retroarch-core-options.cfg; ls "$R"/home/ark/.config/retroarch/config
  echo "- boton"; for f in pause.sh finish.sh quickmode.sh; do echo "## $f"; cat "/usr/local/bin/$f"; done; grep -E '^(N|H|B: KEY)' /proc/bus/input/devices; cat /sys/class/graphics/fb0/{bits_per_pixel,virtual_size}
  for f in /sys/class/rtc/rtc*/{name,date,time} /sys/class/backlight/*/{brightness,max_brightness}; do echo "$f $(cat "$f")"; done; } >> "$LOG" 2>&1
# 4. ordenar
for f in 'Arreglar sonido.sh' 'Optimizar.sh' 'Bateria de color.sh' 'Crear Categorias.sh' 'Quitar Categorias.sh' 'Diagnostico.sh' bateria_log.txt categorias_log.txt sonido_log.txt optimizar_log.txt menu_para_revisar.bin diagnostico_*.txt; do
  for g in "$P"/$f "$P/$f"; do [ -f "$g" ] && [ ! -e "$H/$(basename "$g")" ] && mv "$g" "$H/"; done
done
if [ $mal = 0 ]; then mv -f "$P/Instalar barra de volumen.sh" "$H/" && di "Scripts usados: en Opciones > Tools > R36S"; di "Todo listo. Reinicia la consola."; else di "Algo fallo; no lo borres. Revisa tools/R36S/mejoras_log.txt"; fi
sync; sleep ${ESPERA:-7}
exit $mal
}
main
