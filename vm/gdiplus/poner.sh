#!/bin/bash
# Con sudo: pone la gdiplus.dll corregida en el Windows de Wine (ver medir.c) y al lado la original, como gdiplus_wine.dll.
D=/home/dlx/pfx/drive_c/windows/system32; O=/usr/lib/wine/aarch64-windows/gdiplus.dll; A=$(dirname "$0")
[ -d "$D" ] && [ -s "$O" ] && [ -s "$A/gdiplus.dll" ] || exit 1
T=$(mktemp) || exit 1
# Sin la marca "Wine builtin DLL", Wine acepta la copia con otro nombre
{ head -c 64 "$O"; printf 'Copia de gdiplus'; tail -c +81 "$O"; } > "$T"
cmp -s "$T" "$D/gdiplus_wine.dll" || install -o dlx -g dlx -m 644 "$T" "$D/gdiplus_wine.dll"
cmp -s "$A/gdiplus.dll" "$D/gdiplus.dll" || { rm -f "$D/gdiplus.dll"; install -o dlx -g dlx -m 644 "$A/gdiplus.dll" "$D/gdiplus.dll"; }
rm -f "$T"; [ -s "$D/gdiplus_wine.dll" ] && cmp -s "$A/gdiplus.dll" "$D/gdiplus.dll"
