"""Réplica em memória. Substituir I/O por contagens e dados sintéticos."""
import struct
from . import a05_integrado,a057_lab,a057,m01
from .a054 import campo,inc
from .verificar import analisar,exigir

H=bytes.fromhex


def replica(original,mutante=False):
    c={}
    analisar(original,corpos=c)
    out=bytearray(a05_integrado.montar(original))
    lab=a057_lab.replica(original)
    for r in (653,714,747,780,843,957,1319):
        p,old,_=c[r]
        out[p:p+len(old)]=lab[p:p+len(old)]
    p,old,_=c[1085]
    _,labels=a057.codigo(old)
    # Remover somente as mensagens modais e propagar a falha ao teste.
    i,j,k=(p+labels[x] for x in ('sucesso','catch','fim'))
    # Entregar V11 ao observador ArrayList recebido como sender.
    out[i:j-2]=H('03744a000001110b6fcd01000a26').ljust(j-i-2,b'\0')
    out[j:k-2]=H('26fe1a')+bytes(k-j-5)
    if mutante:
        clear=H('09147de302000409147de4020004')
        x=out.index(clear,p,i)
        out[x:x+len(clear)]=bytes(len(clear))

    def tabela(r):
        return m01.RVA+14*(r-1410)

    def pos(r):
        return struct.unpack_from('<I',out,tabela(r))[0]-0x1e00

    # O vetor de leitura inicializado pelo próprio 1411 contém zeros.
    q=pos(1411)+12
    exigir(out[q+22:q+27]==H('2889050006'),'Leitura')
    out[q+11:q+27]=H('040b17').ljust(16,b'\0')
    # Espaço deixado pelo antigo 1394. Conservar ambas as verificações M03.
    cursor=c[1394][0]-12
    for r,start,end in [(1412,11,31),(1413,9,27)]:
        q=pos(r)
        hdr=bytearray(out[q:q+12])
        n=struct.unpack_from('<I',hdr,4)[0]
        code=out[q+12:q+12+n]
        exigir(code[end-5:end]==H('288a050006'),'Gravação')
        # Na tentativa 1376, devolver sucesso com um byte a menos.
        largura=code[3:start-3]
        stub=inc(1272)+largura+campo(126,1272)+campo(126,1376)+H('fe0159d30a17')
        code[start-1]+=len(stub)-(end-start)
        code[start:end]=stub
        struct.pack_into('<I',hdr,4,len(code))
        exigir(cursor+12+len(code)<=c[1394][0]+297 and not any(out[cursor:cursor+12+len(code)]),'Reserva')
        out[cursor:cursor+12+len(code)]=hdr+code
        struct.pack_into('<I',out,tabela(r),cursor+0x1e00)
        cursor=(cursor+12+len(code)+3)&~3
    return bytes(out)
