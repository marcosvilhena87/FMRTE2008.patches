"""Clone Center em réplica descartável. Nenhum endereço pertence a um processo."""
from collections import Counter
from .a0510 import replica as anterior, h
from .a054 import campo, inc
from .a058 import RETORNO
from .verificar import SHA, analisar, contar, exigir, resumo

FINAL = "b6361e1fe410f9ec8139d473444ae3c3594dc2a2a0a735d0063544e1f0aeb641"
PLANO = dict(versao=13,id="PT-A06-click-lab",build=52395,original=SHA,resultado=FINAL)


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

    # Publicar e selecionar o lote somente depois da validação do RID 1085.
    # O adaptador da lista consome a seleção ainda no evento do botão.
    p=c[1085][0]
    exigir(b[p+239:p+260]==h('02 7b30040004 6ff400000a 110b 6f4800000a 26 0000'),'Entrega')
    b[p+239:p+272]=(h('02 7b30040004 25 6ff400000a 110b 6f4800000a 6f7900000a dd')
                    +(980-268).to_bytes(4,'little')+bytes(4))
    # O salto residual da v9 para 260 é inalcançável. Removê-lo para que
    # nenhuma aresta entre no operando da nova instrução.
    exigir(b[p+877]==0x38,'Desvio antigo')
    b[p+877:p+882]=bytes(5)
    contar(b[p:p+981],Counter())

    # A mesma guarda de leitura da v12 para campos de um byte.
    q=c[598][0]
    read=bytes(b[q:q+60])
    exigir(read[7]==read[17]==0x18,'Largura')
    instalar(597,read[:7]+h('17')+read[8:17]+h('17')+read[18:read.index(h('9468'))+1]+h('d2 2a'))

    # 1375 = BOOL, 1377 = contagem informada. Retorno falso prevalece.
    for rid in (1412,1413):
        stub=campo(126,1377)+h('d3 0a')+campo(126,1375)
        instalar(rid,stub.ljust(len(c[rid][1])-len(RETORNO),b'\0')+RETORNO)
    for rid in (603,604,605):
        # Mesmo uma tentativa sem confirmação pode alterar o banco.
        chamada=h('6f84050006') if rid==605 else h('6f85050006')
        instalar(rid,inc(870)+campo(126,669)+h('02 03')+campo(126,867)+
                 h('58 9e 737d050006 02 d3 14 1200')+chamada+h('06 2a'))
    return bytes(b)


def preparar(dados,plano):
    exigir(plano==PLANO and all(type(plano[k]) is int for k in ('versao','build')),'Receita inválida')
    b=replica(dados)
    exigir(resumo(b)==FINAL,'Réplica divergente')
    return b,dict(original=SHA,resultado=FINAL,experimental=True,
                  aviso='Somente laboratório com adaptador de lista e banco sintético.')
