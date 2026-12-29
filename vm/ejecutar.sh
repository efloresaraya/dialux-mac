#!/bin/bash
# Como dlx: abre DIALux, con un archivo de la carpeta de proyectos si se indica. USENLS evita un fallo de la lista de idiomas de .NET con Wine.
export DOTNET_ROOT='C:\Program Files\dotnet\x64' DOTNET_SYSTEM_GLOBALIZATION_USENLS=1
cd "$WINEPREFIX/drive_c/Program Files/DIAL GmbH/DIALux" || exit 1
# Las ventanas de abrir y guardar empiezan en el Escritorio: ahí se deja a la vista la carpeta del Mac
E=$(dirname "$(find "$WINEPREFIX/drive_c/users" -mindepth 2 -maxdepth 2 -name Desktop ! -path '*/Public/*' | head -1)")/Desktop
[ -d "$E" ] && ln -sfn /home/dlx/Proyectos "$E/Carpeta del Mac"
for P in "Desktop:Escritorio del Mac" "Documents:Documentos del Mac" "Downloads:Descargas del Mac"; do
  [ -d "$E" ] || break
  if mountpoint -q ~/Mac/"${P%%:*}"; then ln -sfn ~/Mac/"${P%%:*}" "$E/${P#*:}"; else rm -f "$E/${P#*:}"; fi
done
ARCHIVO=(); [ -n "$1" ] && ARCHIVO=("C:\\users\\$USER\\Documents\\${1//\//\\}")
# El cálculo corre en otro proceso. Por defecto se comunican con ZeroMQ (sockets AF_UNIX, que Wine no admite)
# y se queda en 0 %. DIALux trae otro modo, tuberías con nombre (0), que sí funciona.
wine reg add 'HKCU\Software\DIAL GmbH\DIALux 5.0\Calculation' /v PipeStreamType /t REG_DWORD /d 0 /f >/dev/null 2>&1
# El servicio de los informes cuenta como caída cada cierre brusco (apagar la máquina, por ejemplo) y con 10 ya no
# arranca: los informes salen en blanco. Al abrir no hay nada en marcha, así que la cuenta empieza de cero.
wine reg delete 'HKCU\Software\DIAL GmbH\DCF\Server' /v TraceCounter /f >/dev/null 2>&1
wine DIALux_x64.exe /Loader:DxLoader "${ARCHIVO[@]}" > ~/dialux.log 2>&1; echo "codigo de salida: $?" >> ~/dialux.log
