"""PT-M02-lab. M01 e validação centralizada com finally nos 16 leitores."""
import csv
import struct
from collections import Counter
from . import m01
from .verificar import SHA,analisar,contar,exigir,resumo

H=bytes.fromhex
FINAL='76018fa7e0ff95b26405c5caed6b78b0321d19f7efdf4adc448fe94ef26a10b2'
PLANO=dict(versao=15,id='PT-M02-lab',original=SHA,resultado=FINAL)
GRUPOS=[(594,601,0x2a190),(1344,1348,0x3f044),(1372,1374,0x3f510)]
LEITORES=[i for a,b,_ in GRUPOS for i in range(a,b+1)]
CAB=['rid','origem','abrir','leituras','fechar_original','tamanho_solicitado','finally_novo','rva_novo']
TAMANHOS=['32 por pedido','2 x comprimento','1 por pedido','1','2','4','argumento','8',
          'variável','20480','variável','20480','variável','2','4','8']


def alinhar(n):
    return (n+3)&~3


def corpo(dados,c,r,linha):
    p,il,lim=c[r]
    hdr=bytearray(dados[p-12:p])
    ini=int(linha[2],16)+5
    fim=int(linha[4],16)
    h=fim-(1 if r<1000 else 6)
    exigir(ini in lim and h in lim and il[fim:fim+5]==H('6f82050006'),'Limite da proteção')
    # Os desvios originais até h passam a alcançar leave.s na mesma posição.
    for i in lim:
        if 43<=il[i]<=68 or il[i] in (221,222):
            n=1 if il[i]<=55 or il[i]==222 else 4
            alvo=i+1+n+int.from_bytes(il[i+1:i+1+n],'little',signed=True)
            exigir(ini<=i<h and ini<=alvo<=h,'Salto externo')
        exigir(il[i]!=69,'Switch não auditado')
    handler=il[h:fim+5]+H('dc')
    code=il[:h]+bytes([0xde,len(handler)])+handler+il[fim+5:]
    contar(code,Counter())
    eh=[]
    if hdr[0]&8:
        s=alinhar(p+len(il))
        formato='<6I' if dados[s]==65 else '<HHBHBI'
        old=struct.unpack_from(formato,dados,s+4)
        exigir(old[0]==2 and old[3]+old[4]==h,'Finally anterior')
        eh.append(old)
    eh.append((2,ini,h+2-ini,h+2,len(handler),0))
    hdr[0]|=8
    struct.pack_into('<I',hdr,4,len(code))
    sec=bytes([65,4+24*len(eh),0,0])+b''.join(struct.pack('<6I',*v) for v in eh)
    if len(code)<256 and len(eh)==1:
        sec=H("01 10 00 00")+struct.pack("<HHBHBI",*eh[0])
    return bytes(hdr)+code.ljust(alinhar(len(code)),b'\0')+sec,h+2


def montar(dados):
    c={}
    analisar(dados,corpos=c)
    out=bytearray(m01.montar(dados))
    exigir(resumo(out)==m01.FINAL and 1417 not in c,'M01 ou importação divergente')
    linhas={x[0]:x for x in m01.consumidores(dados) if '1411/' in x[3]}
    exigir(list(linhas)==LEITORES,'Consumidores')
    def mover(r,novo):
        pos=m01.RVA+(r-1410)*14
        exigir(struct.unpack_from('<I',dados,pos)[0]==c[r][0]-12+0x1e00,'RVA original')
        struct.pack_into('<I',out,pos,novo+0x1e00)

    # A contagem de saída continua zero até o sucesso e o tamanho integral.
    p,orig,_=c[1411]
    exigir(orig[22:28]==H('2889050006 26'),'Chamada de 1417')
    code=orig[8:11]+orig[:8]+orig[11:27]+H('2c09 07 04 3305')+orig[28:]+H('14 73db01000a 7a')
    contar(code,Counter())
    hdr=bytearray(dados[p-12:p])
    struct.pack_into('<I',hdr,4,len(code))
    inicio=p-12-16
    exigir(not any(out[inicio:p-12]) and inicio+12+len(code)<=c[1412][0]-12,'Espaço de 1411')
    mover(1411,inicio)
    out[inicio:c[1412][0]-12]=(hdr+code).ljust(c[1412][0]-12-inicio,b'\0')

    # Ampliar somente o armazenamento de .text, preservando os RVAs das seções.
    topo=0x99d14
    fim=0x99e00
    exigir(not any(out[topo:fim]),'Cauda ocupada')
    out[fim:fim]=bytes(1024)
    for pos,valor in [(0x9c,0x99c00),(0x188,0x99c00),(0x1b4,0x99e00),(0x1dc,0x9e800)]:
        exigir(struct.unpack_from('<I',dados,pos)[0]==valor,'Seção divergente')
        struct.pack_into('<I',out,pos,valor+1024)
    grade=[]
    for a,b,end in GRUPOS:
        cursor=c[a][0]-12
        out[cursor:end]=bytes(end-cursor)
        for r in range(a,b+1):
            bloco,handler=corpo(dados,c,r,linhas[r])
            if r!=a:
                exigir(cursor+len(bloco)<=end,"Janela de leitores")
                novo=cursor
                cursor+=len(bloco)
            else:
                novo=topo
                topo+=len(bloco)
            exigir(topo<=fim+1024,'Excesso de código')
            mover(r,novo)
            out[novo:novo+len(bloco)]=bloco
            grade.append(linhas[r][:5]+[TAMANHOS[LEITORES.index(r)],f'{handler:04X}',f'{novo+0x1e00:08X}'])
    struct.pack_into('<I',out,0x180,topo-512)
    exigir(out[fim+1024:]==dados[fim:] and topo+0x1e00<=0x9c000,'Recursos')
    return bytes(out),grade


def preparar(dados,plano):
    exigir(plano==PLANO and type(plano['versao']) is int,'Manifesto M02')
    b,_=montar(dados)
    exigir(resumo(b)==FINAL,'Resultado M02')
    return b,dict(original=SHA,resultado=FINAL,experimental=True,aviso='Somente CLR isolado')


if __name__=='__main__':
    import sys
    from pathlib import Path
    _,grade=montar(Path(sys.argv[1]).read_bytes())
    csv.writer(sys.stdout,lineterminator='\n').writerows([CAB]+grade)
