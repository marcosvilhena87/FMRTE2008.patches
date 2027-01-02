"""Fase 03.8. Identidade em ficha separada, exclusiva para laboratório."""
import struct
from collections import Counter
from . import m05,m01,h01
from .h02 import H,num,guarda
from .h01 import ld,st,ler
from .verificar import SHA,analisar,contar,exigir,resumo

FINAL='f100f6ea03498d85bf4a975fa4fe0716d1d541d89ba0f2bf603f50dfa3fbda2c'
PLANO=dict(versao=21,id='PT-P02-lab',build=52395,original=SHA,resultado=FINAL)
SLOTS=(44,48,52,80)


def campo(i):
    return H('027b')+struct.pack('<I',0x04000000+i)


def cond(expr,op,bloco):
    return expr+bytes([op])+struct.pack('<i',len(bloco))+bloco


def bases():
    # V16=PLAYER, V18=PERSON. O campo 729 permanece intocado.
    tipo=campo(744)
    b=campo(729)+st(16)
    b+=guarda(ld(16)+num(65828),0x2f)+guarda(ld(16)+num(0x7ffffc00),0x31)
    b+=guarda(ld(16)+H('195f'),0x2c)
    def tag(i,v):
        return ler(ld(i))+H('25')+st(21 if i==16 else 22)+num(v)
    comum=ld(16)+num(236)+H('58')+st(18)
    comum+=guarda(tag(16,0x15ab414),0x2e)+guarda(tag(18,0x15ab12c),0x2e)
    hibrido=guarda(tipo+H('17'),0x2e)+ld(16)+st(18)+ld(18)+num(292)+H('59')+st(16)
    hibrido+=guarda(tag(18,0x15e9cdc),0x2e)+guarda(tag(16,0x15ea0d4),0x2e)
    b+=cond(tipo,0x3a,comum+H('38')+struct.pack('<i',len(hibrido)))+hibrido
    b+=ler(ld(16),48)+st(0)
    b+=guarda(ld(0)+num(65536),0x2f)+guarda(ld(0)+num(0x7fffffcf),0x31)+guarda(ld(0)+H('195f'),0x2c)
    b+=guarda(ld(0)+ld(16)+H('59')+H('1f2f58')+num(547),0x34)
    b+=guarda(ler(ld(18),48)+ld(0)+H('591f30'),0x34)
    b+=guarda(ler(ld(0),36)+num(0x15e98fc),0x2e)
    return b


def identidade():
    # V3=endereço selecionado, V4=novo, V6=anterior, V9=tabela esperada.
    b=guarda(campo(734)+H('16'),0x30)+guarda(ler(ld(18),20)+campo(734),0x2e)
    b+=H('16')+st(3)
    for i,off in enumerate(SLOTS):
        addr=ld(18)+bytes([31,off,88])
        # -1 é reservado ao hospedeiro para as três posições não solicitadas.
        diff=guarda(ld(3),0x2c)+addr+st(3)+campo(725+i)+st(4)+ler(ld(3))+st(6)
        diff+=num(0x15aa73c if i==3 else 0x150ff24)+st(9)
        b+=cond(campo(725+i)+H('15'),0x3b,diff)
    b+=guarda(ld(3),0x2d)+ld(4)+ld(6)+H('33012a')
    for i in (4,6):
        checks=guarda(ld(i)+num(65536),0x2f)+guarda(ld(i)+H('195f'),0x2c)
        checks+=guarda(ld(i)+ld(0)+H('591f30'),0x34)+guarda(ler(ld(i))+ld(9),0x2e)
        b+=cond(ld(i),0x39,checks)
    b+=guarda(ler(ld(18),20)+campo(734),0x2e)+guarda(ler(ld(3))+ld(6),0x2e)
    b+=guarda(ld(3)+ld(4)+H('285b0200061a'),0x2e)
    return b+guarda(ler(ld(3))+ld(4),0x2e)+H('2a')


def codigo(old):
    regular=guarda(campo(744),0x2c)
    for f,n in ((748,280),(749,284),(750,288),(753,316)):
        regular+=guarda(H('7e')+struct.pack('<I',0x04000000+f)+num(n),0x2e)
    regular+=old[0x62:0xec]+old[0x104:]
    b=bases()+h01.validar()+guarda(ler(ld(16),48)+ld(0),0x2e)
    b+=guarda(ler(ld(16))+ld(21),0x2e)+guarda(ler(ld(18))+ld(22),0x2e)
    b+=guarda(ler(ld(18),48)+ld(0)+H('591f30'),0x34)
    b+=cond(campo(737),0x3a,identidade())+regular
    contar(b,Counter())
    return b


def montar(dados):
    c={}
    analisar(dados,corpos=c)
    base=m05.preparar(dados,m05.PLANO)[0]
    pos=lambda r:struct.unpack_from('<I',base,m01.RVA+14*(r-1410))[0]-0x1e00
    p,end=pos(749),pos(423)
    code=codigo(c[749][1])
    exigir(len(code)<=end-p-12,'Janela de 749')
    b=bytearray(base)
    struct.pack_into('<I',b,p+4,len(code))
    b[p+12:end]=code.ljust(end-p-12,b'\0')
    return bytes(b)


def preparar(dados,plano):
    exigir(plano==PLANO and type(plano['versao']) is int and type(plano['build']) is int,'Manifesto P02')
    b=montar(dados)
    exigir(resumo(b)==FINAL,'Resultado P02')
    return b,dict(original=SHA,resultado=FINAL,experimental=True,aviso='Somente laboratório 52395')
