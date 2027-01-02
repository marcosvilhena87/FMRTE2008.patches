"""Fase 03.6. Reconhecimento de coleções 52395 sem gravador clínico."""
import struct
from collections import Counter
from . import h02,m01
from .h02 import H,guarda,num
from .verificar import SHA,analisar,contar,exigir,resumo

FINAL='5e32a451ce12954deb49047a46337c217d9f56b90cb0100941b1c3006c3e2081'
PLANO=dict(versao=19,id='PT-H01-lab',build=52395,original=SHA,resultado=FINAL)
# deslocamento, tabela da coleção, tabelas do elemento, extensão observada
COLECOES=((12,0x15e9848,0x129acc4,0x129acb8,25),
          (24,0x15e9884,0x15caf08,0x15caefc,41))


def ld(i):
    return bytes([17,i])


def st(i):
    return bytes([19,i])


def ler(ptr,n=0,byte=False):
    return ptr+(num(n)+H('58') if n else b'')+H('2855020006' if byte else '2857020006')


def ptr(val,ext):
    return (guarda(val+num(65536),0x2f)+guarda(val+num(0x7fffffff-ext),0x31)
            +guarda(val+H('195f'),0x2c)
            +guarda(val+ld(0)+H('59')+num(ext)+H('58')+num(48+ext),0x34))


def laco(corpo,i,limite):
    # índice = 0, teste antes da primeira iteração
    passo=ld(i)+H('1758')+st(i)
    teste=ld(i)+ld(limite)+H('3f')
    volta=len(corpo+passo+teste)+4
    return (H('16')+st(i)+H('38')+struct.pack('<i',len(corpo+passo))
            +corpo+passo+teste+struct.pack('<i',-volta))


def validar():
    # Reutilizar somente os locais Int32 da assinatura 0x11000086.
    # V0=B, V3/4=contagens, V6/9=vetores, V10/15=índices, V12=elemento.
    b=b''
    fim=b''
    for (off,tag,a,z,size),n,v in zip(COLECOES,(3,4),(6,9)):
        cab=guarda(ler(ld(0),off)+num(tag),0x2e)
        count=ler(ld(0),off+8,True)
        vec=ler(ld(0),off+4)
        b+=cab+count+st(n)+guarda(ld(n)+num(127),0x36)+vec+st(v)
        # Uma reserva vazia pode conservar o vetor. Não percorrer slots inativos.
        check=ptr(ld(v),508)
        b+=ld(v)+bytes([0x2c,len(check)])+check
        def item(i):
            return ler(ld(v)+ld(i)+H('1a5a58'))
        body=guarda(ld(v),0x2d)+item(10)+st(12)+ptr(ld(12),size)
        body+=guarda(ler(ld(12))+num(a),0x2e)+guarda(ler(ld(12),4)+num(z),0x2e)
        body+=ler(ld(12),size-1,True)+H('26')
        body+=laco(guarda(item(15)+ld(12),0x33),15,10)
        body+=guarda(item(10)+ld(12),0x2e)
        b+=laco(body,10,n)
        fim+=cab+guarda(count+ld(n),0x2e)+guarda(vec+ld(v),0x2e)
    return b+fim


def corpo(r,old):
    prefix=h02.validar(r)+validar()
    if r==747:
        return prefix+old[:7]+H('02')+ld(3)+H('7de002000402')+ld(4)+H('7ddf020004')+old[0x62:]
    return prefix+old[0x62:0xec]+old[0x104:]


def montar(dados):
    c={}
    analisar(dados,corpos=c)
    base=h02.preparar(dados,h02.PLANO)[0]
    sig=dados[c[1099][0]-4:c[1099][0]]
    exigir(sig==H('86000011'),'Assinatura local')
    b=bytearray(base[:0x9ec00])
    area=bytearray()
    for r in (747,749):
        p,old,_=c[r]
        code=corpo(r,old)
        contar(code,Counter())
        hdr=struct.pack('<HHI',0x3013,5,len(code))+sig
        struct.pack_into('<I',b,m01.RVA+14*(r-1410),0xa0a00+len(area))
        area+=hdr+code+bytes(-len(code)%4)
    n=(len(area)+511)&~511
    exigir(n+0x4a00<=0x6000,'Limite da seção')
    b+=area.ljust(n,b'\0')+base[-512:]
    for off,val in [(0x1a8,0x4a00+len(area)),(0x1b0,0x4a00+n),(0x1dc,0x9ec00+n),(0xa0,0x4c00+n)]:
        struct.pack_into('<I',b,off,val)
    return bytes(b)


def preparar(dados,plano):
    exigir(plano==PLANO and type(plano['versao']) is int and type(plano['build']) is int,'Manifesto H01')
    b=montar(dados)
    exigir(resumo(b)==FINAL,'Resultado H01')
    return b,dict(original=SHA,resultado=FINAL,experimental=True,aviso='Somente leitura clínica em laboratório')
