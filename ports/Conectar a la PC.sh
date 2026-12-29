#!/bin/bash
# Convierte la consola en una memoria USB: la PC ve la particion de juegos sin sacar la micro.
# Usa el puerto OTG y un cable de datos. Todo corre desde la memoria RAM porque la particion se suelta.
main() {
P="$(cd "$(dirname "$0")" && pwd)"; T=/dev/shm/usb_pc
sudo chmod 666 /dev/tty1 2>/dev/null; printf '\033c' > /dev/tty1 2>/dev/null
if [ ! -f "$P/filtros/filtros.py" ] || [ ! -f "$P/usb_pc/usb_pc.py" ]; then
  printf 'Falta la app Filtros o la carpeta usb_pc.\n' > /dev/tty1; sleep 6; exit 1
fi
sudo rm -rf "$T"; mkdir -p "$T/barra" || exit 1
cp "$P"/filtros/*.py "$P"/filtros/fuente.* "$P/filtros/escenas.zip" "$P/filtros/VERSION" "$P"/usb_pc/* "$T/" && cp "$P/filtros/barra/r36s_boton.py" "$T/"
export -p | grep -vE ' (PWD|OLDPWD|SHLVL|HOME|USER|LOGNAME)=' > "$T/entorno.sh"
sudo systemctl reset-failed usb_pc.service 2>/dev/null
# Va como servicio propio: al parar el menu, este script tambien se cierra
sudo systemd-run --unit=usb_pc --collect -p WorkingDirectory=/ -p "ExecStopPost=/bin/bash $T/fin.sh" -p TimeoutStopSec=60 \
  /bin/bash -c ". $T/entorno.sh; cd /; exec python3 -B $T/usb_pc.py" || { printf 'No pude iniciar.\n' > /dev/tty1; sleep 5; }
}
main
