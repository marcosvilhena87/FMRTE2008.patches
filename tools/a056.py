"""PT-A05.4 experimental. Montagem específica do RID 1085."""
import struct
from collections import Counter
from .verificar import SHA, analisar, contar, exigir, resumo

FINAL = "254a743d7d50a6237abec1b858af07a366e3d9f7145aa4f1d7d3df1af171cd67"
PLANO = dict(versao=8, id="PT-A05.4-lab", original=SHA, resultado=FINAL)


def codigo(old, privado=False):
    b = bytearray()
    nomes, desvios = {}, {}

    def marca(nome):
        nomes[nome] = len(b)

    def il(hexadecimal):
        b.extend(bytes.fromhex(hexadecimal))

    def salto(op, nome, tamanho=1):
        b.append(op)
        desvios[len(b)] = (nome,tamanho)
        b.extend(bytes(tamanho))

    # V1: índice do lote, V4: índice da verificação, V11: Player[] via object[].
    # V3 é uma única instância privada da origem. V2 nunca é currentP.
    lista = "02 7b30040004 6ff400000a "
    atual = "02 7b2c040004 "
    index = "02 7b2b040004 "
    ptr = "6fd1020006 "
    ident = "6fd3020006 "
    size = "28ee020006 "
    resolve = "280c030006 "
    ctor = "73e8020006 "
    alvo = "110b 07 9a 742f000002 0c "
    il(lista+"6f3e00000a 8d03000001 130b 110b 8e")
    salto(0x2c,"veto")
    il(index+size)
    salto(0x34,"veto")  # bge.un.s
    il(index+resolve+"0b 07")
    salto(0x2c,"veto")
    il("07 "+atual+ptr)
    salto(0x33,"veto")
    il("07 "+ctor+"0d 09 "+ident+"0b 07")
    salto(0x2c,"veto")
    il("07 "+atual+ident)
    salto(0x33,"veto")
    il("09 14 7de3020004 09 14 7de4020004")
    il("16 0b")
    salto(0x2b,"ler")
    marca("veto")
    il("7232950070 73db01000a 7a")
    marca("ler")
    il(lista+"07 6f2d01000a 790400001b 28fe00000a 1304")
    il("1104 "+size)
    salto(0x34,"veto")
    il("1104 "+index)
    salto(0x2e,"veto")
    il("1104 "+resolve+"1304 1104")
    salto(0x2c,"veto")
    il("1104 09 "+ptr)
    salto(0x2e,"veto")
    il("1104 "+ctor+"0c 08 "+ident)
    salto(0x2c,"veto")
    il("08 "+ident+"09 "+ident)
    salto(0x2e,"veto")
    il("16 1304")
    salto(0x2b,"comparar")
    marca("anterior")
    il("110b 1104 9a 742f000002 "+ptr+"08 "+ptr)
    salto(0x2e,"duplicado")
    il("110b 1104 9a 742f000002 "+ident+"08 "+ident)
    salto(0x2e,"duplicado")
    il("1104 17 58 1304")
    marca("comparar")
    il("1104 07")
    salto(0x32,"anterior")
    il("110b 07 08 a2 07 17 58 0b 07 110b 8e 69")
    salto(0x3f,"ler",4)
    il("16 0b")
    salto(0x2b,"destino")
    marca("duplicado")
    salto(0x38,"veto",4)
    marca("destino")
    il(alvo+"09 08 "+ptr+"6fd2020006")
    for a,z in ((0x65,0x7b),(0x8c,0xa2),(0xb3,0xc9),(0xda,0xfc)):
        b.extend(old[a:z])
    marca("opcoes")
    il("16 1304")
    marca("opcao")
    il("02 7b35040004 1104 6f3f00000a")
    salto(0x39,"proxima",4)
    il("1104")
    b.extend(old[0x127:0x2e0])
    marca("proxima")
    il("1104 17 58 25 1304 1f0f")
    salto(0x3f,"opcao",4)
    b.extend(old[0x303:0x309])
    il("07 17 58 0b 07 110b 8e 69")
    salto(0x3f,"destino",4)
    if not privado:
        b.extend(old[0x32c:0x349])
    salto(0xde,"fim")
    marca("catch")
    if privado:
        il("7a")
    else:
        il("26")
        b.extend(old[0x34d:0x358])
        salto(0xde,"fim")
    marca("fim")
    il("2a")
    for pos,(nome,n) in desvios.items():
        b[pos:pos+n]=(nomes[nome]-pos-n).to_bytes(n,'little',signed=True)
    return bytes(b),nomes


def montar(dados, privado=False):
    c = {}
    analisar(dados,corpos=c)
    p, antigo, _ = c[1085]
    exigir(len(antigo)==940 and dados[p+940:p+944]==bytes.fromhex("414c0000"),
           "Layout inesperado")
    corpo, labels = codigo(antigo,privado)
    limites = set()
    contar(corpo,Counter(),limites)
    exigir(set(labels.values())<=limites, "Rótulo inválido")
    # Uma cláusula fat de captura. O laço indexado não cria enumeradores.
    eh = struct.pack("<7I",0x1c41,0,0,labels["catch"],labels["catch"],
                     labels["fim"]-labels["catch"],0x01000089)
    janela = corpo + bytes(-len(corpo)%4) + eh
    exigir(len(janela)<=1016,"Método excedido")
    b = bytearray(dados)
    struct.pack_into("<I",b,p-8,len(corpo))
    b[p:p+1016] = janela.ljust(1016,b'\0')
    return bytes(b)


def preparar(dados,plano):
    exigir(plano==PLANO and type(plano.get("versao")) is int,"Receita inválida")
    saida=montar(dados)
    exigir(resumo(saida)==FINAL,"Hash do piloto")
    return saida,dict(original=SHA,resultado=FINAL,experimental=True,
                      aviso="Somente laboratório offline. Não abrir em partida.")
