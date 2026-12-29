#!/usr/bin/env python3
"""Extrae DIALux evo de su instalador oficial (Setup Factory 9) sin ejecutarlo.

Uso: extraer.py instalador.exe destino
Crea destino/files (programa), /setup (auxiliares), /net y /vc (paquetes de Microsoft).
Cada archivo se comprueba con el CRC-32 que trae el propio instalador.
"""
import lzma
import mmap
import os
import re
import struct
import subprocess
import sys
import zlib
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

FIRMA = bytes.fromhex("e0e0e1e1e2e2e3e3e4e4e5e5e6e6e7e7")


class Formato(Exception):
    pass


def fin_pe(m):
    """Final de la última sección del ejecutable: ahí empiezan los datos añadidos."""
    if m[:2] != b"MZ":
        raise Formato("no es un ejecutable de Windows")
    e = struct.unpack_from("<I", m, 0x3C)[0]
    n, opt = struct.unpack_from("<H", m, e + 6)[0], struct.unpack_from("<H", m, e + 20)[0]
    return max(sum(struct.unpack_from("<II", m, e + 24 + opt + 40 * i + 16)) for i in range(n))


def lzma2(b, tam):
    p = b[0]
    if p > 40 or struct.unpack_from("<q", b, 1)[0] != tam:
        raise Formato("cabecera LZMA2 inválida")
    return lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=[
        {"id": lzma.FILTER_LZMA2, "dict_size": (2 | (p & 1)) << (p // 2 + 11)}]).decompress(b[9:])


def ruta_segura(base, partes):
    if any(p in ("", ".", "..") or "/" in p or "\0" in p for p in partes):
        raise Formato("ruta insegura: %r" % (partes,))
    return os.path.join(base, *partes)


def escribir(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "wb") as f:
        f.write(datos)


def auxiliares(m, destino):
    """irsetup.exe, lua y la lista de archivos auxiliares. Devuelve (irsetup.dat, posición final)."""
    o = fin_pe(m)
    if m[o:o + 16] != FIRMA:
        raise Formato("no es un instalador Setup Factory 9; ¿es otra versión de DIALux?")
    o += 26
    for _ in range(2):
        o += 8 + struct.unpack_from("<q", m, o)[0]
    n, o, dat = struct.unpack_from("<i", m, o)[0], o + 4, None
    if not 0 < n < 500:
        raise Formato("lista de auxiliares inválida")
    for _ in range(n):
        nombre = m[o:o + 264].split(b"\0")[0].decode("cp1252")
        tam, crc = struct.unpack_from("<qI", m, o + 264)
        o += 280
        b = m[o:o + tam]
        o += tam
        d = lzma2(b, struct.unpack_from("<q", b, 1)[0])
        if zlib.crc32(d) != crc:
            raise Formato("CRC incorrecto en " + nombre)
        escribir(ruta_segura(destino, [nombre]), d)
        if nombre == "irsetup.dat":
            dat = d
    if dat is None:
        raise Formato("falta irsetup.dat")
    return dat, o


# Fin de cada ficha: condiciones, paquetes opcionales, tamaño comprimido, CRC y marca
FIN = re.compile(rb"\x04None(?:\0\0|[\x01-\x09]\0(?:[\x01-\x40][ -~]{1,64}?){1,9}?)\0(.{6}\0\0)(.{4})[\0\1]\x0c\x80", re.S)


def tabla(d):
    """Lista de archivos del programa, en el mismo orden en que están guardados."""
    def cadena(p):
        n = d[p]
        p += 1
        if n == 255:
            n = struct.unpack_from("<H", d, p)[0]
            p += 2
        return d[p:p + n].decode("cp1252"), p + n
    i = d.find(b"CSetupFileData")
    p = d.find(b".\\SetupFiles", i) - 1
    if i < 0 or p < 0:
        raise Formato("no encuentro la tabla de archivos")
    fichas = []
    while True:
        m = FIN.search(d, p)
        if not m:
            break
        q, campos = p, []
        for _ in range(5):
            s, q = cadena(q)
            campos.append(s)
        destino = None
        for y in range(q + 1, m.start()):
            if d[y] == 37 and re.fullmatch(rb"%[A-Za-z]+%[^\0-\x1f]*", d[y:y + d[y - 1]]):
                destino = d[y:y + d[y - 1]].decode("cp1252")
                break
        if destino is None:
            raise Formato("ficha sin destino: " + campos[1])
        fichas.append({"nombre": campos[1], "destino": destino, "tam": struct.unpack_from("<q", d, q + 3)[0],
                       "ctam": struct.unpack("<q", m.group(1))[0], "crc": struct.unpack("<I", m.group(2))[0]})
        sig = re.search(rb".[.A-Z]:?\\", d[m.end():m.end() + 64], re.S)
        if not sig:
            break
        p = m.end() + sig.start()
    return fichas


def leer(m, o, f):
    b = m[o:o + f["ctam"]]
    if f["ctam"] == f["tam"] and zlib.crc32(b) == f["crc"]:
        return b
    v = lzma2(b, f["tam"])
    if zlib.crc32(v) != f["crc"]:
        raise Formato("CRC incorrecto en " + f["nombre"])
    return v


def inicio_datos(m, f, p):
    clave = struct.pack("<q", f["tam"])
    while True:
        p = m.find(clave, p)
        if p < 0:
            raise Formato("no encuentro los datos del programa")
        try:
            leer(m, p - 1, f)
            return p - 1
        except (Formato, lzma.LZMAError):
            p += 1


def paquetes(m, desde, hasta, destino):
    """Contenedores CAB de los instaladores WiX incluidos (.NET y Visual C++)."""
    cabs, p = [], desde
    while True:
        p = m.find(b"MSCF\0\0\0\0", p, hasta)
        if p < 0:
            break
        tam = struct.unpack_from("<I", m, p + 8)[0]
        if m[p + 24:p + 26] == b"\x03\x01" and p + tam <= hasta:
            cabs.append((p, tam))
            p += tam
        else:
            p += 4
    dirs = []
    for i, (p, tam) in enumerate(cabs):
        d = os.path.join(destino, "cab%d" % i)
        os.makedirs(d)
        escribir(d + ".cab", m[p:p + tam])
        subprocess.run(["cabextract", "-q", "-d", d, d + ".cab"], check=True)
        os.remove(d + ".cab")
        dirs.append(d)
    hechos = set()
    for ux, datos in zip(dirs, dirs[1:]):
        try:
            raiz = ET.parse(os.path.join(ux, "0")).getroot()
        except (OSError, ET.ParseError):
            continue
        carga = [e for e in raiz.iter() if e.tag.endswith("}Payload") and e.get("SourcePath") and e.get("FilePath")]
        nombres = " ".join(e.get("FilePath").lower() for e in carga)
        tipo = "net" if "windowsdesktop-runtime" in nombres else "vc" if "vc_runtime" in nombres else None
        if not tipo:
            continue
        for e in carga:
            o = ruta_segura(datos, e.get("SourcePath").split("\\"))
            if os.path.isfile(o):
                r = ruta_segura(os.path.join(destino, tipo), e.get("FilePath").split("\\"))
                os.makedirs(os.path.dirname(r), exist_ok=True)
                os.replace(o, r)
                hechos.add(tipo)
    if hechos != {"net", "vc"}:
        raise Formato("faltan los paquetes de .NET o Visual C++")


def main(exe, destino):
    os.makedirs(destino)
    with open(exe, "rb") as fh:
        m = mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ)
        dat, fin = auxiliares(m, os.path.join(destino, "setup"))
        fichas = tabla(dat)
        if len(fichas) < 100:
            raise Formato("solo se reconocieron %d archivos" % len(fichas))
        o = ini = inicio_datos(m, fichas[0], fin)
        for f in fichas:
            f["pos"] = o
            o += f["ctam"]
        paquetes(m, fin, ini, destino)

        def extraer(f):
            _, carpeta, resto = f["destino"].split("%", 2)
            partes = [carpeta] + [x for x in resto.split("\\") if x] + [f["nombre"]]
            escribir(ruta_segura(os.path.join(destino, "files"), partes), leer(m, f["pos"], f))
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(extraer, fichas))
    print("    %d archivos extraídos, todos con CRC correcto" % len(fichas))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--auxiliares":  # solo la carpeta "setup", sin el programa
        with open(sys.argv[2], "rb") as fh:
            auxiliares(mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ), sys.argv[3])
        sys.exit()
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        main(*sys.argv[1:])
    except (Formato, lzma.LZMAError, struct.error) as e:
        sys.exit("No se pudo extraer el instalador: %s" % e)
