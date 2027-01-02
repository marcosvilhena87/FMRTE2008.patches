"""Auditoria da receita sem importar constantes, modelos ou trechos de test_a05."""
import hashlib
import os
from pathlib import Path
import struct
import tempfile
import unittest

from tools.patches import executar
from tools.verificar import analisar

PLAN = Path(__file__).resolve().parents[1] / 'patches/PT-A05-lab.json'
# Pares (subobjeto, campo) obtidos da semântica das 15 opções, em ordem.
ESPERADO = (((0,725),(0,726)), ((0,727),), ((0,730),(0,728)),
            ((737,717),(737,718)), ((0,738),), ((0,742),), ((0,741),),
            *(( (737,i), ) for i in (715,716,719,720,721,722,713,712)))


def exigir(ok):
    if not ok:
        raise AssertionError("CIL inesperado")


def decodificar(b, corpos):
    exigir(b[0x127:0x12c] == bytes.fromhex('450f000000'))
    inicios = [0x168 + n for n in struct.unpack_from('<15i', b, 0x12c)] + [0x2e0]
    grupos = []
    for pc, fim in zip(inicios, inicios[1:]):
        pilha, pares = [], []
        while pc < fim:
            op = b[pc]
            pc += 1
            if op in (8,9):
                pilha.append((op,))
                continue
            if op in (43,56):
                size = 1 if op == 43 else 4
                exigir(pc+size == fim and fim+int.from_bytes(b[pc:fim],'little',signed=True)==0x2e0)
                pc = fim
                break
            token, = struct.unpack_from('<I',b,pc)
            pc += 4
            rid = token & 0xffffff
            if op == 111:
                exigir(token >> 24 == 6)
                metodo = corpos[rid][1]
                exigir(metodo[-1] == 42 and metodo[:-6] in (b'\x02', b'\x02\x03'))
                op = metodo[-6]
                exigir((op,len(metodo)) in ((123,7),(125,8)))
                token = int.from_bytes(metodo[-5:-1],'little')
            exigir(token >> 24 == 4)
            campo = token & 0xffffff
            if op == 123:
                pilha.append(pilha.pop() + (campo,))
            else:
                exigir(op == 125)
                origem, destino = pilha.pop(), pilha.pop() + (campo,)
                exigir(origem[0] == 8 and destino[0] == 9 and origem[1:] == destino[1:])
                pares.append((destino[1] if len(destino)==3 else 0, campo))
        exigir(not pilha and pc == fim)
        grupos.append(tuple(pares))
    return tuple(grupos)


@unittest.skipUnless(os.getenv('FMRTE_EXE'), 'Defina FMRTE_EXE')
class Auditoria(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.d = Path(cls.temp.name)
        cls.original = Path(os.environ['FMRTE_EXE'])
        cls.lab = cls.d/'lab'
        executar('aplicar',cls.original,PLAN,cls.lab)
        cls.b = cls.original.read_bytes()
        cls.c = {}
        analisar(cls.b,corpos=cls.c)
        cls.pos = cls.c[1085][0]
        cls.imagem = cls.lab.read_bytes()
        cls.il = cls.imagem[cls.pos:cls.pos+940]

    def test_independente(self):
        self.assertEqual(hashlib.sha256(self.imagem).hexdigest(),
                         '854aba4f34f111a3ab3bc52f7501c7b5f359336ca55eeb33a49b7f3282262d7e')
        # Reconstrução inversa a partir das quatro janelas, sem usar o backup.
        inversa = bytearray(self.imagem)
        for a,b in [(56,101),(123,140),(162,179),(201,218)]:
            inversa[self.pos+a:self.pos+b] = self.b[self.pos+a:self.pos+b]
        self.assertEqual(bytes(inversa),self.b)
        restaurado = self.d/'r'
        executar('reverter',self.lab,PLAN,restaurado)
        self.assertEqual(restaurado.read_bytes(), self.b)

    def test_mascaras(self):
        grupos = decodificar(self.il,self.c)
        self.assertEqual(grupos, ESPERADO)
        # Aplicar as atribuições decodificadas a valores simbólicos distintos.
        todas = {p for g in grupos for p in g}
        self.assertEqual(len(todas),18)
        for mask in range(1<<15):
            copiados = {p for i,g in enumerate(grupos) if mask >> i & 1 for p in g}
            self.assertTrue({(0,739),(0,740)}.isdisjoint(copiados))
            self.assertEqual(copiados, {p for i,g in enumerate(ESPERADO) if mask & (1<<i) for p in g})

    def test_recusa_corrupcao(self):
        for i in (0, self.pos+0x57, self.pos+0x304, len(self.imagem)-1):
            copia = self.d/str(i)
            alterada = bytearray(self.imagem)
            alterada[i] ^= 1
            copia.write_bytes(alterada)
            (self.d/(str(i)+'.original.bak')).write_bytes(self.b)
            saida = self.d/'falhou'
            with self.assertRaises(ValueError):
                executar('reverter',copia,PLAN,saida)
            self.assertFalse(saida.exists())
