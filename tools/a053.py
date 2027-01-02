"""Revisão independente da janela 001E–00FB. Somente laboratório."""
from collections import Counter
from .verificar import analisar, contar, exigir, resumo, SHA

FINAL = "7f1aaaea2e0e4b74b3edfcf730a6032e959099f9bd639ae3b686fb8b26a6b23d"
PLANO = dict(versao=7, id="PT-A05.3-lab", original=SHA, resultado=FINAL)


def janela(replica=False):
    b = bytearray()
    desvios = []

    def incluir(codigo):
        b.extend(bytes.fromhex(codigo))

    def veto(op):
        b.append(op)
        desvios.append(len(b))
        b.append(0)

    incluir("790400001b 28fe00000a 0b 07 16")
    veto(0x32)
    incluir("02 7b2b040004 07")
    veto(0x2e)
    if not replica:
        incluir("07 280c030006 0b")
    incluir("07")
    veto(0x2c)
    # V3 guarda currentP até o construtor. A pilha retém só o ID esperado.
    incluir("02 7b2c040004 0d 09 6fd1020006 07")
    veto(0x2e)
    if replica:
        incluir("03 742f000002 0c 09 6fd3020006")
    else:
        incluir("07 73e8020006 0c 09 6fd3020006 09 6fd1020006 73e8020006 0d")
    incluir("09 6fd3020006")
    veto(0x33)
    incluir("08 6fd3020006 09 6fd3020006")
    erro = bytes.fromhex("72 32950070 73 db01000a 7a" if replica else "14 7a")
    b.extend((0x33,len(erro)))  # IDs distintos seguem para o redirecionamento
    for d in desvios:
        exigir(0 <= len(b)-d-1 < 128, "Salto inválido")
        b[d] = len(b)-d-1
    b.extend(erro)
    incluir("09 07 6fd2020006 09 14 7de3020004 09 14 7de4020004")
    return b


def montar(dados, replica=False):
    c = {}
    analisar(dados, corpos=c)
    pos, original, _ = c[1085]
    trecho = janela(replica)
    # Reutiliza as quatro transferências de ponteiro e Relations do original.
    for a,b in ((0x65,0x7b),(0x8c,0xa2),(0xb3,0xc9),(0xda,0xfc)):
        trecho.extend(original[a:b])
    exigir(len(trecho)<=222, "Espaço insuficiente")
    novo = bytearray(original)
    novo[30:252] = trecho.ljust(222,b'\0')
    if replica:
        novo[0x303:0x309] = bytes(6)
        novo[0x32c:0x349] = bytes(29)
        novo[0x34b:0x3a9] = b'\x7a'+bytes(93)
    contar(bytes(novo),Counter())
    exigir(len(novo)==940, "RID 1085")
    return dados[:pos]+novo+dados[pos+940:]


def preparar(dados, plano):
    exigir(plano == PLANO and type(plano.get('versao')) is int, "Receita inválida")
    saida = montar(dados)
    exigir(resumo(saida)==FINAL, "Hash do piloto")
    return saida, dict(original=SHA,resultado=FINAL,experimental=True,
                        aviso="Somente laboratório offline.")
