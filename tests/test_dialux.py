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
T = modulo("tahoma", RAIZ / "vm" / "tahoma.py")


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
        self.assertEqual(t.count("/mnt/mac/"), 0)
        self.assertIn("hostPort: 5911", t)


    def test_finder_solo_lectura_y_solo_si_se_activa(self):
        m = D.montajes({"proyectos": "/Users/x/DIALux", "finder": True})
        self.assertEqual([x["writable"] for x in m], [True, False, False, False])
        self.assertEqual(len(D.montajes({"proyectos": "/Users/x/DIALux"})), 1)


class Traer(unittest.TestCase):
    def test_copia_sin_reemplazar(self):
        with tempfile.TemporaryDirectory() as d:
            p, o = Path(d, "DIALux"), Path(d, "Obra")
            o.mkdir()
            f = o / "Plan\u0303o: 1.IFC"
            f.write_text("a")
            self.assertEqual(D.traer(f, p), ("Pla\u00f1o_ 1.IFC", True))
            self.assertEqual(D.traer(f, p), ("Pla\u00f1o_ 1.IFC", True))
            f.write_text("b")
            self.assertEqual(D.traer(f, p), ("Pla\u00f1o_ 1 (2).IFC", True))
            self.assertEqual((p / "Pla\u00f1o_ 1.IFC").read_text(), "a")
            self.assertEqual(sorted(x.suffix for x in p.iterdir()), [".IFC", ".IFC"])

    def test_los_que_ya_estan_no_se_copian(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "sub").mkdir()
            Path(d, "sub", "a.evo").write_text("x")
            self.assertEqual(D.traer(d + "/sub/a.evo", d), ("sub/a.evo", False))

    def test_rechaza_otros(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.exe").write_text("x")
            for mala in ("a.exe", "no.evo", "."):
                with self.assertRaises(D.Fallo, msg=mala):
                    D.traer(os.path.join(d, mala), d + "/p")


class Pantalla(unittest.TestCase):
    def test_misma_forma_con_tope(self):
        self.assertEqual(D.ajustar_pantalla(1920, 1080), "1920x1080")
        self.assertEqual(D.ajustar_pantalla(1470, 956), "1470x956")
        self.assertEqual(D.ajustar_pantalla(2560, 1440), "1920x1080")
        w, h = map(int, D.ajustar_pantalla(3440, 1440).split("x"))
        self.assertLessEqual(w * h, 1920 * 1080)
        self.assertAlmostEqual(w / h, 3440 / 1440, places=1)

    def test_config_antigua_pasa_a_auto_y_la_elegida_se_respeta(self):
        with tempfile.TemporaryDirectory() as d:
            antes, D.CONFIG = D.CONFIG, Path(d) / "config.json"
            try:
                D.CONFIG.write_text('{"resolucion": "1920x1080", "memoria_gb": 6}')
                self.assertEqual((D.cargar()["resolucion"], D.cargar()["memoria_gb"]), ("auto", 6))
                D.CONFIG.write_text('{"resolucion": "2560x1440"}')
                self.assertEqual(D.cargar()["resolucion"], "2560x1440")
                D.CONFIG.write_text('{"resolucion": "1920x1080", "version": 2}')
                self.assertEqual(D.cargar()["resolucion"], "1920x1080")
            finally:
                D.CONFIG = antes


class Carpeta(unittest.TestCase):
    def test_solo_carpetas_concretas(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ("Documents/Obra ñ", "Library/x", ".ssh"):
                (Path(d) / n).mkdir(parents=True)
            self.assertTrue(D.validar_carpeta(d + "/Documents/Obra ñ", d).endswith("Obra ñ"))
            os.symlink(d + "/.ssh", d + "/truco")
            for mala in (d, "/", "/etc", d + "/Library/x", d + "/.ssh", d + "/truco", d + "/noexiste"):
                with self.assertRaises(D.Fallo, msg=mala):
                    D.validar_carpeta(mala, d)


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


def fuente():
    """Fuente mínima con las tablas head y maxp, y las sumas de control bien puestas."""
    head, maxp = bytearray(56), bytearray(32)
    d = bytearray(struct.pack(">IHHHH", 0x10000, 2, 32, 1, 0))
    for n, t, p in ((b"head", head, 44), (b"maxp", maxp, 100)):
        d += struct.pack(">4sIII", n, 0, p, len(t))
    d += head + maxp
    struct.pack_into(">I", d, 44 + 8, (0xB1B0AFBA - sumar(d)) & 0xffffffff)
    return bytes(d)


def sumar(d):
    return sum(struct.unpack(">%dI" % (len(d) // 4), d)) & 0xffffffff


class Tahoma(unittest.TestCase):
    def test_corrige_una_vez_y_mantiene_las_sumas(self):
        a = fuente()
        b = T.corregir(a)
        self.assertEqual(struct.unpack_from(">H", b, 100 + 26)[0], 1)
        self.assertEqual(struct.unpack_from(">I", b, 28 + 4)[0], sumar(b[100:132]))
        self.assertEqual(sumar(b), 0xB1B0AFBA)
        self.assertIsNone(T.corregir(b))

    def test_archivos(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ("tahoma.ttf", "tahomabd.ttf"):
                Path(d, n).write_bytes(fuente())
            self.assertEqual([T.main(True, d), T.main(False, d), T.main(True, d)], [1, 0, 0])
            self.assertEqual(sorted(os.listdir(d)), ["tahoma.ttf", "tahomabd.ttf"])


if __name__ == "__main__":
    unittest.main()
