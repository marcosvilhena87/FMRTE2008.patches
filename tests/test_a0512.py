"""Confronto direto de constantes, acessos e perímetro com a imagem original."""
import csv
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tools.a0512 import mapa, CAB
from tools.patches import executar
from tools.verificar import analisar

ROOT=Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class Audit512(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src=Path(os.environ['FMRTE_EXE'])
        cls.o=cls.src.read_bytes()
        cls.rows=mapa(cls.o)
        cls.c={}
        analisar(cls.o,corpos=cls.c)

    def test_csv(self):
        with (ROOT/'matriz/clone-100.csv').open(encoding='utf8') as f:
            self.assertEqual(list(csv.reader(f)),[list(map(str,row)) for row in [CAB]+self.rows])
        self.assertEqual(len(set(r[1] for r in self.rows)),100)
        self.assertEqual(set(r[0] for r in self.rows),set(range(15)))
        self.assertNotIn(859,[r[1] for r in self.rows])

    def test_intervalos(self):
        for col in (5,6):
            seen=set()
            for row in self.rows:
                for i in range(row[3]):
                    addr=(row[4],row[col]+i)
                    self.assertNotIn(addr,seen)
                    seen.add(addr)
            self.assertEqual(len(seen),122)

    def member(self,n,field,read):
        _,code,limits=self.c[n]
        token=bytes([126])+(0x04000000+field).to_bytes(4,'little')
        candidates=[i for i in limits if code[i:i+5]==token]
        self.assertEqual(len(candidates),1,(n,field))
        i=candidates[0]
        p=i+(11 if read else 7)
        self.assertEqual(code[p],125 if read else 123,(n,field))
        call=i+(6 if read else 12)
        self.assertEqual(code[call],40)
        return int.from_bytes(code[p+1:p+3],'little'),int.from_bytes(code[call+1:call+3],'little')

    def test_pares(self):
        for g,f,_,width,base,a,b,h,reader,writer,note in self.rows:
            stored,service=self.member(writer,f,False)
            self.assertEqual(service,{1:605,2:604,4:603}[width])
            if g<3:
                loaded,read=self.member(747,h,True)
                self.assertEqual((loaded,read),(stored,599))
                self.assertEqual(b-a,56)
                self.assertEqual(note,'P02')
                continue
            loaded,read=self.member(reader,f,True)
            self.assertEqual(read,{1:597,2:598,4:599}[width])
            if f in (798,799):
                self.assertNotEqual(loaded,stored)
                self.assertEqual(loaded,self.member(writer,1597-f,False)[0])
                self.assertEqual(note,'P07')
            else:
                self.assertEqual(loaded,stored,(reader,f))
            if h!=f:
                self.assertEqual(self.member(reader,h,True),(loaded,read))
                self.assertEqual(self.member(writer,h,False),(stored,service))

    def test_idiomas(self):
        _,il,lim=self.c[1081]
        result=[]
        for i in sorted(lim):
            if il[i]==114:
                result.append(int.from_bytes(il[i+1:i+4],'little'))
        self.assertEqual(result,list(range(0x9474,0x9474+150,10)))
        with (ROOT/'matriz/clone-idiomas.tsv').open(encoding='utf8') as f:
            labels={(lang,int(k)):v for lang,k,v in csv.reader(f,delimiter='\t')}
        for lang in ['portugues','english']:
            names=[labels[lang,k] for k in [*range(5005,5011),*range(5017,5026)]]
            self.assertEqual(len(set(names)),15)

    def test_reversao(self):
        plan=ROOT/'patches/PT-A06-click-lab.json'
        with TemporaryDirectory() as d:
            a,r=Path(d)/'lab',Path(d)/'rest'
            executar('aplicar',self.src,plan,a)
            b=a.read_bytes()
            for n in (20,423,749,1079,1080,1081,1083,1088,1144,1145,1146):
                i,body,_=self.c[n]
                self.assertEqual(b[i:i+len(body)],body)
            executar('reverter',a,plan,r)
            self.assertEqual(r.read_bytes(),self.o)
