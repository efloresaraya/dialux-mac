#!/bin/bash
echo "Wine: $(wine --version)"; free -h | sed -n 2p; df -h / | tail -1
echo "Proyectos montados: $(sudo mountpoint -q /home/dlx/Proyectos && echo sí || echo no)"
echo "Carpetas de Finder a la vista: $(sudo sh -c 'ls /home/dlx/Mac 2>/dev/null' | while read -r n; do sudo mountpoint -q "/home/dlx/Mac/$n" && printf "%s " "$n"; done)"
echo "Servicio para informes: $(sudo test -s "/home/dlx/pfx/drive_c/Program Files (x86)/DIAL GmbH/DIAL Communication Framework/DialComService.exe" && echo sí || echo no)"
echo "Corrección de texto para informes: $(sudo cmp -s /opt/dialux-mac/gdiplus/gdiplus.dll /home/dlx/pfx/drive_c/windows/system32/gdiplus.dll && echo sí || echo no)"
echo "Letras de los planos corregidas: $(python3 -I /opt/dialux-mac/tahoma.py --ver && echo sí || echo no)"
echo "--- últimas líneas de DIALux"; sudo tail -25 /home/dlx/dialux.log 2>/dev/null | cut -c1-300
