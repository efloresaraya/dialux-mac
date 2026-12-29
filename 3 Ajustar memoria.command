#!/bin/bash
cd "$(dirname "$0")" || exit 1
./dialux memoria
echo; read -n 1 -s -r -p "Pulsa una tecla para cerrar."
