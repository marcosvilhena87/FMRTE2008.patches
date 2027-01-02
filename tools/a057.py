"""PT-A05.5 experimental. Um único método e uma seleção validada por lote."""
import struct
from collections import Counter
from .verificar import SHA, analisar, contar, exigir, resumo

FINAL = "5523ab354c1cb0d9f81f508d6a0509ed26999e82055203a6d984ab976677c995"
PLANO = dict(versao=9, id="PT-A05.5-lab", original=SHA, resultado=FINAL)


def codigo(old):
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

    lista = "02 7b30040004 6ff400000a "
    atual = "02 7b2c040004 "
    ptr = "6fd1020006 "
    ident = "6fd3020006 "
    # V11[0] é a origem privada. V11[1..N] são os destinos.
    il(lista+"6f3e00000a 17 58 8d03000001 25 130b 8e 17")
    salto(0x2e,"veto")
    il("16 0b")
    marca("ler")
    il("07")
    salto(0x2d,"chave")
    il("02 7b2b040004")
    salto(0x2b,"validar")
    marca("chave")
    il(lista+"07 17 59 6f2d01000a 790400001b 28fe00000a")
    # Vetar a chave da origem mesmo se a tabela mudar entre resoluções.
    il("25 02 7b2b040004")
    salto(0x33,"validar")
    marca("descartar")
    il("26")
    salto(0x2b,"veto")
    marca("validar")
    il("25 28ee020006")
    salto(0x34,"descartar")
    il("280c030006 25")
    salto(0x2c,"descartar")
    il("73e8020006 25 0c "+ident)
    salto(0x2c,"veto")
    il("07")
    salto(0x2d,"comecar")
    il("08 0d 09 "+ptr+atual+ptr)
    salto(0x33,"veto")
    il("09 "+ident+atual+ident)
    salto(0x2e,"guardar")
    marca("veto")
    il("7232950070 73db01000a 7a")
    marca("comecar")
    il("16 1304")
    marca("comparar")
    il("110b 1104 9a 742f000002 25 "+ptr+"08 "+ptr)
    salto(0x33,"distinto")
    il("26")
    salto(0x2b,"veto")
    marca("distinto")
    il(ident+"08 "+ident)
    salto(0x2e,"veto")
    il("1104 17 58 25 1304 07")
    salto(0x32,"comparar")
    marca("guardar")
    il("110b 07 08 a2 07 17 58 25 0b 110b 8e")
    salto(0x3f,"ler",4)
    il("09 14 7de3020004 09 14 7de4020004 17 0b")
    salto(0x38,"destino",4)
    marca("relacoes")
    b.extend(old[0xf0:0xfc])
    marca("opcoes")
    il("16 1304")
    marca("opcao")
    il("02 7b35040004 1104 6f3f00000a")
    salto(0x39,"proxima",4)
    il("1104")
    marca("switch")
    b.extend(old[0x127:0x2e0])
    marca("proxima")
    il("1104 17 58 25 1304 1f0f")
    salto(0x3f,"opcao",4)
    b.extend(old[0x303:0x309])
    il("07 17 58 25 0b 110b 8e 69")
    salto(0x2f,"sucesso")
    marca("destino")
    il("110b 07 9a 742f000002 0c 09 08 "+ptr+"6fd2020006")
    for a,z in ((0x65,0x7b),(0x8c,0xa2),(0xb3,0xc9),(0xda,0xf0)):
        b.extend(old[a:z])
    salto(0x38,"relacoes",4)
    marca("sucesso")
    b.extend(old[0x32c:0x349])
    salto(0xde,"fim")
    marca("catch")
    # Mesmos literais, propriedades e duas chamadas Show, sem object[6].
    b.extend(old[0x34b:0x358])
    il("72a2950070 1105 6f8100000a 72cb100070 1105 6f7402000a 28f100000a")
    il("72cb100070 1105 6f7502000a 285a01000a 288200000a 26")
    salto(0xde,"fim")
    marca("fim")
    il("2a")
    for pos,(nome,n) in desvios.items():
        b[pos:pos+n]=(nomes[nome]-pos-n).to_bytes(n,'little',signed=True)
    return bytes(b),nomes


def montar(dados):
    c = {}
    analisar(dados,corpos=c)
    p, antigo, _ = c[1085]
    exigir(len(antigo)==940 and dados[p+940:p+944]==bytes.fromhex("414c0000"),
           "Layout inesperado")
    corpo, labels = codigo(antigo)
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
