"""Verificação estrutural com endereços e hashes fixados fora do gerador."""
import os
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest

from tools.a057_lab import replica
from tools.patches import executar, preparar, backup_de
from tools.verificar import analisar, resumo
import json


PLANO = Path(__file__).resolve().parents[1]/'patches/PT-A05.5-lab.json'


@unittest.skipUnless(os.getenv('FMRTE_EXE'), 'Defina FMRTE_EXE')
class Revisao(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entrada = Path(os.environ['FMRTE_EXE'])
        cls.original = cls.entrada.read_bytes()
        c = {}
        analisar(cls.original,corpos=c)
        cls.pos, cls.antes, _ = c[1085]
        cls.plano = json.loads(PLANO.read_text(encoding='utf8'))
        cls.piloto = preparar(cls.original,cls.plano)[0]
        cls.il = cls.piloto[cls.pos:cls.pos+981]

    def test_limites(self):
        p = self.pos
        self.assertEqual(resumo(self.piloto),'5523ab354c1cb0d9f81f508d6a0509ed26999e82055203a6d984ab976677c995')
        self.assertEqual(len(self.piloto),len(self.original))
        self.assertEqual(self.piloto[:p-8],self.original[:p-8])
        self.assertEqual(self.piloto[p+1016:],self.original[p+1016:])
        self.assertEqual(self.piloto[p-4:p],self.original[p-4:p])
        self.assertEqual(sum(x!=y for x,y in zip(self.original,self.piloto)),510)
        self.assertEqual(struct.unpack_from('<I',self.piloto,p-8)[0],981)
        self.assertEqual(struct.unpack_from('<7I',self.piloto,p+984),
                         (0x1c41,0,0,913,913,67,0x01000089))

    def test_exclusoes(self):
        self.assertEqual(self.il[295:736],self.antes[295:736])
        self.assertEqual(self.il[260:272],self.antes[240:252])
        self.assertEqual(self.il.count(bytes.fromhex('096fed020006')),1)
        self.assertEqual(self.il.count(bytes.fromhex('09147de302000409147de4020004')),1)
        self.assertNotIn(bytes.fromhex('7d2c040004'),self.il)
        self.assertEqual(self.il[72:84],bytes.fromhex('25 02 7b2b040004 3303 26 2b49'))

    def test_mensagens(self):
        self.assertEqual(self.il[882:911], self.antes[812:841])
        self.assertEqual(self.il[913:926], self.antes[843:856])
        for token in ('288200000a26','6f8100000a','6f7402000a','6f7502000a','72cb100070'):
            t=bytes.fromhex(token)
            self.assertEqual(self.il[913:].count(t),self.antes[843:].count(t))

    def test_replicas(self):
        for v,h in enumerate(['b5ebf1e24daeb0eb7c1b6c52c8badf8bafcc1cfa931462d1a465d5f231a1771a',
                              '13ec28f9e10bd22301e26f03c1eb4f071d354ec7cf4a30281a3b3ab46dae80bf']):
            b=replica(self.original,v)
            self.assertEqual(b[self.pos:self.pos+882],self.il[:882])
            self.assertEqual(resumo(b),h)

    def test_reversao(self):
        with TemporaryDirectory() as tmp:
            a,r = Path(tmp)/'aplicado',Path(tmp)/'restaurado'
            executar('aplicar',self.entrada,PLANO,a)
            self.assertEqual(a.read_bytes(),self.piloto)
            executar('reverter',a,PLANO,r)
            self.assertEqual(r.read_bytes(),self.original)
            backup_de(a).write_bytes(self.piloto)
            with self.assertRaises(ValueError):
                executar('reverter',a,PLANO,Path(tmp)/'recusado')

    def test_recusa(self):
        for dados,plano in ((self.piloto,self.plano),(self.original,dict(self.plano,versao=9.0)),
                            (self.original,dict(self.plano,resultado='0'*64))):
            with self.assertRaises(ValueError):
                preparar(dados,plano)
