import csv
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from tools.a0515 import ROOT,CAB,receitas,ler


class Encerramento(TestCase):
    @skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
    def test_nove_receitas(self):
        linhas=receitas(Path(os.environ['FMRTE_EXE']))
        with (ROOT/'matriz/fase02-receitas.csv').open(encoding='utf8') as f:
            self.assertEqual(list(csv.reader(f)),[CAB]+[list(map(str,r)) for r in linhas])
        for versao,_,_,ids,*resto in linhas:
            alterados=set(map(int,ids.split()))
            self.assertIn(1085,alterados)
            self.assertEqual(749 in alterados,versao==10)
            if versao<=9:
                self.assertEqual(alterados,{1085})

    def test_grade(self):
        with (ROOT/'matriz/controle52395.csv').open(encoding='utf8') as f:
            linhas=list(csv.DictReader(f))
        self.assertEqual([int(r['caso']) for r in linhas],list(range(53)))
        self.assertTrue(all(len(r)==5 and all(r.values()) for r in linhas))

    def test_duplicidade(self):
        with TemporaryDirectory() as pasta:
            p=Path(pasta)/'dados.json'
            p.write_bytes(b'{"aprovado":false,"aprovado":true}')
            with self.assertRaises(ValueError):
                ler(p)
