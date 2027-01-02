import os
from pathlib import Path
import unittest

from tools.a054 import controle, replica, sequencia
from tools.verificar import analisar, resumo


@unittest.skipUnless(os.getenv('FMRTE_EXE'), 'Defina FMRTE_EXE')
class Privada(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = Path(os.environ['FMRTE_EXE']).read_bytes()
        cls.c = {}
        analisar(cls.b,corpos=cls.c)
        cls.lab = replica(cls.b)

    def test_escopo(self):
        alterados = {i for i,(x,y) in enumerate(zip(self.b,self.lab)) if x!=y}
        self.assertEqual(len(self.b),len(self.lab))
        for n in (602,603,604,605,749,1085):
            p,b,_ = self.c[n]
            self.assertIn(True,[i in alterados for i in range(p,p+len(b))])
            alterados.difference_update(range(p,p+len(b)))
        self.assertFalse(alterados)
        for n,a,z in [(749,174,212),(1085,252,777),(357,0,289),(364,0,145)]:
            p,b,_ = self.c[n]
            self.assertEqual(b[a:z],self.lab[p+a:p+z])

    def test_contraprova(self):
        p = self.c[1085][0]+126
        expected = self.lab[:p]+bytes(14)+self.lab[p+14:]
        self.assertEqual(controle(self.b),expected)
        self.assertEqual(resumo(expected),'b0316a5bbd893a6e28fc0848e114cbea3a6ff2d635c97e4f8f11be976c67b8fc')

    def test_sequencia(self):
        p = self.c[1085][0]
        s = sequencia(self.b)
        self.assertEqual(s[:p+30],self.lab[:p+30])
        self.assertEqual(s[p+86:],self.lab[p+86:])
        self.assertEqual(resumo(s),'3172b7a9c1011844dcfbc2467e7040286c317a07cd2180e99fec5cc26bf332c4')

    def test_recusa(self):
        with self.assertRaises(ValueError):
            replica(self.lab)
