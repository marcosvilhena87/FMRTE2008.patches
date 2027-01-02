"""Aplicar à v21 apenas a instrumentação isolada da prova de clonagem."""
from pathlib import Path
import sys
from . import h01,h01_lab
from .verificar import exigir,resumo

def replica(orig,pilot):
    exigir(resumo(pilot)=='f100f6ea03498d85bf4a975fa4fe0716d1d541d89ba0f2bf603f50dfa3fbda2c','v21')
    base=h01.montar(orig)
    fixture=h01_lab.replica(orig)
    out=bytearray(pilot)
    # 749 tem outro início para o despacho dos objetos na v21.
    start=0x9f578+12
    len_749=int.from_bytes(out[start-8:start-4],'little')
    tail=start+len_749-187
    exigir(out[tail:tail+6]==bytes.fromhex('027be2020004'),'Despachos')
    for i,(x,y) in enumerate(zip(base,fixture)):
        if x!=y and not (start<=i<start+2149):
            exigir(out[i]==x,'Sobreposição na réplica')
            out[i]=y
    out[tail:tail+76]=bytes(76)
    return bytes(out)

if __name__=='__main__':
    a,b,c=map(Path,sys.argv[1:])
    c.write_bytes(replica(a.read_bytes(),b.read_bytes()))
