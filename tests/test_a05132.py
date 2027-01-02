"""Bancada de bytes privada. Nenhum acesso a processo."""
import unittest
from struct import pack_into
from test_a05131 import banco
from tools.a05131 import verificar
from tools.a0513 import mapa


def preparar():
    b=banco(2)  # LOAN adicional para detectar dano mesmo fora do caso real
    o=0x30000
    for i in [0,1]:
        obj=b.blocos[o-i*65536]
        obj[27]=0x72
        obj[30]=0x71
        b.blocos[o-i*65536+1024][47:50]=bytes([14,11,3] if not i else [2,3,4])
    pack_into('<II',b.blocos[o+4000],40,0x50000,2)
    b.blocos[0x50000]=bytearray(8)
    pack_into('<II',b.blocos[0x50000],0,0x50100,0x50200)
    for p in (0x50100,0x50200):
        b.blocos[p]=bytearray(b'abcdef')
    return b


def imagem(b):
    return {p:bytes(v) for p,v in b.blocos.items()}


def reverter(b,antes,previsto):
    if imagem(b)!=previsto:
        raise ValueError('conflito')
    b.blocos[0x30000][28:30]=antes[0x30000][28:30]


class Peso5132(unittest.TestCase):
    def test_isolamento(self):
        for n in (1,2):
            b=preparar()
            b.blocos[0x30000][456]=n
            antes=imagem(b)
            a=verificar(b.ler)
            origem,destino=a['fichas']
            self.assertEqual(a['previa']['mascara'],16383)
            self.assertFalse(a['gravacao_autorizada'])
            previsto=antes.copy()
            obj=antes[0x30000]
            previsto[0x30000]=obj[:28]+bytes([85,0])+obj[30:]
            pack_into('<h',b.blocos[0x30000],28,origem['campos'][764])
            self.assertEqual(imagem(b),previsto)
            novo=verificar(b.ler)
            self.assertEqual(novo['fichas'][0],origem)
            destino['campos'][764]=85
            self.assertEqual(novo['fichas'][1],destino)
            reverter(b,antes,previsto)
            self.assertEqual(imagem(b),antes)

    def test_conflito(self):
        for p in [0x20000,0x30000,0x30000+8000,0x40000,0x30000+6000,0x50100]:
            b=preparar()
            antes=imagem(b)
            b.blocos[0x30000][28]=85
            previsto=imagem(b)
            b.blocos[p][-1]^=1
            conflito=imagem(b)
            with self.assertRaises(ValueError):
                reverter(b,antes,previsto)
            self.assertEqual(imagem(b),conflito)

    def test_p02_p07(self):
        rows=mapa()
        self.assertEqual([int(r['hibrido']) for r in rows if r['ressalva']=='P02'],[336,340,344,372])
        for r in rows:
            if r['ressalva']=='P02':
                self.assertEqual(292+int(r['comum'])-int(r['hibrido']),236)
        self.assertEqual([(r['base'],r['hibrido']) for r in rows if r['ressalva']=='P07'],
                         [('HAB','48'),('HAB','49')])
        self.assertEqual([r['campo'] for r in rows if not (16383 & (1<<int(r['grupo'])))],['764'])
