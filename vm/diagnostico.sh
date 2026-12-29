#!/bin/bash
echo "Wine: $(wine --version)"; free -h | sed -n 2p; df -h / | tail -1
echo "Proyectos montados: $(sudo mountpoint -q /home/dlx/Proyectos && echo sí || echo no)"
echo "--- últimas líneas de DIALux"; sudo tail -25 /home/dlx/dialux.log 2>/dev/null | cut -c1-300
