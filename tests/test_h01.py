import csv
import os
import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from tools import h01,h02,m01
from tools.h01_lab import replica
from tools.verificar import analisar,resumo
from tools.patches import executar

ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'patches/PT-H01-lab.json'


@unittest.skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class H01(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe=Path(os.environ['FMRTE_EXE'])
        cls.orig=cls.exe.read_bytes()
        cls.c={}
        analisar(cls.orig,corpos=cls.c)
        cls.base=h02.montar(cls.orig)
        cls.b=h01.montar(cls.orig)

    def code(self,r):
        a=struct.unpack_from('<I',self.b,m01.RVA+(r-1410)*14)[0]
        pos=a-0x1e00
        n=struct.unpack_from('<I',self.b,pos+4)[0]
        self.assertEqual(self.b[pos+8:pos+12],bytes.fromhex('86000011'))
        return self.b[pos+12:pos+12+n]

    def test_matriz(self):
        with (ROOT/'matriz/h01.csv').open(encoding='utf8') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),2)
        for row,entry in zip(rows,h01.COLECOES):
            off,tag,a,z,n=entry
            self.assertEqual([int(row[k],16) for k in ('comparador_original','tabela_52395','elemento_0','elemento_4')],[tag+16,tag,a,z])
            self.assertEqual([int(row[k]) for k in ('offset_tabela','offset_vetor','offset_contagem','recorte')],[off,off+4,off+8,n])
            i=int(row['il_754'],16)
            self.assertEqual(self.c[754][1][i:i+10],struct.pack('<BIBI',32,tag+16,128,0x4000000+int(row['campo'])))

    def test_isolamento(self):
        self.assertEqual(self.b[-512:],self.base[-512:])
        self.assertEqual(self.b[0x9a200:0x9ec00],self.base[0x9a200:0x9ec00])
        allow=set()
        for p in [0xa0,0x1a8,0x1b0,0x1dc,m01.RVA+14*(749-1410)]:
            allow.update(range(p,p+4))
        self.assertLessEqual({i for i,(a,b) in enumerate(zip(self.base[:0x9ec00],self.b)) if a!=b},allow)
        self.assertEqual(struct.unpack_from('<I',self.b,0x1dc)[0],len(self.b)-512)
        self.assertEqual(resumo(replica(self.orig)),'853505ad90870e27dba975bb3655438eebc7e114a4c2d9c8132c186c0491f3b5')

    def test_leitura(self):
        load,save=self.code(747),self.code(749)
        for r,body in [(747,load),(749,save)]:
            self.assertTrue(body.startswith(h02.validar(r)))
            for _,tag,a,z,_ in h01.COLECOES:
                for v in [tag,a,z]:
                    self.assertIn(struct.pack('<I',v),body)
            self.assertNotIn(bytes.fromhex('285d020006'),body)
        self.assertTrue(load.endswith(self.c[747][1][0x62:]))
        self.assertTrue(save.endswith(self.c[749][1][0x62:0xec]+self.c[749][1][0x104:]))

    def test_reversao(self):
        with TemporaryDirectory() as d:
            lab,rest=Path(d)/'h01',Path(d)/'rest'
            executar('aplicar',self.exe,PLAN,lab)
            executar('reverter',lab,PLAN,rest)
            self.assertEqual(self.orig,rest.read_bytes())
            lab.write_bytes(self.b[:-1])
            with self.assertRaises(ValueError):
                executar('reverter',lab,PLAN,Path(d)/'erro')
        with self.assertRaises(ValueError):
            h01.preparar(self.base,h01.PLANO)
