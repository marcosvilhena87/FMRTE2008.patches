"""PT-M01 exclusivo para laboratório CLR x86, sobre a imagem original."""
import csv
import struct
from collections import Counter
from .verificar import SHA,analisar,contar,exigir,resumo
from .fase03 import rotas

INICIO=0x3f914
FIM=0x3f990
RVA=0x7ae70
FINAL='bbe66ae407d713b1a6d73378dda42132a36d45852098ebfba722093b8da96586'
H=bytes.fromhex
PLANO=dict(versao=14,id='PT-M01-lab',original=SHA,resultado=FINAL)
CAB=['rid','leitor','abertura','operacoes','fechamento','finally_fechamento','campo_1495_para_1408','finally_existentes']


def consumidores(dados):
    grupos={}
    for _,rid,il,alvo,*_ in rotas(dados):
        if 1409<=alvo<=1413:
            grupos.setdefault(rid,[]).append((il,alvo))
    c={}
    analisar(dados,corpos=c)
    exigir(len(grupos)==21,'Consumidores')
    for rid,seq in grupos.items():
        exigir(seq[0][1]==1409 and seq[-1][1]==1410 and
               all(1411<=n<=1413 for _,n in seq[1:-1]),'Sequência divergente')
        _,b,lim=c[rid]
        novos=[i for i in lim if b[i:i+5]==H('737d050006')]
        a=int(seq[0][0],16)
        if novos:
            exigir(len(novos)==1 and novos[0]<a,'Instância local')
            tipo='local'
        else:
            exigir(b[a-6:a-4]==H('027b'),'Campo de instância')
            tipo='campo '+str(int.from_bytes(b[a-4:a-1],'little'))
        diretos=[i for i in sorted(lim) if b[i:i+5]==H('7bd7050004')]
        exigir(all(b[i+5:i+10]==H('2880050006') for i in diretos),'Uso direto desconhecido')
        # A imagem original usa cabeçalhos fat nesses 21 consumidores.
        p=c[rid][0]
        exigir(dados[p-11]==0x30,'Cabeçalho inesperado')
        finais=0
        if dados[p-12]&8:
            sec=(p+len(b)+3)&~3
            exigir(dados[sec] in (1,65),'Seção EH inesperada')
            grande=dados[sec]==65
            n=int.from_bytes(dados[sec+1:sec+(4 if grande else 2)],'little')
            for flags,_,_,inicio,largura,_ in struct.iter_unpack(
                    '<6I' if grande else '<HHBHBI',dados[sec+4:sec+n]):
                if flags==2:
                    finais+=1
                    exigir(not inicio<=int(seq[-1][0],16)<inicio+largura,'Fechamento em finally')
        yield [rid,tipo,seq[0][0],' '.join(f'{n}/{il}' for il,n in seq[1:-1]),seq[-1][0],'não',' '.join(f'{i:04X}' for i in diretos) or '-',finais]


def tiny(code):
    exigir(len(code)<=63,'Limite tiny')
    contar(code,Counter())
    return bytes([len(code)*4+2])+code


def montar(dados):
    c={}
    analisar(dados,corpos=c)
    p,a,_=c[1409]
    q,b,_=c[1410]
    exigir(p==INICIO+12 and q==p+44 and c[1411][0]==FIM+12,'Janela')
    exigir(dados[RVA-14:RVA-10]==H('14170400') and dados[RVA:RVA+4]==H('40170400')
           and dados[RVA+14:RVA+18]==H('90170400') and 1415 not in c,'MethodDef')
    # Guarda contra substituição, chamada original sem a cópia local da máscara.
    # Se o retorno é nulo, esvaziar a pilha e lançar antes de publicar.
    invalido=H('14 73db01000a 7a')
    abrir=(b[:6]+H('2d1c 02')+a[:5]+a[8:25]+H('25 2d09 26 26')+invalido+a[25:])
    exigir(len(abrir)==49,'Comprimento')
    # Zero é inativo. -1 não é enviado a CloseHandle. Só limpar após sucesso.
    limpar=H('02 16 d3 7dd7050004 2a')
    falha=b[15:26]
    fechar=(b[:6]+H('2d01 2a')+b[:6]+H('15 d3 2e0d')+b[:11]+H('2d0b')+falha+limpar)
    x,y=tiny(abrir),tiny(fechar)
    novo=INICIO+((len(x)+3)&~3)
    exigir(novo+len(y)<=FIM,'Espaço insuficiente')
    out=bytearray(dados)
    out[INICIO:novo]=x.ljust(novo-INICIO,b'\0')
    out[novo:FIM]=y.ljust(FIM-novo,b'\0')
    out[RVA:RVA+4]=(novo+0x1e00).to_bytes(4,'little')
    return bytes(out)


def preparar(dados,plano):
    exigir(plano==PLANO and type(plano['versao']) is int,'Manifesto M01')
    b=montar(dados)
    exigir(resumo(b)==FINAL,'Resultado M01')
    return b,dict(original=SHA,resultado=FINAL,experimental=True,
                  aviso='Somente laboratório. Exceções ainda não tratadas na interface.')


if __name__=='__main__':
    import sys
    from pathlib import Path
    csv.writer(sys.stdout,lineterminator='\n').writerows([CAB,*consumidores(Path(sys.argv[1]).read_bytes())])
