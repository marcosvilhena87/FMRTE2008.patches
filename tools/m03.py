"""PT-M03-lab. Validação de gravação e fechamento sobre M02."""
import csv
import struct
from collections import Counter
from . import m01,m02
from .verificar import SHA,analisar,contar,exigir,resumo

H=bytes.fromhex
FINAL='fa502bd6216a1b5775b3ce8e8c6da2e0460355499c9390084b8ea8df43e58e61'
PLANO=dict(versao=16,id='PT-M03-lab',original=SHA,resultado=FINAL)
CAB=['rid','origem','abrir','gravar','fechar_original','bytes','finally_novo','rva_novo']


def servico(il,byte):
    call=il.index(H('288a050006'))
    exigir(il[call+5]==38,'Retorno de 1418')
    tamanho=il[8:call-2]
    exigir(tamanho==H('048e69')+H('1759')*byte,'Largura')
    # Inicializar saída. Exigir pedido positivo, retorno não nulo e contagem exata.
    code=bytearray(H('051654')+tamanho+H('163100'))
    saltos=[len(code)-1]
    code+=il[:call+5]+H('2c00')
    saltos.append(len(code)-1)
    code+=H('120028bc02000a')  # IntPtr local para Int32 em x86
    code+=tamanho+H('3300')
    saltos.append(len(code)-1)
    code+=il[call+6:]
    for p in saltos:
        code[p]=len(code)-p-1
    code+=H('1473db01000a7a')
    contar(bytes(code),Counter())
    return bytes(code)


def montar(dados):
    c={}
    analisar(dados,corpos=c)
    out=bytearray(m02.preparar(dados,m02.PLANO)[0])
    linhas=[x for x in m01.consumidores(dados) if '1411/' not in x[3]]
    exigir([x[0] for x in linhas]==[602,603,604,605,1394] and 1418 not in c,'Rotas')
    def mover(r,bloco,pos,fim):
        p,il,_=c[r]
        tabela=m01.RVA+14*(r-1410)
        exigir(struct.unpack_from('<I',out,tabela)[0]==p-12+0x1e00,'RVA')
        out[p-12:p+len(il)]=bytes(12+len(il))
        exigir(pos+len(bloco)<=fim and not any(out[pos:pos+len(bloco)]),'Espaço')
        out[pos:pos+len(bloco)]=bloco
        struct.pack_into('<I',out,tabela,pos+0x1e00)
    # Reusar espaços liberados em M02 sem ampliar o arquivo.
    grade=[]
    for linha,n,pos in zip(linhas,['8','4','2','1','2 4 8'],[0x3f448,0x3f49c,0x9a100,0x9a154,0x3ee9c]):
        r=linha[0]
        bloco,h=m02.corpo(dados,c,r,linha)
        mover(r,bloco,pos,0x3f044 if r==1394 else 0x3f510 if pos<0x40000 else 0x9a200)
        grade.append(linha[:5]+[n,f'{h:04X}',f'{pos+0x1e00:08X}'])
    struct.pack_into('<I',out,0x180,0x9a1a8-512)
    for r,pos in [(1412,0x2a190),(1413,0x2a1e0)]:
        p,il,_=c[r]
        code=servico(il,r==1412)
        hdr=bytearray(dados[p-12:p])
        struct.pack_into('<I',hdr,4,len(code))
        mover(r,hdr+code,pos,0x2a2a0)
    return bytes(out),grade


def preparar(dados,plano):
    exigir(plano==PLANO and type(plano['versao']) is int,'Manifesto M03')
    b,_=montar(dados)
    exigir(resumo(b)==FINAL,'Resultado M03')
    return b,dict(original=SHA,resultado=FINAL,experimental=True,aviso='Somente CLR isolado')


if __name__=='__main__':
    import sys
    from pathlib import Path
    _,grade=montar(Path(sys.argv[1]).read_bytes())
    csv.writer(sys.stdout,lineterminator='\n').writerows([CAB]+grade)
