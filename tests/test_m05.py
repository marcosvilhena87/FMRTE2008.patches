import os
import struct
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from tools import h01,m01,m05
from tools.verificar import analisar,contar,resumo
from tools.patches import executar

PLAN=Path(__file__).resolve().parents[1]/'patches/PT-M05-lab.json'


def chamadas(code):
    limites=set()
    contar(code,Counter(),limites)
    return {i:int.from_bytes(code[i+1:i+5],'little')-0x06000000
            for i in sorted(limites) if code[i] in (40,111) and code[i+4]==6}


@unittest.skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class M05(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe=Path(os.environ['FMRTE_EXE'])
        cls.a=cls.exe.read_bytes()
        cls.c={}
        analisar(cls.a,corpos=cls.c)
        cls.base=h01.montar(cls.a)
        cls.b=m05.montar(cls.a)

    def test_rotas_originais(self):
        calls={r:chamadas(self.c[r][1]) for r in (423,716,749,1233)}
        self.assertEqual([calls[423][i] for i in (0x47,0x6d,0x156)],[705,703,749])
        self.assertEqual(calls[749][0x83],716)
        self.assertEqual([calls[716][i] for i in (0x66,0x10e,0x126,0x2bf,0x367,0x37f)],[604]*6)
        self.assertEqual([calls[1233][i] for i in (0xab,0xc3)],[604,604])
        for r,n in [(716,40),(1233,26)]:
            self.assertEqual(sum(602<=v<=605 for v in calls[r].values()),n)

    def test_escopo(self):
        pos=m01.RVA+14*(423-1410)
        allowed=set()
        for i in [pos,0xa0,0x1a8,0x1b0,0x1dc]:
            allowed.update(range(i,i+4))
        changes={i for i,(x,y) in enumerate(zip(self.base[:-512],self.b)) if x!=y}
        self.assertLessEqual(changes,allowed)
        self.assertEqual(self.base[-512:],self.b[-512:])
        q=struct.unpack_from('<I',self.b,pos)[0]-0x1e00
        self.assertEqual(q,len(self.base)-512)
        self.assertEqual(struct.unpack_from('<I',self.b,0x1dc)[0],len(self.b)-512)
        n=struct.unpack_from('<I',self.b,q+4)[0]
        code=self.b[q+12:q+12+n]
        self.assertEqual(code,m05.codigo())
        calls=list(chamadas(code).values())
        self.assertEqual(set(calls),{598,599,604,702,704,705,721,723,750,780})
        self.assertEqual(calls.count(604),1)
        self.assertEqual(calls.count(705),1)
        self.assertEqual(calls[-3:],[598,598,705])
        self.assertIn(bytes.fromhex('1100203601000058110a68285c020006'),code)

    def test_reversao(self):
        with TemporaryDirectory() as d:
            lab,rest=Path(d)/'m05',Path(d)/'rest'
            executar('aplicar',self.exe,PLAN,lab)
            self.assertEqual(resumo(lab.read_bytes()),m05.FINAL)
            executar('reverter',lab,PLAN,rest)
            self.assertEqual(self.a,rest.read_bytes())
            lab.write_bytes(self.b[:-1])
            with self.assertRaises(ValueError):
                executar('reverter',lab,PLAN,Path(d)/'erro')
        for data,plan in [(self.base,m05.PLANO),(self.a,dict(m05.PLANO,build=52396))]:
            with self.assertRaises(ValueError):
                m05.preparar(data,plan)
