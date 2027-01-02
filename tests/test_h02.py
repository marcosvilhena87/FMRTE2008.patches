import os
import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from tools import h02,a05_integrado,m01
from tools.verificar import analisar,resumo
from tools.patches import executar

PLAN=Path(__file__).resolve().parents[1]/'patches/PT-H02-lab.json'


@unittest.skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class H02(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe=Path(os.environ['FMRTE_EXE'])
        cls.orig=cls.exe.read_bytes()
        cls.c={}
        analisar(cls.orig,corpos=cls.c)
        cls.base=a05_integrado.montar(cls.orig)
        cls.b=h02.montar(cls.orig)

    def code(self,r):
        a=struct.unpack_from('<I',self.b,m01.RVA+(r-1410)*14)[0]
        pos=a-0x9c000+0x9a200
        n=struct.unpack_from('<I',self.b,pos+4)[0]
        return self.b[pos+12:pos+12+n]

    def test_delta(self):
        self.assertEqual(resumo(self.b),h02.FINAL)
        self.assertEqual(self.b[-512:],self.base[-512:])
        self.assertEqual(self.b[0x9a200:0x9ec00],self.base[0x9a200:0x9ec00])
        allow=set()
        for p in [0xa0,0x1a8,0x1b0,0x1dc]+[m01.RVA+(r-1410)*14 for r in (747,749)]:
            allow.update(range(p,p+4))
        self.assertLessEqual({i for i,(a,b) in enumerate(zip(self.base[:-512],self.b)) if a!=b},allow)
        self.assertEqual(struct.unpack_from('<I',self.b,0x1dc)[0],len(self.b)-512)

    def test_preservacao(self):
        load,save=self.code(747),self.code(749)
        self.assertTrue(load.endswith(self.c[747][1][0x14:]))
        self.assertTrue(save.endswith(self.c[749][1][0x62:0xec]+self.c[749][1][0x104:]))
        self.assertNotIn(bytes.fromhex('285d020006'),save)
        self.assertNotIn(bytes.fromhex('7bd6020004'),save)
        for body in (load,save):
            for tag in (0x15ab414,0x15ab12c,0x15ea0d4,0x15e9cdc,0x15e9848,0x15e9884,0x15e98fc):
                self.assertGreaterEqual(body.count(struct.pack('<I',tag)),2)
        self.assertIn(bytes.fromhex('7efb040004582857020006'),load)

    def test_reversao(self):
        with TemporaryDirectory() as d:
            lab,rest=Path(d)/'h02',Path(d)/'rest'
            executar('aplicar',self.exe,PLAN,lab)
            executar('reverter',lab,PLAN,rest)
            self.assertEqual(self.orig,rest.read_bytes())
            lab.write_bytes(self.b[:-1])
            with self.assertRaises(ValueError):
                executar('reverter',lab,PLAN,Path(d)/'erro')
        for data,plan in [(self.base,h02.PLANO),(self.orig,dict(h02.PLANO,build=52396))]:
            with self.assertRaises(ValueError):
                h02.preparar(data,plan)
