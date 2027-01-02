import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tools.a057_lab import replica as controle
from tools.a059 import replica
from tools.a058 import replica as peso
from tools.patches import executar
from tools.verificar import analisar, resumo

PLANO = Path(__file__).resolve().parents[1]/'patches/PT-A06-lote-lab.json'


@unittest.skipUnless(os.getenv('FMRTE_EXE'), 'Defina FMRTE_EXE')
class Auditoria059(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = Path(os.environ['FMRTE_EXE'])
        cls.o = cls.path.read_bytes()
        cls.c = {}
        analisar(cls.o,corpos=cls.c)
        cls.b = replica(cls.o)

    def corpo(self, n, image):
        p,a,_=self.c[n]
        return image[p:p+len(a)]

    def test_chamadores(self):
        op = bytes.fromhex('6fed020006')
        hits = [(n,i) for n,(_,a,l) in self.c.items() for i in l if a[i:i+5]==op]
        self.assertEqual(hits,[(20,28),(423,342),(1085,772),(1144,133),(1145,133),(1146,319)])
        for n,_ in hits:
            if n!=1085:
                self.assertEqual(self.corpo(n,self.b),self.c[n][1])
        p=self.c[1085][0]
        self.assertNotIn(op,self.b[p:p+981])
        self.assertEqual(self.corpo(749,self.b),self.c[749][1])

    def test_v10(self):
        v10=peso(self.o)
        self.assertNotEqual(self.corpo(749,v10),self.c[749][1])
        for n in (20,423,1144,1145,1146):
            self.assertEqual(self.corpo(n,v10),self.c[n][1])
        self.assertIn(bytes.fromhex('02167de8020004'),self.c[744][1])
        self.assertIn(bytes.fromhex('288905000626'),self.c[1411][1])
        self.assertIn(bytes.fromhex('0716285d02000a2a'),self.c[598][1])

    def test_perimetro(self):
        a=controle(self.o,True)
        b=bytearray(self.b)
        p=self.c[1085][0]
        for i,j in [(239,272),(750,756)]:
            b[p+i:p+j]=a[p+i:p+j]
        q=self.c[1411][0]
        self.assertNotIn(bytes.fromhex('2889050006'),self.corpo(1411,b))
        b[q+11:q+28]=a[q+11:q+28]
        self.assertEqual(b,a)

    def test_reversao(self):
        with TemporaryDirectory() as tmp:
            a,r=Path(tmp)/'lab',Path(tmp)/'restaurado'
            executar('aplicar',self.path,PLANO,a)
            self.assertEqual(a.read_bytes(),self.b)
            executar('reverter',a,PLANO,r)
            self.assertEqual(r.read_bytes(),self.o)
            a.write_bytes(self.b[:-1])
            with self.assertRaises(ValueError):
                executar('reverter',a,PLANO,Path(tmp)/'recusado')
