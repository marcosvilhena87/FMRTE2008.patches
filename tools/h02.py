"""Fase 03.5. Reconhecimento estrito 52395 antes de 747 e 749."""
from collections import Counter
import struct
from . import a05_integrado,m01
from .verificar import SHA,analisar,contar,exigir,resumo

H=bytes.fromhex
FINAL='9257ba11bf1718ed0682835be1f754ee3c47c6e2e13a2f5200ec9f78af1b18f6'
PLANO=dict(versao=18,id='PT-H02-lab',build=52395,original=SHA,resultado=FINAL)
PERFIS=((236,0x015ab414,0x015ab12c),(292,0x015ea0d4,0x015e9cdc))
MARCAS=((12,0x015e9848),(24,0x015e9884),(36,0x015e98fc))
ERRO=H('1473db01000a7a')


def num(n):
    return b'\x20'+struct.pack('<i',n)


def guarda(expr,ok):
    return expr+bytes([ok,len(ERRO)])+ERRO


def validar(r):
    # A variável local 0 é Int32 em ambos os métodos.
    tipo=H('027be8020004')
    entrada=H('03') if r==747 else H('027bd9020004')
    ler=H('2857020006')
    def bloco(t):
        delta,player,person=PERFIS[t]
        o=entrada+(num(delta)+H('59') if t else b'')
        p=entrada if t else o+num(delta)+H('58')
        def read(base,n=0):
            return base+(num(n)+H('58') if n else b'')+ler
        tags=guarda(read(entrada)+num(person if t else player),0x2e)
        tags+=guarda(read(o if t else p)+num(player if t else person),0x2e)
        offsets=((868,32),(869,20),(1275,48) if t else (749,284)) if r==747 else (
            (748,280),(749,284),(750,288),(753,316))
        b=b''.join(guarda(b'\x7e'+struct.pack('<I',0x04000000+f)+num(v),0x2e)
                   for f,v in offsets)
        b+=tags+read(o,48)+H('0a')
        b+=guarda(H('06')+num(65536),0x2f)+guarda(H('06195f'),0x2c)
        b+=guarda(H('06')+num(0x7fffffcf),0x31)
        # B não pode sobrepor a ficha nem conter o ponteiro de sobrenome.
        b+=guarda(H('06')+o+H('59')+num(47)+H('58')+num(delta+208+47),0x34)
        b+=guarda(read(p,48)+H('0659')+num(48),0x34)
        for off,marca in MARCAS:
            b+=guarda(read(H('06'),off)+num(marca),0x2e)
        b+=tags+guarda(read(o,48)+H('06'),0x2e)
        b+=guarda(read(p,48)+H('0659')+num(48),0x34)
        return b
    comum=bloco(0)
    hibrido=guarda(tipo+H('17'),0x2e)+bloco(1)
    if r==749:
        hibrido+=ERRO  # P02 ainda não permite salvar com base PERSON.
    prefixo=guarda(entrada+num(65536+292),0x2f)
    prefixo+=guarda(entrada+num(0x7ffffc00),0x31)+guarda(entrada+H('195f'),0x2c)
    return (prefixo+tipo+H('3a')+struct.pack('<i',len(comum)+5)+comum+
            H('38')+struct.pack('<i',len(hibrido))+hibrido)


def corpo(r,old):
    if r==747:
        # V0 já contém B. Manter guardas de leitura H01, sem trocar literais.
        return validar(r)+old[:7]+old[0x14:]
    # Sem envio de contagens ou do ponteiro de sobrenome nesta experiência.
    return validar(r)+old[0x62:0xec]+old[0x104:]


def montar(dados):
    c={}
    analisar(dados,corpos=c)
    base=a05_integrado.preparar(dados,a05_integrado.PLANO)[0]
    b=bytearray(base)
    # Reserva mapeada em leitura após os recursos. Diretório e RVAs intactos.
    inicio=0x9ec00
    exigir(struct.unpack_from('<4I',b,0x1a8)==(0x4880,0x9c000,0x4a00,0x9a200),'Seção de recursos')
    area=bytearray()
    for r in (747,749):
        p,old,_=c[r]
        code=corpo(r,old)
        contar(code,Counter())
        hdr=bytearray(dados[p-12:p])
        exigir(hdr[:2]==H('1330'),'Cabeçalho')
        struct.pack_into('<HI',hdr,2,4,len(code))
        pos=m01.RVA+14*(r-1410)
        exigir(struct.unpack_from('<I',b,pos)[0]==p-12+0x1e00,'MethodDef')
        struct.pack_into('<I',b,pos,0xa0a00+len(area))
        area+=hdr+code+bytes(-len(code)%4)
    n=(len(area)+511)&~511
    exigir(0x4a00+n<=0x6000,'Limite de seção')
    b[inicio:inicio]=area.ljust(n,b'\0')
    for off,value in [(0x1a8,0x4a00+len(area)),(0x1b0,0x4a00+n),(0x1dc,inicio+n),(0xa0,0x4c00+n)]:
        struct.pack_into('<I',b,off,value)
    return bytes(b)


def preparar(dados,plano):
    exigir(plano==PLANO and type(plano['versao']) is int and type(plano['build']) is int,'Manifesto H02')
    b=montar(dados)
    exigir(resumo(b)==FINAL,'Resultado H02')
    return b,dict(original=SHA,resultado=FINAL,experimental=True,aviso='Laboratório 52395. Não instalar.')
