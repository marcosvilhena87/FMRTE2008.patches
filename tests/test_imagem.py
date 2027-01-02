import json
import os
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from tools.verificar import COLUNAS, analisar, comparar, contar

ROOT = Path(__file__).resolve().parents[1]


class Leitor(unittest.TestCase):
    def test_imagem_desconhecida(self):
        for dados in (b"", b"MZ", bytes(649728)):
            with self.assertRaisesRegex(ValueError, "desconhecida"):
                analisar(dados)

    def test_operandos(self):
        for codigo, total in [("2b 00 2a", 2), ("fe 01 2a", 2),
                              ("45 01000000 00000000 2a", 2), ("20 00000000 2a", 2)]:
            self.assertEqual(contar(bytes.fromhex(codigo), Counter()), total)

    def test_salto_interno_ao_operando(self):
        with self.assertRaises(ValueError):
            contar(bytes.fromhex("2b ff 2a"), Counter())

    def test_referencia_divergente(self):
        with tempfile.TemporaryDirectory() as pasta:
            p = Path(pasta) / "ref.csv"
            p.write_text(",".join(COLUNAS) + "\n1,0x0,sem RVA,0,0,0,\n", encoding="utf8")
            with self.assertRaisesRegex(ValueError, "RID 1"):
                comparar([["1", "0x1", "sem RVA", "0", "0", "0", ""]], p)

    @unittest.skipUnless(os.getenv("FMRTE_EXE"), "Defina FMRTE_EXE para integração")
    def test_original(self):
        p = Path(os.environ["FMRTE_EXE"])
        dados = p.read_bytes()
        esperado = json.loads((ROOT / "docs/imagem.json").read_text(encoding="utf8"))
        self.assertEqual(json.loads(json.dumps(analisar(dados))), esperado)
        for i in (0, 600, len(dados)-1):
            copia = bytearray(dados)
            copia[i] ^= 1
            with self.assertRaisesRegex(ValueError, "desconhecida"):
                analisar(copia)
        self.assertEqual(dados, p.read_bytes())
