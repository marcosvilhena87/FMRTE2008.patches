import csv
import os
from collections import Counter
from pathlib import Path
from unittest import TestCase,skipUnless
from tools.fase03 import CAB,ROOT,rotas,validar


class Fase03(TestCase):
    def test_decisoes(self):
        validar()
        with (ROOT/'matriz/fase03-p0.csv').open(encoding='utf8') as f:
            d={r['id']:r for r in csv.DictReader(f)}
        self.assertEqual(d['M01']['etapa'],'03.1')
        self.assertIn('H02',d['H01']['requer_ensaio'].split())
        self.assertIn('M05',d['P02']['requer_ensaio'].split())

    @skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
    def test_original(self):
        linhas=rotas(Path(os.environ['FMRTE_EXE']).read_bytes())
        with (ROOT/'matriz/fase03-chamadas.csv').open(encoding='utf8') as f:
            self.assertEqual(list(csv.reader(f)),[CAB]+[list(map(str,r)) for r in linhas])
        def locais(alvo):
            return Counter(r[1] for r in linhas if r[3]==alvo)
        self.assertEqual(locais(1409),locais(1410))
        self.assertEqual(len(locais(1409)),21)
        self.assertEqual(len(locais(1411)),16)
        self.assertEqual(locais(1413),{602:1,603:1,604:1,1394:3})
        self.assertEqual(len(linhas),339)
        self.assertEqual(sum(r[5] for r in linhas),262)
