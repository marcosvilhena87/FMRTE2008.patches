import os
import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from tools import a053,a057,a05_integrado as click,m03
from tools.a05_integrado_lab import replica
from tools.patches import executar
from tools.verificar import analisar,resumo

PLAN=Path(__file__).resolve().parents[1]/'patches/PT-M03-A05-lab.json'


@unittest.skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class Integracao(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe=Path(os.environ['FMRTE_EXE'])
        cls.orig=cls.exe.read_bytes()
        cls.c={}
        analisar(cls.orig,corpos=cls.c)
        cls.base=m03.montar(cls.orig)[0]
        cls.pilot=click.montar(cls.orig)

    def test_janela(self):
        p,old,_=self.c[1085]
        self.assertEqual(len(self.pilot),len(self.base))
        self.assertEqual(self.pilot[:p-12],self.base[:p-12])
        self.assertEqual(self.pilot[p+1016:],self.base[p+1016:])
        self.assertEqual(sum(a!=b for a,b in zip(self.pilot,self.base)),510)
        self.assertEqual(self.pilot[p-12:p+1016],a057.montar(self.orig)[p-12:p+1016])
        for b in (a053.montar(self.orig),self.pilot):
            self.assertEqual(b[p+295:p+736],old[295:736])
        self.assertEqual(self.pilot[p+0xef:p+0xfd],bytes.fromhex('09147de302000409147de4020004'))
        self.assertEqual(self.pilot[p+0x104:p+0x110],old[0xf0:0xfc])
        self.assertEqual(self.pilot[p+0x2ef:p+0x2f4],bytes.fromhex('6fed020006'))

    def test_gravadores(self):
        lab=replica(self.orig)
        mutant=replica(self.orig,True)
        self.assertEqual(sum(a!=b for a,b in zip(lab,mutant)),12)
        for rid,n in ((357,12),(364,6),(749,6)):
            p,code,lim=self.c[rid]
            calls=[i for i in lim if code[i]==40 and
                   int.from_bytes(code[i+1:i+5],'little') in range(0x0600025a,0x0600025e)]
            self.assertEqual(len(calls),n)
            for b in (self.pilot,lab,mutant):
                self.assertEqual(b[p:p+len(code)],code)
        for rid in (1411,1412,1413):
            pos=struct.unpack_from('<I',lab,0x7ae70+14*(rid-1410))[0]-0x1e00
            n=struct.unpack_from('<I',lab,pos+4)[0]
            self.assertNotIn(bytes.fromhex('28')+struct.pack('<I',0x06000000+(1417 if rid==1411 else 1418)),
                             lab[pos+12:pos+12+n])

    def test_reverter(self):
        with TemporaryDirectory() as d:
            lab,rest=Path(d)/'v17',Path(d)/'rest'
            executar('aplicar',self.exe,PLAN,lab)
            self.assertEqual(resumo(lab.read_bytes()),click.FINAL)
            executar('reverter',lab,PLAN,rest)
            self.assertEqual(rest.read_bytes(),self.orig)
            lab.write_bytes(self.base)
            with self.assertRaises(ValueError):
                executar('reverter',lab,PLAN,Path(d)/'erro')
        with self.assertRaises(ValueError):
            click.preparar(self.base,click.PLANO)
