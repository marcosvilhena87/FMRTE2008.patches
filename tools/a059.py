"""Réplica de auditoria. A entrega do lote ao hospedeiro usa uma lista descartável."""
from collections import Counter
from .a057_lab import replica as base
from .verificar import SHA, analisar, contar, exigir, resumo

FINAL = "a4526b6dd61b964f3aeaf9e24b27d128a8a60ea9607c4a978b01e2c47b7fb205"
PLANO = dict(versao=11,id="PT-A06-lote-lab",original=SHA,resultado=FINAL)


def replica(original):
    c = {}
    analisar(original,corpos=c)
    b = bytearray(base(original,True))
    p = c[1085][0]
    # Após validar todo o lote, publicar V11 na lista privada e sair do try.
    # O bloco de Relations iniciava em 260 e ainda é alvo de salto interno.
    h = bytes.fromhex
    b[p+239:p+260] = h('02 7b30040004 6ff400000a 110b 6f4800000a 26 0000')
    b[p+260:p+272] = h('dd')+(980-265).to_bytes(4,'little')+bytes(7)
    exigir(b[p+750:p+756]==h('09 6fed020006'),'Chamada inesperada')
    b[p+750:p+756] = bytes(6)
    contar(b[p:p+981],Counter())
    return bytes(b)


def preparar(dados,plano):
    exigir(plano==PLANO and type(plano['versao']) is int,'Receita inválida')
    b = replica(dados)
    exigir(resumo(b)==FINAL,'Imagem de auditoria divergente')
    return b,dict(original=SHA,resultado=FINAL,experimental=True,
                  aviso='Réplica exclusiva do hospedeiro de testes. Não iniciar.')
