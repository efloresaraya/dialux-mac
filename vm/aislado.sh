#!/bin/bash
# Ejecuta un comando como "dlx": sin sudo, sin red y viendo del Mac solo la carpeta de proyectos.
# Uso: aislado.sh [--red] comando...   --red: solo web (80/443); bloquea el Mac y la red local.
NET=-n; [ "$1" = --red ] && { NET=; shift; }
if [ -z "$NET" ]; then
  set -e
  for T in iptables ip6tables; do
    sudo $T -N DLX 2>/dev/null || sudo $T -F DLX
    sudo $T -C OUTPUT -m owner --uid-owner dlx -j DLX 2>/dev/null || sudo $T -I OUTPUT -m owner --uid-owner dlx -j DLX
    sudo $T -A DLX -o lo -j ACCEPT
  done
  for R in 10.0.0.0/8 172.16.0.0/12 192.168.0.0/16 169.254.0.0/16 100.64.0.0/10; do sudo iptables -A DLX -d $R -j REJECT; done
  sudo iptables -A DLX -p tcp -m multiport --dports 80,443 -j ACCEPT
  sudo iptables -A DLX -j REJECT; sudo ip6tables -A DLX -j REJECT
  set +e
fi
# La carpeta del Mac pertenece a otro usuario; bindfs la presenta como propia de dlx
if ! sudo mountpoint -q /home/dlx/Proyectos; then
  sudo bindfs --force-user=dlx --force-group=dlx --create-for-user="$(id -u)" --create-for-group="$(id -g)" \
    --chown-ignore --chgrp-ignore /mnt/proyectos /home/dlx/Proyectos || echo "Aviso: la carpeta de proyectos no está disponible" >&2
fi
# Si se activó «./dialux finder si»: Escritorio, Documentos y Descargas, solo para leer
for N in Desktop Documents Downloads; do
  D=/home/dlx/Mac/$N
  sudo mountpoint -q "/mnt/mac/$N" || continue
  sudo mountpoint -q "$D" && continue
  sudo install -d -o dlx -g dlx /home/dlx/Mac "$D"
  sudo bindfs -r --force-user=dlx --force-group=dlx "/mnt/mac/$N" "$D" || echo "Aviso: no se ve la carpeta $N del Mac" >&2
done
exec sudo unshare -m $NET bash -c '
  ip link set lo up 2>/dev/null
  mount -t tmpfs -o ro,size=4k tmpfs /mnt/proyectos || exit 1
  [ ! -d /mnt/mac ] || mount -t tmpfs -o ro,size=4k tmpfs /mnt/mac || exit 1
  exec setpriv --reuid dlx --regid dlx --init-groups --no-new-privs --inh-caps=-all env -i HOME=/home/dlx USER=dlx PATH=/usr/bin:/bin \
    LANG=C.UTF-8 DISPLAY=:1 WINEPREFIX=/home/dlx/pfx LIBGL_ALWAYS_SOFTWARE=1 WINEDLLOVERRIDES="mshtml=;gdiplus=n,b" WINEDEBUG=err+all,fixme-all "$@"' _ "$@"
