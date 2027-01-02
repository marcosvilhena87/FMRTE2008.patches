"""Réplica de dois destinos. Nunca abrir em partida."""
import struct
from . import h01,a055,a057,m01
from .verificar import analisar,exigir


def replica(dados):
    c={}
    analisar(dados,corpos=c)
    b=bytearray(h01.preparar(dados,h01.PLANO)[0])
    synthetic=a055.imagem(dados)
    for r in (653,714,843,957,1319):
        p,old,_=c[r]
        b[p:p+len(old)]=synthetic[p:p+len(old)]
    def pos(r):
        return struct.unpack_from('<I',b,m01.RVA+(r-1410)*14)[0]-0x1e00+12
    # Conservar toda a validação clínica e criar apenas subobjetos sintéticos.
    p=pos(747)
    n=struct.unpack_from('<I',b,p-8)[0]
    i=p+n-(672-0x62)
    q=c[747][0]
    init=synthetic[q:q+150].rstrip(b'\0')
    exigir(len(init)<150,'Construtores')
    b[i:i+0x1ad-0x62]=init.ljust(0x1ad-0x62,b'\0')
    b[p+n-70:p+n-1]=bytes(69)
    # Suprimir as quatro gravações aninhadas, preservar os despachos contratuais.
    p=pos(749)
    i=p+struct.unpack_from('<I',b,p-8)[0]-(309-0x62-24)
    exigir(b[i:i+6]==bytes.fromhex('027be2020004'),'Janela de 749')
    b[i:i+0xae-0x62]=bytes(0xae-0x62)
    p,old,_=c[1085]
    _,labels=a057.codigo(old)
    i,j,k=(p+labels[x] for x in ('sucesso','catch','fim'))
    b[i:j-2]=bytes(j-i-2)
    b[j:k-2]=bytes.fromhex('26fe1a')+bytes(k-j-5)
    return bytes(b)
