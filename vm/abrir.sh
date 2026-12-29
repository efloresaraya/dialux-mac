#!/bin/bash
# Uso: abrir.sh ANCHOxALTO --red|'' [archivo de la carpeta de proyectos]   Responde: YA (estaba abierto), LISTO, LENTO (sigue cargando) o FALLO
case "$1" in *[!0-9x]*|"") R=1920x1080;; *) R=$1;; esac
dlx() { sudo runuser -u dlx -- env DISPLAY=:1 HOME=/home/dlx "$@"; }
ventana() { dlx xdotool search --onlyvisible --name 'DIALux' >/dev/null 2>&1; }
proceso() { pgrep -u dlx -f 'DIALux_x64.exe' >/dev/null; }
# Un DIALux a medio cerrar deja procesos sin ventana: antes contaba como abierto y no se veía nada
if proceso; then
  for i in $(seq 20); do ventana && { echo YA; exit; }; proceso || break; sleep 1; done
fi
limpiar() { sudo pkill -9 -u dlx -f 'DIALux_x64\.exe|Dial\.|Dialux\.' ; sudo pkill -u dlx -x wineserver; for i in $(seq 10); do pgrep -u dlx -x wineserver >/dev/null || break; sleep 0.5; done; }
limpiar
# Medidas de texto de los informes como en Windows; si faltara, Wine usa las suyas
sudo bash /opt/dialux-mac/gdiplus/poner.sh || echo "Aviso: los informes pueden perder líneas" >&2
# Letras enteras en los planos de los informes (WP1, X, Y)
sudo python3 -I /opt/dialux-mac/tahoma.py || echo "Aviso: algunas etiquetas de los planos pueden salir cortadas" >&2
# La resolución solo se fija al arrancar la pantalla
if pgrep -u dlx -x Xvnc >/dev/null && ! pgrep -u dlx -x Xvnc -a | grep -q -- "-geometry $R "; then
  sudo pkill -u dlx -x Xvnc; for i in $(seq 10); do pgrep -u dlx -x Xvnc >/dev/null || break; sleep 0.5; done
fi
if ! pgrep -u dlx -x Xvnc >/dev/null; then
  sudo rm -f /tmp/.X1-lock /tmp/.X11-unix/X1
  P=$(mktemp); tr -d '\n' < ~/.vncpass.txt | vncpasswd -f > "$P"; sudo install -o dlx -m 600 "$P" /home/dlx/.vncpass; rm -f "$P"
  # RemapKeys: la tecla Option del Mac llega como Alt y se perdían @, # y similares; pasa a ser AltGr
  sudo setsid runuser -u dlx -- Xvnc :1 -RemapKeys '0xffe9->0xfe03,0xffea->0xfe03,0xffe7->0xfe03,0xffe8->0xfe03' -geometry "$R" -depth 24 -localhost yes -SecurityTypes VncAuth -PasswordFile /home/dlx/.vncpass \
    -BlacklistThreshold 1000 -AlwaysShared </dev/null 2>&1 | sudo tee /tmp/xvnc.log >/dev/null 2>&1 &
  for i in $(seq 20); do [ -S /tmp/.X11-unix/X1 ] && break; sleep 0.5; done
  sudo setsid runuser -u dlx -- env DISPLAY=:1 HOME=/home/dlx openbox </dev/null >/dev/null 2>&1 &
  # Portapapeles entre el Mac y DIALux
  if command -v vncconfig >/dev/null; then sudo setsid runuser -u dlx -- env DISPLAY=:1 vncconfig -nowin </dev/null >/dev/null 2>&1 & fi
  sleep 1
fi
for intento in 1 2; do
  setsid bash /opt/dialux-mac/aislado.sh $2 bash /opt/dialux-mac/ejecutar.sh "$3" </dev/null >/dev/null 2>&1 &
  for i in $(seq 90); do
    sleep 1
    ventana && { echo LISTO; exit; }
    [ "$i" -gt 15 ] && ! proceso && break
  done
  proceso && { echo LENTO; exit; }
  limpiar
done
echo FALLO
