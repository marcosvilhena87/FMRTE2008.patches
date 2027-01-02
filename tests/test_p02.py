import csv
import os
import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from tools import m05,p02,m01
from tools.verificar import analisar,resumo
from tools.patches import executar
from tools.verificar import contar
from collections import Counter


def chamadas(code):
    limites=set()
    contar(code,Counter(),limites)
    return {i:int.from_bytes(code[i+1:i+5],"little")-0x06000000
            for i in limites if code[i] in (40,111) and code[i+4]==6}

ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'patches/PT-P02-lab.json'


@unittest.skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class P02(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe=Path(os.environ['FMRTE_EXE'])
        cls.a=cls.exe.read_bytes()
        cls.c={}
        analisar(cls.a,corpos=cls.c)
        cls.base=m05.montar(cls.a)
        cls.b=p02.montar(cls.a)

    def test_matriz(self):
        with (ROOT/'matriz/p02.csv').open(encoding='utf8') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),4)
        for i,row in enumerate(rows):
            off=int(row['hibrido_P'])
            self.assertEqual(off,p02.SLOTS[i])
            self.assertEqual(int(row['campo']),725+i)
            self.assertEqual(int(row['comum_O']),236+off)
            self.assertEqual(int(row['hibrido_O']),292+off)
            self.assertEqual(int(row['errado_O']),292+236+off)
            for r,value in [(754,236+off),(1171,off)]:
                field=int(row['offset_'+str(r)])
                prefix=struct.pack('<Bi',32,value) if r==754 else bytes([31,value])
                self.assertIn(prefix+struct.pack('<BI',128,0x4000000+field),self.c[r][1])
            for r,key in [(747,'leitura_747'),(749,'envio_749_original'),(1233,'envio_1233')]:
                self.assertEqual(chamadas(self.c[r][1])[int(row[key],16)],599 if r==747 else 603)

    def test_isolamento(self):
        def pos(r):
            return struct.unpack_from('<I',self.b,m01.RVA+14*(r-1410))[0]-0x1e00
        p=pos(749)
        end=pos(423)
        self.assertEqual(len(self.b),len(self.base))
        self.assertEqual(self.b[:p+4],self.base[:p+4])
        self.assertEqual(self.b[p+8:p+12],self.base[p+8:p+12])
        self.assertEqual(self.b[end:],self.base[end:])
        n=struct.unpack_from('<I',self.b,p+4)[0]
        self.assertLessEqual(p+12+n,end)
        code=self.b[p+12:p+12+n]
        self.assertEqual(code,p02.codigo(self.c[749][1]))
        self.assertEqual(list(chamadas(p02.identidade()).values()).count(603),1)
        self.assertEqual(set(chamadas(p02.identidade()).values()),{599,603})
        self.assertTrue(code.endswith(self.c[749][1][0x62:0xec]+self.c[749][1][0x104:]))

    def test_reversao(self):
        with TemporaryDirectory() as d:
            lab,rest=Path(d)/'p02',Path(d)/'rest'
            executar('aplicar',self.exe,PLAN,lab)
            self.assertEqual(resumo(lab.read_bytes()),p02.FINAL)
            executar('reverter',lab,PLAN,rest)
            self.assertEqual(self.a,rest.read_bytes())
            lab.write_bytes(self.b[:-1])
            with self.assertRaises(ValueError):
                executar('reverter',lab,PLAN,Path(d)/'erro')
        with self.assertRaises(ValueError):
            p02.preparar(self.base,p02.PLANO)
