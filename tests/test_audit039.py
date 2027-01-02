import csv
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from tools.audit039 import CAB,V21,comparar,conflitos,sha
from tools.audit039_lab import replica
from tools.patches import executar,backup_de

ROOT=Path(__file__).resolve().parents[1]
PLANS=['M01','M02','M03','M03-A05','H02','H01','M05','P02']
KNOWN=[(1348,1394,'0x3ee9c','0x3ee9f',4),(1374,602,'0x3f448','0x3f44b',4)]


@skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class Auditoria039(TestCase):
    def test_historico(self):
        exe=Path(os.environ['FMRTE_EXE'])
        original=exe.read_bytes()
        self.assertEqual(conflitos(original),[])
        for v,name in enumerate(PLANS,14):
            with self.subTest(v=v),TemporaryDirectory() as d:
                plan=ROOT/'patches'/('PT-'+name+'-lab.json')
                lab,rest=Path(d)/'lab',Path(d)/'rest'
                executar('aplicar',exe,plan,lab)
                pilot=lab.read_bytes()
                executar('reverter',lab,plan,rest)
                self.assertEqual(rest.read_bytes(),original)
                # Caracterização das receitas congeladas, não aprovação para uso.
                self.assertEqual(conflitos(pilot),KNOWN if v>=16 else [])
                if v==21:
                    self.assertEqual(sha(pilot),V21)
                    self.assertEqual(sha(replica(original,pilot)),
                        '024564fa321ee52e99f88f6fb2f2f510284f802400218b1d37e1d418f6c7c6b3')
                    with (ROOT/'matriz/audit039.csv').open(encoding='utf8') as f:
                        self.assertEqual(list(csv.reader(f)),[CAB]+[list(map(str,row)) for row in comparar(original,pilot)])
                    backup_de(lab).write_bytes(original[:-1])
                    with self.assertRaises(ValueError):
                        executar('reverter',lab,plan,Path(d)/'wrong')
                    self.assertFalse((Path(d)/'wrong').exists())
        self.assertEqual(exe.read_bytes(),original)
