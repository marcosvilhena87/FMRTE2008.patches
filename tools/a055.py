"""Réplica descartável para medir o percurso completo de savePlayer."""
from .a053 import montar
from .a054 import campo
from .verificar import analisar, contar, exigir, resumo
from collections import Counter

HASH = "2b0444bcc376cbe4275179c7812c43785d157e4b2ae07fbda79206255040e2ef"


def imagem(original):
    c = {}
    analisar(original,corpos=c)
    b = bytearray(montar(original))

    def substituir(n, corpo):
        p, antes, _ = c[n]
        exigir(len(corpo)<len(antes), 'Comprimento da réplica')
        codigo = corpo.ljust(len(antes)-1,b'\0') + b'\x2a'
        contar(codigo,Counter())
        b[p:p+len(antes)] = codigo

    # Índice sintético = endereço, sem acesso ao processo. Guardas clínicas
    # comparam zero com dois marcadores controlados pelo hospedeiro.
    substituir(780,b'\x02')
    substituir(599,b'\x16')
    for n,ptr in [(714,703),(843,871),(957,897),(653,694),(1319,1447)]:
        prefixo = c[n][1][:6]
        exigir(prefixo.hex()=='02288f00000a','Construtor')
        substituir(n,prefixo+b'\x02\x03'+campo(0x7d,ptr))

    # Cada carga cria objetos próprios. Campo 1377 fornece a leitura de peso.
    criar = bytearray()
    for f in (729,734):
        criar += b'\x02\x03' + campo(0x7d,f)
    for f,n in [(737,714),(738,653),(739,354),(740,362),(741,843),(742,957),(743,1319)]:
        criar += b'\x02'
        if n not in (354,362):
            criar += b'\x03'
            if n!=653:
                criar += b'\x16'
        criar += b'\x73'+(0x06000000+n).to_bytes(4,'little')+campo(0x7d,f)
    criar += b'\x02'+campo(0x7b,737)+campo(0x7e,1377)+b'\x03\x58'+bytes.fromhex('6fb5020006')
    substituir(747,criar)

    # Campo 669 é um int[] privado da classe dos serviços. O cursor avança
    # dois inteiros por chamada. Falha de capacidade lança exceção no CLR.
    par = campo(0x7e,669)+campo(0x7e,1272)
    for rid,width in enumerate((8,4,2,1),602):
        op = par+b'\x02\x9e'+par+bytes.fromhex('175803699e')
        op += campo(0x7e,1272)+bytes.fromhex('1858')+campo(0x80,1272)
        op += campo(0x7e,1376)+bytes([0x2c,2,0x16,0x2a,0x16+width])
        substituir(rid,op)
    # Manter integralmente a região de enumeração, exclusões e salvamento.
    p = c[1085][0]
    b[p+0x32c:p+0x349] = bytes(29)
    b[p+0x34b:p+0x3a9] = b'\x7a'+bytes(93)
    exigir(resumo(b)==HASH,'Imagem de ensaio divergente')
    return bytes(b)
