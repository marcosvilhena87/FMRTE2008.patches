import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.a057_lab import replica as controle
from tools.a058 import replica
from tools.patches import executar, backup_de
from tools.verificar import analisar, resumo

PLANO = Path(__file__).resolve().parents[1]/'patches/PT-A06-peso-lab.json'


@unittest.skipUnless(os.getenv('FMRTE_EXE'), 'Defina FMRTE_EXE')
class Seletivo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = Path(os.environ['FMRTE_EXE'])
        cls.original = cls.path.read_bytes()
        cls.c = {}
        analisar(cls.original,corpos=cls.c)
        cls.base = controle(cls.original)
        cls.lab = replica(cls.original)

    def test_perimetro(self):
        resto = bytearray(self.lab)
        for rid in (598,604,749,1085,1412,1413):
            p,old,_ = self.c[rid]
            end = p+981 if rid==1085 else p+len(old)
            resto[p:end] = self.base[p:end]
        self.assertEqual(resto,self.base)
        self.assertEqual(resumo(self.lab),'f3e805006737bc06f98815068bd2dfa8c910479fbb8b454a1a9d3789e7ffa430')

    def test_sem_clinica_ou_contrato(self):
        p,old,limites = self.c[749]
        il = self.lab[p:p+len(old)]
        self.assertEqual(il.count(bytes.fromhex('285c020006')),1)
        self.assertEqual(il.count(bytes.fromhex('2856020006')),1)
        for rid in (357,364,602,603,605,673,716,845,959):
            self.assertNotIn((0x06000000+rid).to_bytes(4,'little'),il)
        for rid in (735,736,739,740,743):
            self.assertNotIn((0x04000000+rid).to_bytes(4,'little'),il)

    def test_native_simulado(self):
        for rid in (1412,1413):
            p,old,_ = self.c[rid]
            il = self.lab[p:p+len(old)]
            self.assertNotIn(bytes.fromhex('288a050006'),il)
            self.assertEqual(il[-11:],bytes.fromhex('2d04 05 15 54 2a 05 06 69 54 2a'))

    def test_reversao(self):
        with TemporaryDirectory() as tmp:
            a,r = Path(tmp)/'lab',Path(tmp)/'restaurado'
            executar('aplicar',self.path,PLANO,a)
            self.assertEqual(a.read_bytes(),self.lab)
            executar('reverter',a,PLANO,r)
            self.assertEqual(r.read_bytes(),self.original)
            backup_de(a).write_bytes(self.base)
            with self.assertRaises(ValueError):
                executar('reverter',a,PLANO,Path(tmp)/'recusado')
