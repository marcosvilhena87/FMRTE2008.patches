import csv
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from tools.m01 import CAB, consumidores, INICIO, FIM, RVA, FINAL, PLANO, preparar, resumo
from tools.patches import executar

ROOT=Path(__file__).resolve().parents[1]


@skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class M01(TestCase):
    def setUp(self):
        self.exe=Path(os.environ['FMRTE_EXE'])
        self.b=self.exe.read_bytes()

    def test_rotas(self):
        with (ROOT/'matriz/m01.csv').open(encoding='utf8') as f:
            self.assertEqual(list(csv.reader(f)),[CAB]+[list(map(str,r)) for r in consumidores(self.b)])
        self.assertEqual(sum(r[1]=='local' for r in consumidores(self.b)),12)

    def test_reversao(self):
        plano=ROOT/'patches/PT-M01-lab.json'
        with TemporaryDirectory() as d:
            lab,rest=Path(d)/'m01',Path(d)/'rest'
            executar('aplicar',self.exe,plano,lab)
            b=lab.read_bytes()
            self.assertEqual(resumo(b),FINAL)
            self.assertEqual(len(b),len(self.b))
            dif={i for i,(a,x) in enumerate(zip(b,self.b)) if a!=x}
            self.assertEqual(len(dif),106)
            self.assertEqual(dif-set(range(INICIO,FIM)),{RVA})
            self.assertEqual(int.from_bytes(b[RVA:RVA+4],'little'),0x41748)
            executar('reverter',lab,plano,rest)
            self.assertEqual(rest.read_bytes(),self.b)
            lab.write_bytes(b[:-1]+b'x')
            with self.assertRaises(ValueError):
                executar('reverter',lab,plano,Path(d)/'alterado')

    def test_recusas(self):
        with self.assertRaises(ValueError):
            preparar(self.b,dict(PLANO,resultado='0'*64))
        with self.assertRaises(ValueError):
            preparar(self.b[:-1],PLANO)
