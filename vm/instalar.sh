#!/bin/bash
# Como dlx y sin red: extrae el instalador oficial y monta DIALux en Wine. Se puede repetir.
set -euo pipefail
W=~/dl/trabajo; C=$WINEPREFIX/drive_c; A="$C/Program Files/DIAL GmbH/DIALux"
rm -rf "$W"
echo "  · Extrayendo y verificando archivos"
python3 -I /opt/dialux-mac/extraer.py ~/dl/instalador.exe "$W"
echo "  · Preparando Wine"
WINEDLLOVERRIDES="mscoree,mshtml=" WINEDEBUG=-all DISPLAY= timeout -k 5 180 wineboot -i >/dev/null 2>&1 || { echo "Wine no se pudo iniciar"; exit 1; }
wineserver -w
mkdir -p "$A/PlugIns" "$C/Program Files/dotnet/x64" "$C/ProgramData/DIAL GmbH/DIALux/OemCache"
echo "  · .NET 8 y Visual C++"
# msiexec no es fiable aquí: los MSI se extraen con msitools
for f in "$W"/net/*.msi; do msiextract -C "$W/net/out" "$f" >/dev/null; done
D=$(find "$W/net/out" -type d -path '*/shared' | head -1); cp -r "$(dirname "$D")/." "$C/Program Files/dotnet/x64/"
for f in "$W"/vc/packages/*_amd64/*.msi; do msiextract -C "$W/vc/out" "$f" >/dev/null; done
echo "  · DIALux"
cp -r "$W/files/AppFolder/." "$A/"
cp -r "$W/files/ApplicationDataFolderCommon/." "$C/ProgramData/"
mkdir -p "$C/ProgramData/DIAL GmbH/DIALux/Config"
cp -r "$W/files/OemConfigFolder/." "$C/ProgramData/DIAL GmbH/DIALux/Config/"
for d in "$A" "$A/x64"; do for f in "$W"/vc/out/System64/{vcruntime,msvcp,concrt,vcomp}140*.dll; do [ -e "$d/$(basename "$f")" ] || cp "$f" "$d/"; done; done
cp "$A"/Media/Fonts/*.?tf "$C/windows/Fonts/"
timeout -k 5 60 wine reg import /opt/dialux-mac/registro.reg >/dev/null 2>&1
echo "  · Licencia incluida por DIALux"
cd "$W/setup"
timeout -k 5 90 wine DIALuxLicenseInstaller.exe dlx_license.v2c 2>&1 | grep -q "completed successfully" || { echo "El instalador de licencia de DIALux no terminó bien"; exit 1; }
echo "  · Servicio de DIALux (informes)"
bash /opt/dialux-mac/servicio.sh "$W/setup/dcfsetup.exe"
# Carpeta Documentos de Windows = carpeta de proyectos del Mac
U=$(find "$C/users" -mindepth 1 -maxdepth 1 -type d ! -name Public | head -1)
[ -L "$U/Documents" ] && rm "$U/Documents"; [ -d "$U/Documents" ] && rmdir "$U/Documents" 2>/dev/null || true
[ -e "$U/Documents" ] || ln -s /home/dlx/Proyectos "$U/Documents"
timeout -k 5 60 wine 'C:\Program Files\dotnet\x64\dotnet.exe' --list-runtimes 2>/dev/null | grep -q WindowsDesktop || { echo ".NET no responde"; exit 1; }
wineserver -k || true
cd ~; rm -rf ~/dl
echo "  · DIALux instalado"
