"""Perímetro da ligação e reversão, sem depender do resultado do hospedeiro."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import unittest

from tools.a0510 import replica as controle
from tools.a0511 import replica, preparar, PLANO
from tools.patches import executar, backup_de
from tools.verificar import analisar, resumo

MANIFESTO=Path(__file__).resolve().parents[1]/'patches/PT-A06-click-lab.json'


@unittest.skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class Integracao(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path=Path(os.environ['FMRTE_EXE'])
        cls.o=cls.path.read_bytes()
        cls.c={}
        analisar(cls.o,corpos=cls.c)
        cls.b=replica(cls.o)

    def test_ligacao(self):
        p,old,_=self.c[1088]
        self.assertIn(bytes.fromhex('027b3604000402fe063d040006732e00000a6f2f00000a'),old)
        self.assertEqual(self.b[p:p+len(old)],old)
        p=self.c[1085][0]
        il=self.b[p:p+981]
        self.assertEqual(il[239:263],bytes.fromhex(
            '02 7b30040004 25 6ff400000a 110b 6f4800000a 6f7900000a'))
        for n in (749,357,364):
            self.assertNotIn((0x06000000+n).to_bytes(4,'little'),il)

    def test_perimetro(self):
        a=controle(self.o)
        self.assertEqual(resumo(self.b),'b6361e1fe410f9ec8139d473444ae3c3594dc2a2a0a735d0063544e1f0aeb641')
        b=bytearray(self.b)
        for n in (597,603,604,605,1412,1413):
            p,old,_=self.c[n]
            b[p:p+len(old)]=a[p:p+len(old)]
        p=self.c[1085][0]
        for i,j in ((239,272),(877,882)):
            b[p+i:p+j]=a[p+i:p+j]
        self.assertEqual(b,a)
        for n in (20,423,749,1144,1145,1146):
            p,old,_=self.c[n]
            self.assertEqual(b[p:p+len(old)],old)

    def test_sem_api_nativa(self):
        for n in (1411,1412,1413):
            p,old,_=self.c[n]
            for api in (1417,1418):
                self.assertNotIn((0x06000000+api).to_bytes(4,'little'),self.b[p:p+len(old)])

    def test_recusa(self):
        for cfg in (dict(PLANO,build=52394),dict(PLANO,versao=13.0),dict(PLANO,resultado='0'*64)):
            with self.assertRaises(ValueError):
                preparar(self.o,cfg)

    def test_reversao(self):
        with TemporaryDirectory() as d:
            lab,rest=Path(d)/'lab',Path(d)/'rest'
            executar('aplicar',self.path,MANIFESTO,lab)
            self.assertEqual(lab.read_bytes(),self.b)
            executar('reverter',lab,MANIFESTO,rest)
            self.assertEqual(rest.read_bytes(),self.o)
            backup_de(lab).write_bytes(self.b)
            with self.assertRaises(ValueError):
                executar('reverter',lab,MANIFESTO,Path(d)/'recusado')
