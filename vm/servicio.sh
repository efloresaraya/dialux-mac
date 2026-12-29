#!/bin/bash
# Como dlx y sin red: instala el DIAL Communication Framework que trae el instalador oficial, igual que él ("/S").
# DIALux le pide la lista de fabricantes; si no responde, los informes quedan en blanco sin dar ningún error.
S="$WINEPREFIX/drive_c/Program Files (x86)/DIAL GmbH/DIAL Communication Framework/DialComService.exe"
# Aun en modo silencioso necesita una pantalla: se le da una temporal, sin puerto de red
wineserver -k 2>/dev/null
Xvnc :9 -rfbport -1 -SecurityTypes None -geometry 800x600 -depth 24 >/dev/null 2>&1 & X=$!
trap 'kill $X 2>/dev/null' EXIT
for i in $(seq 20); do [ -S /tmp/.X11-unix/X9 ] && break; sleep 0.5; done
export DISPLAY=:9
cd "$(dirname "$1")" && timeout -k 5 90 wine "$(basename "$1")" /S >/dev/null 2>&1
wineserver -k 2>/dev/null; wineserver -w
[ -s "$S" ] || { echo "No se pudo instalar el servicio de DIALux para los informes"; exit 1; }
