import ctypes as C
import os
from contextlib import nullcontext
from struct import pack_into
from unittest import TestCase,skipUnless
from unittest.mock import patch
from test_a05132 import preparar,imagem
from tools import a05136 as t


class Ciclo(TestCase):
    def setUp(self):
        self.b=preparar()
        self.b.blocos[0x30000][456]=1
        self.antes=imagem(self.b)
        self.r={}
        self.calls=[]
        # Referência sintética apenas na bancada.
        self.mock=patch.object(t,'comparar',lambda r:dict(r,pre_ensaio_conforme=True))
        self.mock.start()
        self.addCleanup(self.mock.stop)

    def escrever(self,p,v):
        self.assertEqual(p,0x30000+28)
        self.calls.append(v)
        pack_into('<h',self.b.blocos[0x30000],28,v)
        return True,2

    def test_completo(self):
        t.ciclo(self.b.ler,self.escrever,self.r)
        self.assertEqual(self.calls,[85,72])
        self.assertEqual(self.antes,imagem(self.b))
        self.assertTrue(self.r['dupla_leitura_final'])
        self.assertEqual([x['peso'] for x in self.r['verificacoes']],[72,85,85,72])

    def test_recusa_loan(self):
        self.b.blocos[0x30000][456]=2
        with self.assertRaises(ValueError):
            t.ciclo(self.b.ler,self.escrever,self.r)
        self.assertFalse(self.calls)

    def test_conflito(self):
        for addr in (0x20000,0x30000+8000,0x30000+6000,0x30000+1024):
            self.b=preparar()
            self.b.blocos[0x30000][456]=1
            self.calls=[]
            def enviar(p,v):
                self.escrever(p,v)
                self.b.blocos[addr][-1]^=1
                return True,2
            with self.assertRaisesRegex(ValueError,'Conflito'):
                t.ciclo(self.b.ler,enviar,self.r)
            self.assertEqual(self.calls,[85])

    def test_incerteza(self):
        for peso in (85,72):
            for resultado in [(True,1),(True,0),(True,3),(False,2)]:
                self.calls=[]
                def enviar(p,v):
                    self.escrever(p,v)
                    return resultado if v==peso else (True,2)
                with self.assertRaises(ValueError):
                    t.ciclo(self.b.ler,enviar,self.r)
                self.assertEqual(self.calls,[85,72])
                self.assertEqual(self.antes,imagem(self.b))
                self.assertFalse(self.r['aprovado'])

    def test_falha_leitura(self):
        falhou=[]
        def ler(p,n):
            if self.calls and not falhou:
                falhou.append(p)
                raise OSError('transitória')
            return self.b.ler(p,n)
        with self.assertRaises(OSError):
            t.ciclo(ler,self.escrever,self.r)
        self.assertEqual(self.calls,[85,72])
        self.assertEqual(self.antes,imagem(self.b))

    def test_sem_efeito(self):
        with self.assertRaises(ValueError):
            t.ciclo(self.b.ler,lambda p,v:(False,0),self.r)
        self.assertEqual(len(self.r['envios']),1)
        self.assertEqual(self.antes,imagem(self.b))

    @skipUnless(os.name=='nt','Windows')
    def test_windows_privado(self):
        alvo=C.c_int16(72)
        def bancada(ler,enviar,r):
            for peso in (85,72):
                self.assertEqual(enviar(C.addressof(alvo),peso),(True,2))
                self.assertEqual(alvo.value,peso)
        with patch.object(t,'processo',return_value=nullcontext(None)),patch.object(t,'ciclo',bancada):
            t.executar(os.getpid(),{})
