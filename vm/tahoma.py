#!/usr/bin/env python3
"""Con sudo: corrige las letras cortadas (WP1, X, Y) en los planos de los informes.

DIALux dibuja esos textos con Cairo, que pide cada letra a tamaño 1 y luego la amplía. La Tahoma de Wine no trae
instrucciones de ajuste; FreeType, al verlo, la ajusta por su cuenta a píxeles enteros y a tamaño 1 la deforma.
Windows entrega la forma original. Basta declarar en la tabla "maxp" que admite instrucciones (0 -> 1 byte) para que
FreeType no la toque. Los dibujos de las letras no cambian. Se puede repetir sin efecto.
--ver: solo comprueba si ya está corregida."""
import os, struct, sys


def corregir(d):
    d = bytearray(d)
    tablas = {bytes(d[p:p + 4]): p for p in range(12, 12 + 16 * struct.unpack_from(">H", d, 4)[0], 16)}
    entrada = tablas[b"maxp"]
    suma, maxp = struct.unpack_from(">II", d, entrada + 4)
    if struct.unpack_from(">H", d, maxp + 26)[0]:  # maxSizeOfInstructions
        return None
    struct.pack_into(">H", d, maxp + 26, 1)
    struct.pack_into(">I", d, entrada + 4, (suma + 1) & 0xffffffff)
    ajuste = struct.unpack_from(">I", d, tablas[b"head"] + 8)[0] + 8  # checkSumAdjustment
    struct.pack_into(">I", d, ajuste, (struct.unpack_from(">I", d, ajuste)[0] - 2) & 0xffffffff)
    return bytes(d)


def main(ver=False, carpeta="/usr/share/wine/fonts"):
    """Corrige las fuentes; con ver=True solo mira. Devuelve 1 si queda alguna sin corregir."""
    falta = 0
    for nombre in ("tahoma.ttf", "tahomabd.ttf"):
        ruta = os.path.join(carpeta, nombre)
        with open(ruta, "rb") as f:
            nueva = corregir(f.read())
        if nueva and ver:
            falta = 1
        elif nueva:
            with open(ruta + ".nueva", "wb") as f:
                f.write(nueva)
            os.chmod(ruta + ".nueva", 0o644)
            os.replace(ruta + ".nueva", ruta)
    return falta


if __name__ == "__main__":
    sys.exit(main(ver=sys.argv[1:] == ["--ver"]))
