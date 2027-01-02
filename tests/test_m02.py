import csv
import os
import struct
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from tools.m02 import CAB,LEITORES,FINAL,PLANO,montar,preparar,alinhar
from tools.m01 import RVA
from tools.patches import executar
from tools.verificar import analisar,resumo

ROOT=Path(__file__).resolve().parents[1]


@skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class M02(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe=Path(os.environ['FMRTE_EXE'])
        cls.a=cls.exe.read_bytes()
        cls.b,cls.rows=montar(cls.a)
        cls.c={}
        analisar(cls.a,corpos=cls.c)

    def pos(self,r):
        return struct.unpack_from('<I',self.b,RVA+14*(r-1410))[0]-0x1e00

    def test_metodos(self):
        self.assertEqual(len(self.b),len(self.a)+1024)
        self.assertEqual(resumo(self.b),FINAL)
        self.assertEqual(self.b[0x9a200:],self.a[0x99e00:])
        self.assertEqual(self.b[0x7ae70+14*7:0x7ae70+14*8],
                         self.a[0x7ae70+14*7:0x7ae70+14*8])
        self.assertNotIn(1417,self.c)
        for r,(p,code,_) in self.c.items():
            if r not in LEITORES+[1409,1410,1411]:
                self.assertEqual(self.b[p:p+len(code)],code,r)
        with (ROOT/'matriz/m02.csv').open(encoding='utf8') as f:
            self.assertEqual(list(csv.reader(f)),[CAB]+[list(map(str,r)) for r in self.rows])

    def test_finally(self):
        total=0
        for r,_,abrir,leituras,fechar,_,handler,rva in self.rows:
            p=self.pos(r)
            self.assertEqual(p,int(rva,16)-0x1e00)
            self.assertEqual(self.b[p:p+2],b'\x1b\x30')
            n=struct.unpack_from('<I',self.b,p+4)[0]
            il=self.b[p+12:p+12+n]
            sec=alinhar(p+12+n)
            grande=self.b[sec]==65
            fmt='<6I' if grande else '<HHBHBI'
            end=sec+self.b[sec+1]
            clauses=list(struct.iter_unpack(fmt,self.b[sec+4:end]))
            self.assertEqual(len(clauses),2 if 1345<=r<=1348 else 1)
            flag,start,size,h,length,_=clauses[-1]
            self.assertEqual((flag,start,h),(2,int(abrir,16)+5,int(handler,16)))
            self.assertEqual(start+size,h)
            self.assertEqual(il[h-2:h],bytes([222,length]))
            self.assertEqual(il[h+length-6:h+length],bytes.fromhex('6f82050006dc'))
            self.assertEqual(il[:h-2]+il[h:h+length-1]+il[h+length:],self.c[r][1])
            for item in leituras.split():
                i=int(item.split('/')[1],16)
                self.assertTrue(start<=i<h-2)
                self.assertEqual(il[i:i+5],bytes.fromhex('6f83050006'))
                total+=1
        self.assertEqual(total,22)

    def test_servico(self):
        p=self.pos(1411)+12
        self.assertEqual(self.b[p+22:p+38],bytes.fromhex('2889050006 2c09 0704 3305 050754062a'))
        self.assertEqual(self.b[p+38:p+45],bytes.fromhex('1473db01000a7a'))

    def test_reversao(self):
        plan=ROOT/'patches/PT-M02-lab.json'
        with TemporaryDirectory() as d:
            lab,rest=Path(d)/'m02',Path(d)/'rest'
            executar('aplicar',self.exe,plan,lab)
            executar('reverter',lab,plan,rest)
            self.assertEqual(self.a,rest.read_bytes())
            lab.write_bytes(self.b[:-1])
            with self.assertRaises(ValueError):
                executar('reverter',lab,plan,Path(d)/'erro')
        with self.assertRaises(ValueError):
            preparar(self.b,PLANO)
        with self.assertRaises(ValueError):
            preparar(self.a,dict(PLANO,versao=15.0))
