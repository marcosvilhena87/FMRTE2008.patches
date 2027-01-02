"""Execução parcial dos bytes CIL sobre objetos simulados, sem Windows ou FM."""
from copy import deepcopy
from itertools import product
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.a05 import FINAL, PLANO
from tools.patches import backup_de, executar, preparar
from tools.verificar import analisar, resumo

MANIFESTO = Path(__file__).resolve().parents[1] / "patches/PT-A05-lab.json"
# Campos Player e respectivos campos de ponteiro nos subobjetos
PONTEIROS = {738:694, 737:703, 741:871, 742:897}


def jogador(base, estado):
    p = {729:base, 743:[base]}
    for campo, ptr in PONTEIROS.items():
        p[campo] = {ptr:base+campo, "valor":base*2}
    for bit, campo in enumerate((739, 740)):
        p[campo] = (base, campo) if estado & (1 << bit) else None
    return p


def trecho(b, inicio, fim, atual, locais, banco):
    # Os construtores produzem instâncias privadas. As chamadas contratuais
    # registram o receptor. Não se simula a implementação nativa do jogo.
    pilha, chamadas = ([locais[0]] if inicio == 30 else []), []
    pc = inicio
    while pc < fim:
        op = b[pc]
        pc += 1
        if op in (0x28, 0x7b, 0x7d, 0x6f, 0x73):
            token = int.from_bytes(b[pc:pc+4], "little")
            pc += 4
            if op != 0x28 and token >> 24 != (4 if op in (0x28, 0x7b, 0x7d) else 6):
                raise AssertionError("Token inválido")
            rid = token & 0xffffff
        if op == 0:
            continue
        if op == 0x79:
            if b[pc:pc+4] != bytes.fromhex("0400001b") or type(pilha[-1]) is not int:
                raise AssertionError("unbox")
            pc += 4
        elif op == 0x12:
            pilha.append(locais[b[pc]])
            pc += 1
        elif op == 0x28 and rid == 254 and token >> 24 == 10:
            pass  # par representado pela chave
        elif op == 0x28 and rid == 780:
            pilha.append(banco['indices'][pilha.pop()])
        elif op == 0x16:
            pilha.append(0)
        elif op == 0x0b:
            locais[1] = pilha.pop()
        elif op in (0x2b,0x2e,0x32,0x33):
            delta = int.from_bytes(b[pc:pc+1], 'little', signed=True)
            pc += 1
            if op == 0x2b:
                pc += delta
            else:
                y,x = pilha.pop(),pilha.pop()
                if {0x2e:x==y, 0x32:x<y, 0x33:x!=y}[op]:
                    pc += delta
        elif op == 0x7a:
            if pilha != [None]:
                raise AssertionError('Pilha de erro')
            raise ValueError('Veto CIL')
        elif op == 0x6f and rid == 723:
            pilha.append(pilha.pop()[734])
        elif op == 2:
            pilha.append(atual)
        elif op == 0x14:
            pilha.append(None)
        elif op in (7, 8, 9):
            pilha.append(locais[op-6])
        elif op in (12, 13):
            locais[op-10] = pilha.pop()
        elif op == 0x73 and rid == 744:
            pilha.append(deepcopy(banco[pilha.pop()]))
        elif op == 0x7b:
            pilha.append(pilha.pop()[rid])
        elif op == 0x7d:
            v = pilha.pop()
            pilha.pop()[rid] = v
        elif op == 0x6f and rid in (721, 654, 790):
            pilha.append(pilha.pop()[{721:729, 654:694, 790:871}[rid]])
        elif op == 0x6f and rid in (722, 655, 791):
            v = pilha.pop()
            pilha.pop()[{722:729, 655:694, 791:871}[rid]] = v
        elif op == 0x2c:
            salto = int.from_bytes(b[pc:pc+1], "little", signed=True)
            pc += 1
            if pilha.pop() in (None, 0):
                pc += salto
        elif op == 0x6f and rid == 357:
            chamadas.append(pilha.pop())
        else:
            raise AssertionError((pc-1, op))
        if len(pilha) > 4:
            raise AssertionError("maxstack")
    if pilha or pc != fim:
        raise AssertionError("Saída inválida")
    return chamadas


class Receita(unittest.TestCase):
    def test_manifesto(self):
        self.assertEqual(json.loads(MANIFESTO.read_text(encoding="utf8")), PLANO)
        for invalido in (dict(PLANO, resultado=None), dict(PLANO, extra=1),
                         dict(PLANO, versao=5.0)):
            with self.assertRaisesRegex(ValueError, "Receita A05"):
                preparar(b"", invalido)


