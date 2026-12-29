#!/bin/bash
cd "$(dirname "$0")" || exit 1
./dialux instalar
echo; read -n 1 -s -r -p "Pulsa una tecla para cerrar."
