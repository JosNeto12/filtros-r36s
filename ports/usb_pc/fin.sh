#!/bin/bash
# Deja todo como estaba: quita la memoria USB, vuelve a montar los juegos y abre el menu. Se puede repetir sin problema.
T="${USB_T:-/dev/shm/usb_pc}"; L="$T/log.txt"; G="${USB_G:-/sys/kernel/config/usb_gadget/r36s}"
exec >> "$L" 2>&1
echo "- fin $(date +%T)"
if [ -d "$G" ]; then
  echo "" > "$G/UDC"; sleep .3
  echo "" > "$G/functions/mass_storage.0/lun.0/file"
  rm -f "$G/configs/c.1/mass_storage.0"; rmdir "$G/configs/c.1/strings/0x409" "$G/configs/c.1" "$G/functions/mass_storage.0" "$G/strings/0x409" "$G"
fi
[ -f "$T/otg" ] && while read -r f v; do echo "$v" > "$f"; done < "$T/otg"
sync
if [ -f "$T/montajes" ]; then   # origen, destino, en el orden en que estaban
  while read -r d; do
    mountpoint -q "$d" && continue
    for i in 1 2 3; do mount "$d" && break; sleep 1; done
    mountpoint -q "$d" && echo "montado $d" || echo "NO SE MONTO $d"
  done < "$T/montajes"
fi
R="${USB_ROMS:-/roms}"; mountpoint -q "$R" && mkdir -p "$R/tools/R36S" && tail -c 20000 "$L" >> "$R/tools/R36S/usb_log.txt"
[ -n "$USB_PRUEBA" ] && exit 0
systemctl start r36s_avisos.service 2>/dev/null
systemctl start emulationstation.service
