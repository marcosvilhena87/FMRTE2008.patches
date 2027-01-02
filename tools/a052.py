"""PT-A05.2 experimental. Uma única janela do manipulador 1085."""
from collections import Counter
from .verificar import analisar, contar, exigir, resumo, SHA

FINAL = "39ba85b58e3dfcf9823bdd7e6302f7863ef29c5cbd12b1a7e8320297b2503d77"
PLANO = dict(versao=6, id="PT-A05.2-lab", original=SHA, resultado=FINAL)


def janela(replica=False):
    # V1 recebe índice e depois ponteiro. Falhas convergem no catch original.
    b = bytearray()
    def emit(hexadecimal):
        b.extend(bytes.fromhex(hexadecimal))
    emit("2b 02 14 7a")  # throw null encaminha ao catch sem alcançar o aviso de sucesso
    def falha(op):
        delta = 2 - len(b) - 2
        exigir(-128 <= delta < 0, "Desvio fora do intervalo")
        b.extend((op, delta & 255))

    atual = "02 7b2c040004 "
    ptr = "6fd1020006 "
    ident = "6fd3020006 "
    emit("1200 28fe00000a 0b 07 16")
    falha(0x32)
    emit("02 7b2b040004 07")
    falha(0x2e)
    if not replica:
        emit("07 280c030006 0b")
    emit("07")
    falha(0x2c)
    emit(atual + ptr + "07")
    falha(0x2e)
    if replica:
        emit("03 742f000002 0c " + atual + "0d")
    else:
        emit("07 73e8020006 0c " + atual + ptr + "73e8020006 0d")
    emit("08 " + ident + "09 " + ident)
    falha(0x2e)
    emit("09 " + ident + atual + ident)
    falha(0x33)
    emit("09 07 6fd2020006 09 14 7de3020004 09 14 7de4020004")
    for campo, acesso in (("e6","7b81030004 7d81030004"),
                          ("e2","6f8e020006 6f8f020006"),
                          ("e1","7bbf020004 7dbf020004"),
                          ("e5","6f16030006 6f17030006")):
        emit("09 7b"+campo+"020004 08 7b"+campo+"020004 "+acesso)
    return b


def montar(dados, replica=False):
    c = {}
    analisar(dados, corpos=c)
    pos, corpo, _ = c[1085]
    codigo = janela(replica)
    exigir(len(codigo) <= 216, "Janela excedida")
    novo = bytearray(corpo)
    novo[0x24:0xfc] = codigo.ljust(216, b'\0')
    if replica:
        # Dados privados, sem construtores do jogo, savePlayer ou caixas de diálogo.
        novo[0x303:0x309] = bytes(6)
        novo[0x32c:0x349] = bytes(0x1d)
        novo[0x34b:0x3a9] = bytes(0x5e)
        novo[0x34b] = 0x7a  # propagar a exceção recebida
    contar(bytes(novo), Counter())
    exigir(len(novo)==940, "Tamanho")
    return dados[:pos]+novo+dados[pos+940:]


def preparar(dados, plano):
    exigir(plano == PLANO and type(plano.get('versao')) is int, "Receita inválida")
    saida = montar(dados)
    exigir(resumo(saida)==FINAL,"Hash do piloto")
    return saida, dict(original=SHA, resultado=FINAL, experimental=True,
                       aviso="Somente laboratório. Não usar em partida.")
