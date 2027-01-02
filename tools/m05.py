"""Fase 03.7. Experimento de ano isolado em Detalhes, jogador comum 52395."""
import struct
from collections import Counter
from . import h01,m01
from .verificar import SHA,analisar,contar,exigir,resumo

H=bytes.fromhex
FINAL='98c2967bc922e84c5294018d55811589f3e7c8b378502a128d21f600c2b92f7a'
PLANO=dict(versao=20,id='PT-M05-lab',build=52395,original=SHA,resultado=FINAL)


def codigo():
    # Assinatura local de 1099. V0=O, V3=ID, V4=índice, V5=data editada,
    # V6=ano carregado, V9=ordinal, V10=ano editado, V11=data no ano inicial.
    def num(n):
        return b'\x20'+struct.pack('<i',n)
    def ld(i):
        return bytes([17,i])
    def st(i):
        return bytes([19,i])
    def field(n):
        return b'\x7b'+struct.pack('<I',0x04000000+n)
    def guard(expr,ok=0x2e):
        return expr+bytes([ok,7])+H('1473db01000a7a')
    def read(off,short=False):
        return ld(0)+num(off)+H('58')+H('2856020006' if short else '2857020006')
    player=H('02')+field(541)
    info=player+field(737)
    index=H('02')+field(540)
    loaded=info+field(718)
    day=info+field(717)
    # Conferir a seleção e os dois marcadores antes de usar os deslocamentos.
    def identity():
        return (guard(index+ld(4))+guard(ld(4)+H('28ee020006'),0x37)
                +guard(ld(4)+H('280c030006')+ld(0))
                +guard(read(0)+num(0x015ab414))+guard(read(236)+num(0x015ab12c))
                +guard(read(256)+ld(3)))
    def date(year):
        return guard(read(308,True)+ld(9))+guard(read(310,True)+ld(year))
    b=guard(H('02')+field(542),0x2c)+guard(player+field(744),0x2c)
    b+=guard(info+field(724),0x2c)
    b+=player+field(729)+st(0)+index+st(4)+player+field(734)+st(3)
    b+=guard(ld(0)+num(65536),0x2f)+guard(ld(0)+num(0x7ffffc00),0x31)
    b+=guard(ld(0)+H('195f'),0x2c)+guard(ld(3)+H('16'),0x30)
    b+=guard(info+field(703)+ld(0))+loaded+st(6)+day+st(9)
    b+=H('027bf00100046f7501000a')+st(5)+H('1205282801000a')+st(10)
    # Mesmo ordinal e mesma data civil. Rejeitar deslocamento por ano bissexto.
    b+=guard(H('1205287601000a1759')+ld(9))
    b+=H('120b')+ld(6)+H('1205287e02000a1205287f02000a282501000a')
    b+=guard(H('120b287601000a1759')+ld(9))
    b+=identity()+date(6)+ld(6)+ld(10)+H('33012a')
    b+=identity()+guard(player+field(729)+ld(0))+guard(loaded+ld(6))+date(6)
    b+=guard(ld(0)+num(310)+H('58')+ld(10)+H('68285c02000618'))
    b+=identity()+date(10)
    b+=info+ld(10)+H('686fc10200062a')
    contar(b,Counter())
    return b


def montar(dados):
    c={}
    analisar(dados,corpos=c)
    base=h01.preparar(dados,h01.PLANO)[0]
    p,old,_=c[423]
    exigir(len(old)==348 and old[342:]==H('6fed0200062a'),'Detalhes')
    sig=dados[c[1099][0]-4:c[1099][0]]
    exigir(sig==H('86000011'),'Locais')
    code=codigo()
    body=struct.pack('<HHI',0x3013,5,len(code))+sig+code
    vs,rva,raw,start=struct.unpack_from('<4I',base,0x1a8)
    exigir(start+raw==len(base)-512 and rva==0x9c000,'Seção')
    pos=start+raw
    extra=(len(body)+511)&~511
    exigir(raw+extra<=0x6000,'Limite PE')
    b=bytearray(base[:pos]+body.ljust(extra,b'\0')+base[pos:])
    table=m01.RVA+14*(423-1410)
    exigir(struct.unpack_from('<I',b,table)[0]==p-12+0x1e00,'RVA 423')
    for off,val in [(table,rva+raw),(0x1a8,raw+len(body)),(0x1b0,raw+extra),
                    (0x1dc,pos+extra),(0xa0,raw+extra+512)]:
        struct.pack_into('<I',b,off,val)
    return bytes(b)


def preparar(dados,plano):
    exigir(plano==PLANO and type(plano['versao']) is int and type(plano['build']) is int,'Manifesto M05')
    b=montar(dados)
    exigir(resumo(b)==FINAL,'Resultado M05')
    return b,dict(original=SHA,resultado=FINAL,experimental=True,aviso='Somente laboratório. Detalhes restrito ao ano.')
