"""Identifica duas capturas binárias de uma mesma raiz O, sem abrir processos."""
import argparse
import json
from pathlib import Path
from struct import unpack_from
from .verificar import exigir


def identificar(primeira, segunda, build):
    exigir(type(build) is int and build==52395,'Build sem validação')
    def ler(b):
        exigir(isinstance(b,bytes) and len(b)>=4,'Cabeçalho ausente')
        raiz=unpack_from('<I',b)[0]
        perfis={0x015ab414:('jogador',236,0x015ab12c),
                0x015ea0d4:('jogador-técnico',292,0x015e9cdc)}
        exigir(raiz in perfis,'Raiz desconhecida')
        nome,p,tag=perfis[raiz]
        exigir(len(b)>=p+24,'Captura incompleta')
        exigir(unpack_from('<I',b,p)[0]==tag,'PERSON incompatível')
        ident=unpack_from('<i',b,p+20)[0]
        exigir(ident>0,'ID inválido')
        return dict(perfil=nome,person=p,id=ident,peso=unpack_from('<h',b,28)[0])
    a,b=ler(primeira),ler(segunda)
    exigir(a==b,'Perfil, ID ou peso instável')
    return a


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--build',type=int,required=True)
    ap.add_argument('primeira',type=Path)
    ap.add_argument('segunda',type=Path)
    args=ap.parse_args()
    if args.primeira.samefile(args.segunda):
        ap.error('Forneça duas capturas independentes')
    try:
        print(json.dumps(identificar(args.primeira.read_bytes(),args.segunda.read_bytes(),args.build)))
    except ValueError as e:
        ap.error(str(e))
