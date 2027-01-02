"""Conferência independente dos limites e dos saltos do piloto publicado."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.a055 import imagem
from tools.preparar_52395 import conferir, PLANO, PILOTO
from tools.patches import executar
from tools.verificar import analisar, resumo


class Arquivos(unittest.TestCase):
    def test_recusa_build(self):
        with self.assertRaisesRegex(ValueError, '52395'):
            conferir(PLANO,PLANO)


@unittest.skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class Auditoria055(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe = Path(os.environ['FMRTE_EXE'])
        cls.b = cls.exe.read_bytes()
        cls.c = {}
        analisar(cls.b,corpos=cls.c)
        cls.p,cls.original,_ = cls.c[1085]
        with TemporaryDirectory() as pasta:
            a=Path(pasta)/'a'
            executar('aplicar',cls.exe,PLANO,a)
            cls.piloto = a.read_bytes()
        cls.il = cls.piloto[cls.p:cls.p+940]

    def test_estrutura(self):
        self.assertEqual(resumo(self.piloto),PILOTO)
        self.assertEqual(self.b[self.p-12:self.p].hex(),'1b300400ac03000081000011')
        self.assertEqual(self.il[:30],self.original[:30])
        self.assertEqual(self.il[252:],self.original[252:])
        for pos,op,dest in [(43,50,127),(52,46,127),(62,44,127),
                            (78,46,127),(111,51,127),(125,51,129)]:
            self.assertEqual(self.il[pos],op)
            self.assertEqual(pos+2+int.from_bytes(self.il[pos+1:pos+2],'little',signed=True),dest)
        self.assertEqual(self.il[127:129],bytes.fromhex('147a'))
        self.assertEqual(self.il[238:250],self.original[240:252])
        self.assertEqual(self.il[250:252],bytes(2))

    def test_reversao_por_intervalo(self):
        inversa=bytearray(self.piloto)
        inversa[self.p+30:self.p+252]=self.original[30:252]
        self.assertEqual(inversa,self.b)
        self.assertEqual(sum(a!=b for a,b in zip(self.b,self.piloto)),212)

    def test_replica(self):
        x=imagem(self.b)
        self.assertEqual(len(x),len(self.b))
        self.assertEqual(x[self.p:self.p+0x32c],self.il[:0x32c])
        for n in (357,364,673,716,744,749,845,959):
            p,b,_=self.c[n]
            self.assertEqual(x[p:p+len(b)],b)
        for n in (599,602,603,604,605,780):
            p,b,_=self.c[n]
            self.assertNotEqual(x[p:p+len(b)],b)
        p,b,_=self.c[747]
        self.assertIn(bytes.fromhex('6fb5020006'),x[p:p+len(b)])

    def test_adulteracao(self):
        with self.assertRaises(ValueError):
            imagem(self.piloto)
