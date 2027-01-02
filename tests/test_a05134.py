"""Blocos serializados para a bancada privada do CLR. Referências são índices simbólicos."""
import sys
import unittest
from pathlib import Path
from test_a05132 import preparar
from tools.a05131 import verificar


def montar():
    b=preparar()
    # Raízes primeiro, seguidas pelos blocos indiretos sem lacunas.
    order=[0x20000,0x30000]+sorted(set(b.blocos)-{0x20000,0x30000})
    return b,order,b''.join(b.blocos[p] for p in order)


def validar(raw,peso):
    b,order,antes=montar()
    original=verificar(b.ler)
    esperado=bytearray(antes)
    esperado[444+28:444+30]=peso.to_bytes(2,'little')
    if raw!=esperado:
        raise ValueError('Divergência de bytes')
    i=0
    for p in order:
        n=len(b.blocos[p])
        b.blocos[p][:]=raw[i:i+n]
        i+=n
    original['fichas'][1]['campos'][764]=peso
    if verificar(b.ler)['fichas']!=original['fichas']:
        raise ValueError('Divergência de fichas ou vínculos')


class Ponte(unittest.TestCase):
    def test_imagem(self):
        b,order,raw=montar()
        self.assertEqual(len(b.blocos[0x20000]),444)
        self.assertEqual(verificar(b.ler)['fichas'][1]['vinculos'],['FULL','LOAN'])
        validar(raw,72)
        for i in (28,472,473,444+48,len(raw)-1):
            v=bytearray(raw)
            v[i]^=1
            with self.assertRaises(ValueError):
                validar(v,72)


if __name__=='__main__':
    pasta=Path(sys.argv[1])
    if sys.argv[2]=='montar':
        (pasta/'in.bin').write_bytes(montar()[2])
    else:
        validar((pasta/'after.bin').read_bytes(),85)
        validar((pasta/'back.bin').read_bytes(),72)
        print('A05134_BYTES_OK',len(montar()[2]))