@unittest.skipUnless(os.getenv("FMRTE_EXE"), "Defina FMRTE_EXE")
class Laboratorio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe = Path(os.environ["FMRTE_EXE"])
        cls.b = cls.exe.read_bytes()
        cls.c = {}
        analisar(cls.b, corpos=cls.c)
        cls.novo, cls.rel = preparar(cls.b, PLANO)
        cls.pos, cls.antes, _ = cls.c[1085]
        cls.depois = cls.novo[cls.pos:cls.pos+940]

    def contratos(self, p):
        return trecho(self.c[749][1], 0xae, 0xd4, p, {}, {})

    def test_original_e_edicao_normal(self):
        for estado in range(4):
            origem = jogador(1000, estado)
            esperadas = [origem[k] for k in (740, 739) if origem[k] is not None]
            self.assertEqual(self.contratos(origem), esperadas)
            locais = {1:2000}
            trecho(self.antes, 0x31, 0xfc, {1068:origem}, locais, {2000:jogador(2000, 3)})
            self.assertIs(locais[3], origem)
            self.assertEqual(self.contratos(locais[3]), esperadas)

    def test_dois_destinos(self):
        for estados in product(range(4), repeat=3):
            banco = {k:jogador(k, s) for k, s in zip((1000, 2000, 3000), estados)}
            origem = deepcopy(banco[1000])
            for destino in (2000, 3000):
                locais = {1:destino}
                trecho(self.depois, 0x31, 0xfc, {1068:origem}, locais, banco)
                p = locais[3]
                self.assertEqual(self.contratos(p), [])
                self.assertEqual((p[739], p[740]), (None, None))
                self.assertEqual(p[729], destino)
                self.assertEqual(locais[2], banco[destino])
                self.assertEqual(p[743], banco[destino][743])
                for campo, ptr in PONTEIROS.items():
                    self.assertEqual(p[campo][ptr], destino+campo)
                    self.assertEqual(p[campo]["valor"], 2000)
                    p[campo]["valor"] = -1  # descartar a primeira cópia alterada
                self.assertEqual(origem, banco[1000])

    def test_limites(self):
        self.assertEqual(resumo(self.novo), FINAL)
        self.assertEqual(len(self.novo), len(self.b))
        alterados = {i-self.pos for i,(a,b) in enumerate(zip(self.b,self.novo)) if a!=b}
        self.assertEqual(len(alterados), 85)
        self.assertTrue(alterados <= set(range(0x38,0x65)) | set(range(0x7b,0x8c)) |
                        set(range(0xa2,0xb3)) | set(range(0xc9,0xda)))
        with self.assertRaises(ValueError):
            preparar(self.novo, PLANO)

    def test_reversao(self):
        with TemporaryDirectory() as d:
            a, r = Path(d)/"a", Path(d)/"r"
            executar("aplicar", self.exe, MANIFESTO, a)
            self.assertEqual(a.read_bytes(), self.novo)
            executar("reverter", a, MANIFESTO, r)
            self.assertEqual(r.read_bytes(), self.b)
            backup_de(a).write_bytes(self.novo)
            with self.assertRaises(ValueError):
                executar("reverter", a, MANIFESTO, Path(d)/"recusado")

    def test_exclusoes_sem_reintroducao(self):
        # Inspecionar o switch, os três stfld e os quinze setters no original.
        b = self.depois
        self.assertEqual(b[0x127:0x12c], bytes.fromhex("450f000000"))
        alvos = [0x168 + int.from_bytes(b[j:j+4], "little", signed=True)
                 for j in range(0x12c, 0x168, 4)]
        self.assertEqual(len(set(alvos)), 15)
        self.assertTrue(all(0x16d <= a < 0x2e0 for a in alvos))
        campos = []
        for il in sorted(self.c[1085][2]):
            if not 0x16d <= il < 0x2e0:
                continue
            rid = int.from_bytes(b[il+1:il+3], "little")
            if b[il] == 0x7d:
                campos.append(rid)
            if b[il] == 0x6f:
                _, metodo, limites = self.c[rid]
                campos.extend(int.from_bytes(metodo[j+1:j+3], "little")
                              for j in limites if metodo[j] == 0x7d)
        self.assertEqual(len(campos), 18)
        self.assertTrue({739, 740}.isdisjoint(campos))
        self.assertEqual(b[0xfc:], self.antes[0xfc:])

    def test_falha_e_releitura(self):
        origem = jogador(1000, 3)
        banco = {2000:jogador(2000, 3)}
        locais = {1:2000}
        with self.assertRaises(KeyError):
            trecho(self.depois, 0x31, 0xfc, {1068:origem}, locais, banco)
        self.assertNotIn(3, locais)
        self.assertEqual(origem, jogador(1000, 3))
        banco[1000] = deepcopy(origem)
        banco[1000][737]["valor"] = 9876
        trecho(self.depois, 0x31, 0xfc, {1068:origem}, locais, banco)
        self.assertEqual(locais[3][737]["valor"], 9876)
        self.assertEqual(self.contratos(locais[3]), [])
        self.assertEqual(self.contratos(origem), [(1000,740), (1000,739)])

    def test_sequencia_com_falha_e_mudanca_da_origem(self):
        origem = jogador(1000, 3)
        banco = {k:jogador(k,3) for k in (1000,2000,3000)}
        inicial = deepcopy(banco)
        primeiro = {1:2000}
        trecho(self.depois,0x31,0xfc,{1068:origem},primeiro,banco)
        self.assertEqual(self.contratos(primeiro[3]), [])
        self.assertEqual(banco, inicial)
        # Falha antes do segundo destino. Não presumir rollback do primeiro.
        with self.assertRaises(KeyError):
            trecho(self.depois,0x31,0xfc,{1068:origem},{1:4000},banco)
        self.assertEqual(banco, inicial)
        banco[1000][737]['valor'] = 9001
        banco[1000][739] = (1000, 'novo contrato')
        banco[1000][740] = None
        antes = deepcopy(banco)
        segundo = {1:3000}
        trecho(self.depois,0x31,0xfc,{1068:origem},segundo,banco)
        self.assertEqual(self.contratos(segundo[3]), [])
        self.assertEqual(primeiro[3][737]['valor'], 2000)
        self.assertEqual(segundo[3][737]['valor'], 9001)
        self.assertEqual(banco, antes)
        self.assertEqual(origem, inicial[1000])

    def test_limite_autoclonagem(self):
        # Contraexemplo A03. O piloto não veta a origem como destino.
        origem = jogador(1000,3)
        locais = {1:1000}
        trecho(self.depois,0x31,0xfc,{1068:origem},locais,{1000:origem})
        self.assertEqual(locais[3][729],origem[729])
        self.assertEqual(self.contratos(locais[3]),[])
