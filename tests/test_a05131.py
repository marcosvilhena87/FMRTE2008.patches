import unittest
from struct import pack_into
from test_a0513 import Banco
from tools.a05131 import verificar, LOAN


def banco(n=1):
    b=Banco()
    for o,p in [(0x20000,236),(0x30000,292)]:
        pack_into('<I',b.blocos[o],p+156,0x159cc44)
    b.blocos[0x30000][456]=n
    if n==2:
        b.blocos[0x30000+7000].extend((0x40000).to_bytes(4,'little'))
        b.blocos[0x40000]=bytearray(64)
        pack_into('<I',b.blocos[0x40000],0,LOAN)
    return b


class Auditoria(unittest.TestCase):
    def test_unico_sem_ler_fora(self):
        b=banco()
        antes={k:bytes(v) for k,v in b.blocos.items()}
        r=verificar(b.ler)
        self.assertEqual(antes,b.blocos)
        self.assertEqual(r['fichas'][1]['emprestimo'],'ausente')
        self.assertIn('divergencia_0213',r['bloqueios'])
        self.assertFalse(r['gravacao_autorizada'])
        self.assertEqual(r['previa']['envios'],0)

    def test_ordens(self):
        b=banco(2)
        for tipos in [['FULL','LOAN'],['LOAN','FULL']]:
            r=verificar(b.ler)
            self.assertEqual(r['fichas'][1]['vinculos'],tipos)
            self.assertIn('emprestimo_destino',r['bloqueios'])
            v=b.blocos[0x30000+7000]
            v[:]=v[4:]+v[:4]

    def test_recusas(self):
        for addr,off in [(0x30000,448),(0x30000,456),(0x40000,0),(0x30000+6000,4)]:
            b=banco(2)
            b.blocos[addr][off]^=128
            with self.assertRaises(ValueError):
                verificar(b.ler)
        for ref in [0,0x30000+8000,0x30000+6000,0x30000+28]:
            b=banco(2)
            pack_into('<I',b.blocos[0x30000+7000],4,ref)
            with self.assertRaises(ValueError):
                verificar(b.ler)

    def test_instabilidade(self):
        for addr in [0x40004,0x30000+8004,0x30000+6000]:
            b=banco(2)
            def ler(p,n):
                if p==addr:
                    b.blocos[p-4 if p!=0x30000+6000 else p][-1]^=1
                return b.ler(p,n)
            with self.assertRaisesRegex(ValueError,'divergem'):
                verificar(ler)

    def test_leitura_curta(self):
        b=banco(2)
        with self.assertRaisesRegex(ValueError,'parcial'):
            verificar(lambda p,n:b.ler(p,n)[:-1] if p==0x40004 else b.ler(p,n))
