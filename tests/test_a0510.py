import os
import unittest
from pathlib import Path
from struct import pack_into
from tempfile import TemporaryDirectory
from tools.a0510 import replica, preparar, PLANO
from tools.a0510_leitura import identificar
from tools.a059 import replica as controle
from tools.patches import executar
from tools.verificar import analisar, resumo

MANIFESTO=Path(__file__).resolve().parents[1]/'patches/PT-A06-perfil-lab.json'


def exemplo(tipo):
    b=bytearray(344)
    p=292 if tipo else 236
    for pos,v in [(0,0x015ea0d4 if tipo else 0x015ab414),
                  (p,0x015e9cdc if tipo else 0x015ab12c),
                  (p+20,2882 if tipo else 2111614),(28,84),(48,999),(p+48,888)]:
        pack_into('<I',b,pos,v)
    return bytes(b)


class Capturas(unittest.TestCase):
    def test_dois_perfis(self):
        for tipo,perfil,p,ident in [(0,'jogador',236,2111614),(1,'jogador-técnico',292,2882)]:
            a=exemplo(tipo)
            self.assertEqual(identificar(a,a,52395),dict(perfil=perfil,person=p,id=ident,peso=84))

    def test_instabilidade(self):
        for tipo,p in [(0,236),(1,292)]:
            a=exemplo(tipo)
            for i in (0,28,p,p+20):
                b=bytearray(a)
                b[i]^=1
                with self.assertRaises(ValueError):
                    identificar(a,bytes(b),52395)
            with self.assertRaises(ValueError):
                identificar(a,a[:p+23],52395)

    def test_limites(self):
        a=exemplo(0)
        for b,build in [(a,52394),(a,52395.0),(bytes(344),52395),(exemplo(1),52395)]:
            with self.assertRaises(ValueError):
                identificar(a,b,build)


@unittest.skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class Auditoria(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path=Path(os.environ['FMRTE_EXE'])
        cls.o=cls.path.read_bytes()
        cls.c={}
        analisar(cls.o,corpos=cls.c)
        cls.b=replica(cls.o)

    def test_perimetro(self):
        self.assertEqual(resumo(self.b),'33c4dd1d6e9a24dc2dd18649e62ae078fda687b2866774f77cc22a02cecf6385')
        a=controle(self.o)
        b=bytearray(self.b)
        for n in (598,599,714,715,747,780,1411):
            p,old,_=self.c[n]
            b[p:p+len(old)]=a[p:p+len(old)]
        self.assertEqual(b,a)
        for n in (714,744,749,780):
            p,old,_=self.c[n]
            self.assertEqual(self.b[p:p+len(old)],old)

    def test_leituras(self):
        for n in (598,599):
            p,old,_=self.c[n]
            il=self.b[p:p+len(old)]
            self.assertIn(bytes.fromhex('6f83050006'),il)
            self.assertNotIn(bytes.fromhex('6f81050006'),il)
        p,old,_=self.c[1411]
        self.assertIn(bytes.fromhex('288905000626'),old)
        self.assertNotIn(bytes.fromhex('2889050006'),self.b[p:p+len(old)])

    def test_recusa(self):
        for config in [dict(PLANO,build=52394),dict(PLANO,versao=12.0)]:
            with self.assertRaises(ValueError):
                preparar(self.o,config)

    def test_reversao(self):
        with TemporaryDirectory() as d:
            lab,rest=Path(d)/'lab',Path(d)/'rest'
            executar('aplicar',self.path,MANIFESTO,lab)
            self.assertEqual(lab.read_bytes(),self.b)
            executar('reverter',lab,MANIFESTO,rest)
            self.assertEqual(rest.read_bytes(),self.o)
            lab.write_bytes(self.b[:-1])
            with self.assertRaises(ValueError):
                executar('reverter',lab,MANIFESTO,Path(d)/'recusado')
