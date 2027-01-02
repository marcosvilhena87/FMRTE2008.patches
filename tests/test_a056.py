"""Verificação estrutural com endereços e hashes fixados fora do gerador."""
import os
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest

from tools.a056_lab import replica
from tools.patches import executar, preparar, backup_de
from tools.verificar import analisar, resumo
import json


PLANO = Path(__file__).resolve().parents[1]/'patches/PT-A05.4-lab.json'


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
        cls.il = cls.piloto[cls.pos:cls.pos+987]

    def test_limites(self):
        p = self.pos
        self.assertEqual(resumo(self.piloto),'254a743d7d50a6237abec1b858af07a366e3d9f7145aa4f1d7d3df1af171cd67')
        self.assertEqual(len(self.piloto),len(self.original))
        self.assertEqual(self.piloto[:p-8],self.original[:p-8])
        self.assertEqual(self.piloto[p+1016:],self.original[p+1016:])
        self.assertEqual(self.piloto[p-4:p],self.original[p-4:p])
        self.assertEqual(sum(x!=y for x,y in zip(self.original,self.piloto)),912)
        self.assertEqual(struct.unpack_from('<I',self.piloto,p-8)[0],987)
        self.assertEqual(struct.unpack_from('<7I',self.piloto,p+988),
                         (0x1c41,0,0,972,972,14,0x01000089))

    def test_transferencias(self):
        self.assertEqual(self.il[466:907],self.antes[0x127:0x2e0])
        self.assertEqual(self.il[343:443], b''.join(self.antes[i:j] for i,j in
                         [(101,123),(140,162),(179,201),(218,252)]))
        self.assertEqual(self.il.count(bytes.fromhex('096fed020006')),1)
        self.assertEqual(self.il.count(bytes.fromhex('09147de302000409147de4020004')),1)
        self.assertEqual(self.il.count(bytes.fromhex('73e8020006')),2)
        self.assertEqual(self.il.count(bytes.fromhex('7d2c040004')),0)
        self.assertEqual(self.il[119:130],bytes.fromhex('723295007073db01000a7a'))

    def test_mesmo_percurso(self):
        b = replica(self.original)
        self.assertEqual(b[self.pos:self.pos+941],self.il[:941])
        self.assertEqual(resumo(b),'01cb4366ebf144c979e1ed92bb8ac28451f636378de37720223ad5935561a34d')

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
        for dados,plano in ((self.piloto,self.plano),(self.original,dict(self.plano,versao=8.0)),
                            (self.original,dict(self.plano,resultado='0'*64))):
            with self.assertRaises(ValueError):
                preparar(dados,plano)
