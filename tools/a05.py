"""Receita fixa para estudo offline. Não executa o editor."""
from collections import Counter
from .verificar import SHA, analisar, contar, exigir, resumo

FINAL = "854aba4f34f111a3ab3bc52f7501c7b5f359336ca55eeb33a49b7f3282262d7e"
PLANO = dict(versao=5, id="PT-A05-lab", original=SHA, resultado=FINAL)


def construir(dados):
    corpos, campos = {}, {}
    analisar(dados, corpos=corpos, campos=campos)
    pos, corpo, limites = corpos[1085]
    exigir(len(corpo) == 940 and dados[pos-12:pos].hex() == "1b300400ac03000081000011",
           "Cabeçalho inesperado")
    for rid in (739, 740):
        tipo, flags, _ = campos[0x04000000 + rid]
        exigir(tipo == 47 and flags & 7 == 6 and not flags & 0x30, "Campo incompatível")

    # V2 já contém o destino. V3 recebe um Player novo, não o próprio currentP.
    trecho = bytes.fromhex(
        "02 7b2c040004 6fd1020006 73e8020006 0d "  # new Player(currentP.Pointer)
        "09 08 6fd1020006 6fd2020006 "             # V3.Pointer = V2.Pointer
        "09 14 7de3020004 09 14 7de4020004"       # Contract e Loan nulos
    )
    # Conservar os subobjetos privados de V3. Reaproveitar os redirecionamentos
    # originais de ponteiros, sem repor as referências compartilhadas de currentP.
    blocos = [(0x38, 0x65, trecho), (0x7b, 0x8c, b""),
              (0xa2, 0xb3, b""), (0xc9, 0xda, b"")]
    novo = bytearray(corpo)
    for a, b, codigo in blocos:
        exigir(a in limites and b in limites and len(codigo) <= b-a, "Janela CIL")
        novo[a:b] = codigo.ljust(b-a, b"\0")
    novos = set()
    contar(bytes(novo), Counter(), novos)
    exigir(len(novo) == len(corpo) and novos >= {b for _, b, _ in blocos}, "Limites CIL")
    saida = dados[:pos] + bytes(novo) + dados[pos+len(corpo):]
    return saida, sum(x != y for x, y in zip(corpo, novo))


def preparar_a05(dados, plano):
    exigir(plano == PLANO and type(plano.get("versao")) is int, "Receita A05 inválida")
    saida, total = construir(dados)
    exigir(resumo(saida) == FINAL, "Imagem A05 divergente")
    return saida, dict(original=SHA, resultado=FINAL, rid=1085, bytes_alterados=total,
                       experimental=True, aviso="Laboratório offline. Não usar em partida.")
