import csv
import os
import unittest
from pathlib import Path

from tools.auditar_p0 import REFERENCIA, auditar


class AuditoriaP0(unittest.TestCase):
    def test_cobertura(self):
        with REFERENCIA.open(encoding="utf8") as f:
            pontos = list(csv.DictReader(f))
        with REFERENCIA.with_name("plano.csv").open(encoding="utf8") as f:
            fila = {r["id"] for r in csv.DictReader(f) if r["fila"] == "P0"}
        self.assertEqual({r["id"] for r in pontos}, fila)
        self.assertEqual(len(pontos), 29)
        self.assertEqual(len({(r["rid"], r["IL"]) for r in pontos}), 28)
        for r in pontos:
            op, *token = r["instrução"].split()
            b = bytes.fromhex(r["bytes"])
            self.assertEqual(b[0], {"call":40, "callvirt":111, "pop":38, "stfld":125}[op])
            self.assertEqual(b[1:], int(token[0], 16).to_bytes(4, "little") if token else b"")

    def test_invalido(self):
        with self.assertRaises(ValueError):
            auditar(b"MZ")

    @unittest.skipUnless(os.getenv("FMRTE_EXE"), "Defina FMRTE_EXE")
    def test_original(self):
        original = Path(os.environ["FMRTE_EXE"]).read_bytes()
        resultado = auditar(original)
        self.assertEqual(sum(resultado["descartes"].values()), 262)
        self.assertEqual(sum(resultado["gravadores"].values()), 18)
        with self.assertRaises(ValueError):
            auditar(original[:-1] + bytes([original[-1] ^ 1]))
