"""PT-P07. Evidência estática e modelo de memória, sem iniciar o editor."""
import csv
import json
import os
import tempfile
import unittest
from itertools import product
from pathlib import Path

from tools.patches import executar, preparar
from tools.verificar import analisar

ROOT = Path(__file__).resolve().parents[1]
PLANO = ROOT / "patches/PT-P07.json"
BUILDS = {"44497": 756, "48774": 755, "52395": 754, "52512": 754}


def tabela(nome):
    with (ROOT / "matriz" / nome).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


MAPA = tabela("PT-P07.csv")
CASOS = tabela("PT-P07-builds.csv")


def il(r, chave):
    return int(r[chave][3:], 16)


def token(valor):
    return int(valor, 16).to_bytes(4, "little")


class Cobertura(unittest.TestCase):
    def test_perfis(self):
        self.assertEqual(len(MAPA), 25)
        self.assertEqual(len(CASOS), 200)
        self.assertCountEqual([(r["build"], r["tipo"], r["propriedade"]) for r in CASOS],
                              product(BUILDS, ["jogador", "híbrido"],
                                      [m["propriedade"] for m in MAPA]))
        self.assertEqual({r["leitura"] for r in MAPA if r["gravacao"] != r["leitura"]},
                         {"48", "49"})


@unittest.skipUnless(os.getenv("FMRTE_EXE"), "Defina FMRTE_EXE")
class Posicoes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = Path(os.environ["FMRTE_EXE"]).read_bytes()
        cls.c = {}
        cls.info = analisar(cls.base, corpos=cls.c)
        cls.saida, _ = preparar(cls.base, json.loads(PLANO.read_text(encoding="utf8")))
        inicio, original, _ = cls.c[845]
        cls.novo = cls.saida[inicio:inicio+len(original)]

    def test_diferenca_independente(self):
        esperado = bytearray(self.base)
        esperado[0x2D3B7], esperado[0x2D3CF] = 0x1F, 0x1E
        self.assertEqual(esperado, self.saida)
        self.assertEqual(sum(a != b for a, b in zip(self.base, self.saida)), 2)
        self.assertEqual([len(self.c[i][2]) for i in (394, 395, 844, 845)], [360, 7, 176, 201])

    def test_vinculos(self):
        fluxo = self.info["fluxos"]
        t = fluxo["#~"]
        mask = int.from_bytes(self.base[t+8:t+16], "little")
        campos = t + 24 + 4*bin(mask).count("1") + 10 + 264*6 + 100*14
        tela = self.c[394][1]
        self.assertEqual(self.c[395][1].hex(), "027bd50100042c0b027bd50100046f4d0300062a")
        for m in MAPA:
            p = il(m, "IL394")
            self.assertEqual(tela[p:p+5], bytes.fromhex("6f6501000a"))
            self.assertEqual(tela[p-16:p-4], bytes.fromhex("725f2c0070027bd501000472"))
            us = fluxo["#US"] + int.from_bytes(tela[p-4:p-1], "little")
            self.assertEqual(self.base[us+1:us+self.base[us]].decode("utf-16le"), m["propriedade"])
            campo = int.from_bytes(tela[p-25:p-22], "little")
            a = campos + (campo-1)*6 + 2
            nome = fluxo["#Strings"] + int.from_bytes(self.base[a:a+2], "little")
            self.assertEqual(self.base[nome:self.base.index(0, nome)].decode(), m["controle"])
            fld = token(m["token_campo"])
            self.assertEqual(self.c[int(m["get"])][1], b"\x02\x7b" + fld + b"\x2a")
            self.assertEqual(self.c[int(m["set"])][1], b"\x02\x03\x7d" + fld + b"\x2a")
        for rid, controle in [(380, 0x19e), (381, 0x1a0), (382, 0x19f)]:
            for p in (0x27, 0x37):
                self.assertEqual(self.c[rid][1][p:p+5], b"\x7b" + (0x04000000+controle).to_bytes(4, "little"))

    def test_rotas(self):
        props = {m["propriedade"]: m for m in MAPA}
        for r in CASOS:
            m = props[r["propriedade"]]
            init = BUILDS[r["build"]]
            self.assertEqual(int(r["inicializador"]), init)
            for k, chave in [("leitura", "token_ler"), ("gravacao", "token_gravar")]:
                j = il(r, "IL_inicia_" + k)
                self.assertEqual(self.c[init][1][j-2:j+5],
                                 bytes([31, int(r[k]), 128]) + token(m[chave]))
                self.assertEqual(r[k], m[k])
            l, g = il(m, "IL844"), il(m, "IL845")
            campo = token(m["token_campo"])
            self.assertEqual(self.c[844][1][l-6:l+10],
                             b"\x7e" + token(m["token_ler"]) + bytes.fromhex("5828550200067d") + campo)
            for corpo, chave in [(self.c[845][1], "token_gravar"), (self.novo, "token_ler")]:
                self.assertEqual(corpo[g-12:g+6], b"\x7e" + token(m[chave]) +
                                 bytes.fromhex("58027b") + campo + bytes.fromhex("285d02000626"))

    def test_ida_e_volta(self):
        offsets = {token(m["token_ler"]): int(m["leitura"]) for m in MAPA}
        def destinos(corpo):
            return {int(m["leitura"]): offsets[corpo[il(m,"IL845")-11:il(m,"IL845")-7]]
                    for m in MAPA}
        antigo, novo = destinos(self.c[845][1]), destinos(self.novo)
        self.assertEqual(set(novo), set(range(28, 53)))
        for centro, direita in product(range(1, 21), repeat=2):
            valores = {i: (i % 20)+1 for i in novo}
            valores.update({47: 7, 48: centro, 49: direita})
            original = {antigo[i]: v for i, v in valores.items()}
            self.assertEqual((original[48], original[49]), (direita, centro))
            for alvo in (None, 47, 48, 49):
                estado = valores.copy()
                if alvo:
                    estado[alvo] = estado[alvo] % 20 + 1
                esperado = estado.copy()
                for _ in range(2):
                    estado = {novo[i]: v for i, v in estado.items()}
                    self.assertEqual(estado, esperado)

    def test_reversao(self):
        with tempfile.TemporaryDirectory() as pasta:
            a, b = Path(pasta)/"teste.exe", Path(pasta)/"volta.exe"
            executar("aplicar", Path(os.environ["FMRTE_EXE"]), PLANO, a)
            self.assertEqual(a.read_bytes(), self.saida)
            executar("reverter", a, PLANO, b)
            self.assertEqual(b.read_bytes(), self.base)
