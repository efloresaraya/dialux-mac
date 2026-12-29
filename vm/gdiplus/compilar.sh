#!/bin/bash
# Crea gdiplus.dll (x86-64) a partir de medir.c. Solo hace falta para cambiarla: el repo ya la trae.
# Requiere en Ubuntu: apt install gcc-mingw-w64-x86-64-win32 mingw-w64-tools
set -e; cd "$(dirname "$0")"; W=${1:-/usr/lib/wine/aarch64-windows/gdiplus.dll}; T=$(mktemp -d); C=x86_64-w64-mingw32
$C-objdump -p "$W" 2>/dev/null | grep -oE '\b(Gdip[A-Za-z0-9]+|Gdiplus[A-Za-z]+)$' | sort -u > $T/n || true
[ -s $T/n ] || strings "$W" | grep -xE 'Gdip[A-Za-z0-9]+' | sort -u > $T/n
grep -oE '^int WINAPI Gdip[A-Za-z]+' medir.c | sed 's/.* //' > $T/p # las que cambia medir.c
{ echo 'LIBRARY gdiplus_wine.dll'; echo EXPORTS; grep -oE 'wine_[A-Za-z]+' medir.c | sort -u | sed 's/^wine_\(.*\)/wine_\1 == Gdip\1/'; } > $T/w.def
{ echo 'LIBRARY gdiplus.dll'; echo EXPORTS; cat $T/p; grep -vxFf $T/p $T/n | sed 's/.*/& = gdiplus_wine.&/'; } > $T/g.def
$C-dlltool -d $T/w.def -l $T/libw.a
$C-gcc -O2 -Wall -s -shared -nostdlib -Wl,-e,DllMain -Wl,--no-insert-timestamp -o "${2:-gdiplus.dll}" medir.c $T/g.def $T/libw.a -lkernel32
echo "$(wc -l < $T/n) funciones"; rm -r $T
