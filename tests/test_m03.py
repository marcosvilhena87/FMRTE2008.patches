import csv
import os
import struct
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from tools import m01,m02,m03
from tools.patches import executar
from tools.verificar import analisar,resumo

ROOT=Path(__file__).resolve().parents[1]


@skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class M03(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe=Path(os.environ['FMRTE_EXE'])
        cls.a=cls.exe.read_bytes()
        cls.b,cls.rows=m03.montar(cls.a)
        cls.base=m02.montar(cls.a)[0]
        cls.c={}
        analisar(cls.a,corpos=cls.c)

    def pos(self,r):
        return struct.unpack_from('<I',self.b,m01.RVA+14*(r-1410))[0]-0x1e00

    def test_isolamento(self):
        self.assertEqual(len(self.b),len(self.base))
        self.assertEqual(resumo(self.b),m03.FINAL)
        self.assertEqual(self.b[0x9a200:],self.base[0x9a200:])
        self.assertNotIn(1418,self.c)
        for r in range(1,1422):
            if r in [602,603,604,605,1394,1412,1413]:
                continue
            i=m01.RVA+14*(r-1410)
            self.assertEqual(self.b[i:i+14],self.base[i:i+14],r)
            if r in self.c:
                p=self.pos(r)
                h=12 if self.b[p]&3==3 else 1
                n=struct.unpack_from('<I',self.base,p+4)[0] if h==12 else self.base[p]>>2
                self.assertEqual(self.b[p:p+h+n],self.base[p:p+h+n],r)

    def test_finally(self):
        with (ROOT/'matriz/m03.csv').open(encoding='utf8') as f:
            self.assertEqual(list(csv.reader(f)),[m03.CAB]+[list(map(str,r)) for r in self.rows])
        total=0
        for r,_,op,sites,_,_,handler,rva in self.rows:
            p=self.pos(r)
            self.assertEqual(p,int(rva,16)-0x1e00)
            n=struct.unpack_from('<I',self.b,p+4)[0]
            il=self.b[p+12:p+12+n]
            sec=m02.alinhar(p+12+n)
            flag,start,size,h,length,_=struct.unpack_from('<6I' if r==1394 else '<HHBHBI',self.b,sec+4)
            self.assertEqual((flag,start,h),(2,int(op,16)+5,int(handler,16)))
            self.assertEqual(start+size,h)
            self.assertEqual(il[h-2:h],bytes([222,length]))
            self.assertEqual(il[h+length-6:h+length],bytes.fromhex('6f82050006dc'))
            self.assertEqual(il[:h-2]+il[h:h+length-1]+il[h+length:],self.c[r][1])
            for item in sites.split():
                rid,offset=item.split('/')
                i=int(offset,16)
                self.assertTrue(start<=i<h-2)
                self.assertEqual(il[i:i+5],struct.pack('<BI',111,0x06000000+int(rid)))
                total+=1
        self.assertEqual(total,7)

    def test_servicos(self):
        for r in (1412,1413):
            p=self.pos(r)
            n=struct.unpack_from('<I',self.b,p+4)[0]
            il=self.b[p+12:p+12+n]
            self.assertTrue(il.startswith(bytes.fromhex('051654')))
            self.assertEqual(il.count(bytes.fromhex('288a0500062c')),1)
            self.assertTrue(il.endswith(bytes.fromhex('1473db01000a7a')))
            for op in (0x31,0x2c,0x33):
                i=il.index(op)
                self.assertEqual(i+2+il[i+1],n-7)

    def test_reversao(self):
        plan=ROOT/'patches/PT-M03-lab.json'
        with TemporaryDirectory() as d:
            lab,rest=Path(d)/'m03',Path(d)/'rest'
            executar('aplicar',self.exe,plan,lab)
            executar('reverter',lab,plan,rest)
            self.assertEqual(self.a,rest.read_bytes())
            lab.write_bytes(self.b[:-1])
            with self.assertRaises(ValueError):
                executar('reverter',lab,plan,Path(d)/'erro')
        with self.assertRaises(ValueError):
            m03.preparar(self.base,m03.PLANO)
