#!/bin/bash
# Dentro de la VM: instala Hangover (Wine ARM), Mesa y la pantalla virtual. Se puede repetir.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
V=12.0-rc3; F=hangover_${V}_ubuntu2404_noble_arm64.tar
SHA=e174d6493796dd1a79b2e373700176a3c1a8ee43d0dfaf2e40a1786bda493911
APT="sudo apt-get -y -qq -o Dpkg::Use-Pty=0 -o DPkg::Lock::Timeout=300 -o Acquire::Retries=3 --no-install-recommends"
$APT update >/dev/null
echo "  · Sistema gráfico y utilidades"
$APT install tigervnc-standalone-server tigervnc-tools openbox xdotool imagemagick cabextract msitools bindfs iptables fonts-liberation \
  libgl1 libgl1-mesa-dri libegl1 libglu1-mesa libgnutls30t64 libfreetype6 libfontconfig1 libxcomposite1 libxcursor1 libxi6 libxinerama1 \
  libxrandr2 libxrender1 libxxf86vm1 >/tmp/preparar.log 2>&1 || { tail -20 /tmp/preparar.log; exit 1; }
if ! wine --version 2>/dev/null | grep -q "$V"; then
  echo "  · Hangover $V"
  D=$(mktemp -d); cd "$D"
  curl -fsSL --retry 3 -O "https://github.com/AndreRH/hangover/releases/download/hangover-$V/$F"
  echo "$SHA  $F" | sha256sum -c --quiet || { echo "La huella de Hangover no coincide; no se instala."; exit 1; }
  tar -xf "$F" --no-same-owner; chmod 755 "$D"
  $APT install ./*.deb >>/tmp/preparar.log 2>&1 || { tail -20 /tmp/preparar.log; exit 1; }
  cd /; rm -rf "$D"
fi
# Usuario sin privilegios: DIALux nunca corre con el usuario administrador de la VM
id dlx >/dev/null 2>&1 || sudo useradd -m -s /bin/bash dlx
sudo chmod 700 /home/dlx "$HOME"
sudo install -d -o dlx -g dlx /home/dlx/Proyectos
