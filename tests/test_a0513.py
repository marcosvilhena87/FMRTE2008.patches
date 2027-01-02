import ctypes as C
import os
from struct import pack_into
import unittest
from tools.a0513 import conferir, processo, LISTA, PERSON, COLECOES


class Banco:
    def __init__(self):
        self.blocos={}
        def novo(p,n):
            a=self.blocos[p]=bytearray(n)
            return a
        def gravar(a,i,*v):
            pack_into('<'+'I'*len(v),a,i,*v)
        gravar(novo(LISTA-124,4),0,0x15982ec)
        gravar(novo(LISTA-4,16),0,0x154e4f8,0x10000,2,2)
        gravar(novo(0x10000,8),0,0x20000,0x30000)
        for i,root in enumerate([0x20000,0x30000]):
            p=(236,292)[i]
            obj=novo(root,p+208)
            gravar(obj,0,[0x15ab414,0x15ea0d4][i])
            if i:
                for pos,tag in [(4,0x15ea338),(232,0x15e9fc4),(236,0x15ea32c),
                                (328,0x15e9c64),(332,0x15ea324)]:
                    gravar(obj,pos,tag)
            gravar(obj,p,[0x15ab12c,0x15e9cdc][i])
            gravar(obj,p+20,[2111614,2882][i])
            gravar(obj,28,[85,72][i])
            gravar(obj,204,root+1024)
            gravar(obj,p+204,root+2048)
            gravar(novo(root+2048,36),0,*PERSON)
            novo(root+1024,108)[28:53]=bytes([15]*25)
            gravar(obj,p+48,root+3000)
            gravar(novo(root+3000,4),0,0x150ff24)
            gravar(obj,48,root+4000)
            clin=novo(root+4000,48)
            for _,off,tag,_,_ in COLECOES:
                gravar(clin,off,tag)
            if i:
                gravar(clin,28,root+5000,1)
                gravar(novo(root+5000,4),0,root+6000)
                gravar(novo(root+6000,41),0,0x15caf08,0x15caefc)
                gravar(obj,p+160,root+7000)
                gravar(novo(root+7000,4),0,root+8000)
                gravar(novo(root+8000,84),0,0x12a7f74)

    def ler(self,p,n):
        for addr,data in self.blocos.items():
            if addr<=p and p+n<=addr+len(data):
                return bytes(data[p-addr:p-addr+n])
        raise ValueError('Fora da bancada')


class Leitura513(unittest.TestCase):
    def test_par(self):
        b=Banco()
        antes={p:bytes(v) for p,v in b.blocos.items()}
        r=conferir(b.ler)
        self.assertEqual(antes,b.blocos)
        self.assertEqual([len(f['campos']) for f in r['fichas']],[100,100])
        self.assertEqual(r['fichas'][1]['clinica']['suspensao'],1)
        self.assertEqual(r['previa'],dict(campo=764,mascara=16383,bytes=2,antes=72,
                                          proposto=85,mudaria=True,envios=0))
        self.assertFalse(r['gravacao_autorizada'])

    def test_falha_parcial(self):
        b=Banco()
        for addr in [LISTA-4,0x10000,0x20000,0x30000+2048,0x30000+8000,0x30000+6000]:
            with self.assertRaises(ValueError):
                conferir(lambda p,n:b.ler(p,n)[:n-int(p==addr)])

    def test_instabilidade(self):
        for addr in (0x20000+1024,0x30000+8000,0x30000+6000,0x20000+2048):
            b=Banco()
            calls=[]
            def ler(p,n):
                if p==addr:
                    calls.append(p)
                    if len(calls)==2:
                        b.blocos[p][-1]^=1
                return b.ler(p,n)
            with self.assertRaisesRegex(ValueError,'divergem'):
                conferir(ler)

    def test_recusas(self):
        for addr,i in [(0x30000,292),(0x20000,256),(0x30000+4000,12),
                       (0x30000+6000,0),(0x30000+8000,0),(0x20000+2048,4)]:
            b=Banco()
            b.blocos[addr][i]^=1
            with self.assertRaises(ValueError):
                conferir(b.ler)

    def test_emprestimo(self):
        b=Banco()
        pack_into('<I',b.blocos[0x20000],396,0x40000)
        b.blocos[0x40000]=bytearray(8)
        pack_into('<I',b.blocos[0x40000],4,0x41000)
        b.blocos[0x41000]=bytearray(60)
        with self.assertRaises(ValueError):
            conferir(b.ler)
        pack_into('<I',b.blocos[0x41000],0,0x154cf9c)
        self.assertEqual(len(conferir(b.ler)['fichas'][0]['emprestimo']),64)

    @unittest.skipUnless(os.name=='nt','Windows')
    def test_windows(self):
        data=C.create_string_buffer(b'leitura local')
        with processo(os.getpid(),autoteste=True) as ler:
            self.assertEqual(ler(C.addressof(data),13),b'leitura local')
        with self.assertRaises(ValueError):
            with processo(os.getpid()):
                self.fail('Aceitou outro executável')
