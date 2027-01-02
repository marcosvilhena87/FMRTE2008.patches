"""Classificação somente em banco sintético da build 52395."""
from collections import Counter
from .a054 import campo
from .a059 import replica as anterior
from .verificar import SHA, analisar, contar, exigir, resumo

FINAL = "33c4dd1d6e9a24dc2dd18649e62ae078fda687b2866774f77cc22a02cecf6385"
PLANO = dict(versao=12,id="PT-A06-perfil-lab",build=52395,original=SHA,resultado=FINAL)
h = bytes.fromhex
ERRO = h('7232950070 73db01000a 7a')


def numero(n):
    return b'\x20'+n.to_bytes(4,'little',signed=True)


def guarda(expr, op):
    return expr+bytes([op,len(ERRO)])+ERRO


def carga():
    ler = h('2857020006')
    def leitura(delta):
        return h('03')+numero(delta)+h('58')+ler

    def perfil(tipo,person,tag):
        # O permanece a chave da ficha. Só PlayerInfo recebe P no híbrido.
        base = h('03')+(numero(person)+h('58') if tipo else b'')
        id_atual = leitura(person+20)
        return (guarda(leitura(person)+numero(tag),0x2e)
                +h('02')+bytes([22+tipo])+campo(125,744)
                +h('02')+id_atual+campo(125,734)
                +guarda(h('02')+campo(123,734)+h('16'),0x30)
                +h('02')+base+bytes([22+tipo])+h('73ca020006')+campo(125,737)
                +guarda(id_atual+h('02')+campo(123,734),0x2e)
                +guarda(leitura(person)+numero(tag),0x2e)
                +guarda(leitura(0)+numero(0x015ea0d4 if tipo else 0x015ab414),0x2e))

    comum = perfil(0,236,0x015ab12c)+h('2a')
    return (guarda(h('03')+numero(65536),0x2f)
            +guarda(h('03 19 5f'),0x2c)
            +h('02 03')+campo(125,729)
            +leitura(0)+numero(0x015ab414)+h('40')+len(comum).to_bytes(4,'little')
            +comum+guarda(leitura(0)+numero(0x015ea0d4),0x2e)
            +perfil(1,292,0x015e9cdc)+h('2a'))


def replica(original):
    c = {}
    analisar(original,corpos=c)
    b = bytearray(anterior(original))
    def instalar(n,code):
        p,a,_=c[n]
        exigir(len(code)<=len(a) and code[-1]==42,'Corpo inesperado')
        code=code[:-1].ljust(len(a)-1,b'\0')+b'\x2a'
        contar(code,Counter())
        b[p:p+len(a)]=code

    # 1272 marca o endereço com BOOL falso. 1376 ajusta a contagem.
    # Nenhuma chamada nativa. O vetor de saída continua alocado até em falha.
    instalar(1411,c[1411][1][:8]+h('05 03 69')+campo(126,1272)
             +h('3303 15 2b07 04')+campo(126,1376)+h('58 54 06 2a'))
    for n,width in ((598,2),(599,4)):
        tamanho=bytes([22+width])
        consultar=h('737d050006 02 d3')+tamanho+h('1200 6f83050006 26 06')+tamanho
        # Valores sintéticos em células indexadas por endereço, após validar a contagem.
        # Se 866 coincidir, somente a próxima leitura desse endereço falhará.
        armar=h('02')+campo(126,866)+h('3306 02')+campo(128,1272)
        instalar(n,guarda(consultar,0x2e)+armar+campo(126,669)+h('02 94')+
                 (h('68') if n==598 else b'')+h('2a'))
    instalar(780,c[780][1])
    instalar(714,c[714][1])
    # Mesma escolha de deslocamento de 715. Não carregar campos fora do ensaio.
    def peso(offset):
        ler=h('03')+campo(126,offset)+h('58 2856020006')
        return (h('02')+ler+campo(125,712)
                +guarda(ler+h('02')+campo(123,712),0x2e)+h('2a'))
    instalar(715,h('02 03')+campo(125,703)+h('02')+campo(123,724)
             +bytes([0x2c,len(peso(1293))])+peso(1293)+peso(764))
    instalar(747,carga())
    return bytes(b)


def preparar(dados,plano):
    exigir(plano==PLANO and all(type(plano[k]) is int for k in ('versao','build')),'Receita inválida')
    b=replica(dados)
    exigir(resumo(b)==FINAL,'Réplica divergente')
    return b,dict(original=SHA,resultado=FINAL,experimental=True,
                  aviso='Banco sintético. Não iniciar como editor.')
