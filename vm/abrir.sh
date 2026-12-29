#!/bin/bash
# Uso: abrir.sh ANCHOxALTO [--red]
case "$1" in *[!0-9x]*|"") R=1920x1080;; *) R=$1;; esac
if ! pgrep -u dlx -x Xvnc >/dev/null; then
  P=$(mktemp); tr -d '\n' < ~/.vncpass.txt | vncpasswd -f > "$P"; sudo install -o dlx -m 600 "$P" /home/dlx/.vncpass; rm -f "$P"
  # RemapKeys: la tecla Option del Mac llega como Alt y se perdían @, # y similares; pasa a ser AltGr
  sudo setsid runuser -u dlx -- Xvnc :1 -RemapKeys '0xffe9->0xfe03,0xffea->0xfe03,0xffe7->0xfe03,0xffe8->0xfe03' -geometry "$R" -depth 24 -localhost yes -SecurityTypes VncAuth -PasswordFile /home/dlx/.vncpass \
    -BlacklistThreshold 1000 -AlwaysShared </dev/null >/tmp/xvnc.log 2>&1 &
  for i in $(seq 20); do [ -S /tmp/.X11-unix/X1 ] && break; sleep 0.5; done
  sudo setsid runuser -u dlx -- env DISPLAY=:1 HOME=/home/dlx openbox </dev/null >/dev/null 2>&1 &
  # Portapapeles entre el Mac y DIALux
  if command -v vncconfig >/dev/null; then sudo setsid runuser -u dlx -- env DISPLAY=:1 vncconfig -nowin </dev/null >/dev/null 2>&1 & fi
  sleep 1
fi
setsid bash /opt/dialux-mac/aislado.sh $2 bash /opt/dialux-mac/ejecutar.sh </dev/null >/dev/null 2>&1 &
sleep 2
