#!/bin/bash
# Como dlx: abre DIALux. USENLS evita un fallo de la lista de idiomas de .NET con Wine.
export DOTNET_ROOT='C:\Program Files\dotnet\x64' DOTNET_SYSTEM_GLOBALIZATION_USENLS=1
cd "$WINEPREFIX/drive_c/Program Files/DIAL GmbH/DIALux" || exit 1
wine DIALux_x64.exe /Loader:DxLoader > ~/dialux.log 2>&1; echo "codigo de salida: $?" >> ~/dialux.log
