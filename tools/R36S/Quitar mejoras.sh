#!/bin/bash
# Quita la barra de volumen, el menu del boton de encendido y devuelve el video de inicio.
R="$PRUEBA"; S=sudo; [ -n "$R" ] && S=
E="$R/usr/local/etc/avisos_r36s"
$S systemctl disable --now r36s_avisos.service
[ -f "$E" ] && while read -r k v c; do sed -i -E "s|^$k = .*|$k = \"$v\"|" "$c"; done < "$E"
$S rm -f "$E" "$R/etc/systemd/system/r36s_avisos.service" "$R/usr/local/bin/r36s_avisos.py" "$R/usr/local/bin/r36s_boton.py" "$R/usr/local/share/r36s/menu.zip" "$R/etc/systemd/system/play-video.service.d/r36s.conf"
$S systemctl daemon-reload; sync
$S chmod 666 /dev/tty1 2>/dev/null; echo "Mejoras quitadas. Reinicia la consola." | tee /dev/tty1; sleep ${ESPERA:-5}
