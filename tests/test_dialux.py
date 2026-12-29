"""Pruebas rápidas, sin máquina virtual: python3 -m unittest discover tests"""
import importlib.machinery
import importlib.util
import lzma
import os
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True


def modulo(nombre, ruta):
    c = importlib.machinery.SourceFileLoader(nombre, str(ruta))
    m = importlib.util.module_from_spec(importlib.util.spec_from_loader(nombre, c))
    c.exec_module(m)
    return m


D, X = modulo("dialux_cli", RAIZ / "dialux"), modulo("extraer", RAIZ / "vm" / "extraer.py")


def comprimir(b):
    f = [{"id": lzma.FILTER_LZMA2, "dict_size": 1 << 24}]
    return bytes([24]) + struct.pack("<q", len(b)) + lzma.compress(b, lzma.FORMAT_RAW, filters=f)


class Memoria(unittest.TestCase):
    def test_automatica(self):
        self.assertEqual([D.memoria_auto(t) for t in (8, 16, 24, 64)], [4, 8, 12, 16])

    def test_validas(self):
        self.assertEqual(D.validar_memoria("8", 24), 8)
        self.assertEqual(D.validar_memoria("10 GB", 24), 10)
        self.assertEqual(D.validar_memoria("auto", 16), 8)

    def test_rechazadas(self):
        for v in ("2", "22", "-4", "mucho", "", "8; rm"):
            with self.assertRaises(D.Fallo, msg=v):
                D.validar_memoria(v, 24)


class Plantilla(unittest.TestCase):
    def test_solo_comparte_proyectos_y_pantalla(self):
        t = D.plantilla({"memoria_gb": 8, "nucleos": 4, "puerto": 5911, "proyectos": "/Users/x/Años luz"})
        self.assertIn('memory: "8GiB"', t)
        self.assertIn('"/Users/x/Años luz"', t)
        self.assertEqual(t.count("mountPoint"), 1)
        self.assertIn("hostPort: 5911", t)


class Extractor(unittest.TestCase):
    def test_lee_comprimido_y_sin_comprimir(self):
        b = b"luz " * 500
        z = comprimir(b)
        self.assertEqual(X.leer(z, 0, {"nombre": "a", "tam": len(b), "ctam": len(z), "crc": zlib.crc32(b)}), b)
        self.assertEqual(X.leer(b, 0, {"nombre": "a", "tam": len(b), "ctam": len(b), "crc": zlib.crc32(b)}), b)

    def test_detecta_corrupcion(self):
        b = b"luz " * 500
        z = comprimir(b)
        with self.assertRaises(X.Formato):
            X.leer(z, 0, {"nombre": "a", "tam": len(b), "ctam": len(z), "crc": 1})

    def test_rutas_inseguras(self):
        for p in (["..", "x"], ["a/b"], [""], ["x\0"]):
            with self.assertRaises(X.Formato):
                X.ruta_segura("/tmp/x", p)

    def test_archivo_que_no_es_instalador(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.exe")
            Path(p).write_bytes(b"no soy un exe" * 100)
            with self.assertRaises(X.Formato):
                X.main(p, os.path.join(d, "out"))


if __name__ == "__main__":
    unittest.main()
