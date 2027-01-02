"""Dados sintéticos. Índice 21 repete endereço de 20 e 22 repete o ID."""
from .a055 import imagem
from .a056 import montar
from .a054 import campo, inc
from .verificar import analisar, exigir, resumo

HASH = "01cb4366ebf144c979e1ed92bb8ac28451f636378de37720223ad5935561a34d"


def replica(original):
    c = {}
    analisar(original,corpos=c)
    b = bytearray(imagem(original))
    p = c[1085][0]
    b[p-12:p+1016] = montar(original,True)[p-12:p+1016]
    p,old,_ = c[780]
    code = bytes.fromhex('02 1f15 3303 1f14 2a 02 2a')
    b[p:p+len(old)] = code[:-1].ljust(len(old)-1,b'\0') + b'\x2a'
    p,old,_ = c[747]
    # A cada carga, avançar a leitura sintética da origem e contar instâncias.
    # 12 é outro índice com ID da origem. 22 recebe ID de 20.
    extra = bytearray()
    for k,ident in ((12,10),(22,20)):
        extra.extend(bytes([3,31,k,51,8,2,31,ident])+campo(0x7d,734))
    extra.extend(bytes.fromhex('03 1f0a 3318')+inc(1377)+inc(1375))
    exigir(not any(b[p+150:p+150+len(extra)]),"Reserva privada")
    b[p+150:p+150+len(extra)] = extra
    exigir(resumo(b)==HASH,'Réplica divergente')
    return bytes(b)
