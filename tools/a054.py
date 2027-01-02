"""Réplica privada. Não fornece receita de instalação ou acesso a processos."""
from collections import Counter
from .a053 import montar
from .verificar import analisar, contar, exigir, resumo

HASH = '01b0e19da075334c82dc74b099133c0c663dd460332406116915c9e7cbf7b9f7'


def campo(op, rid):
    return bytes([op]) + (0x04000000 + rid).to_bytes(4,'little')


def inc(rid):
    return campo(0x7e,rid) + bytes.fromhex('17 58') + campo(0x80,rid)


def replica(original):
    corpos, campos = {}, {}
    analisar(original, corpos=corpos, campos=campos)
    for rid in (866,867,870,1272,1375,1376,1377):
        exigir(campos[0x04000000+rid][1:] == (22,53), 'Contador inválido')
    saida = bytearray(montar(original,True))

    def corpo(rid, codigo):
        inicio, antigo, _ = corpos[rid]
        exigir(len(codigo) <= len(antigo), 'Corpo excedido')
        novo = codigo.ljust(len(antigo)-1,b'\0') + b'\x2a'
        contar(novo,Counter())
        saida[inicio:inicio+len(antigo)] = novo

    # 357 e 364 originais. Cada chamada a 602–605 só conta tentativas
    # e o endereço simbólico. Flag 1377 simula retorno curto, sem escrita.
    for rid, largura in enumerate((8,4,2,1),602):
        codigo = inc(1272) + campo(0x7e,1375) + b'\x02\x58' + campo(0x80,1375)
        codigo += campo(0x7e,1377) + bytes([0x2c,2,0x16,0x2a,0x16+largura])
        corpo(rid,codigo)
    # Falha configurável antes ou depois das guardas contratuais.
    def falhar(flag):
        return (campo(0x7e,866)+campo(0x7e,flag)+bytes.fromhex(
            '33 0b 72 32950070 73 db01000a 7a'))
    _, save, _ = corpos[749]
    prefixo = inc(866)+falhar(867)
    codigo = prefixo.ljust(0xae,b'\0') + save[0xae:0xd4] + falhar(1376) + inc(870)
    corpo(749,codigo)
    pos, evento, _ = corpos[1085]
    exigir(evento[0x303:0x309].hex()=='096fed020006','Chamada 749')
    saida[pos+0x303:pos+0x309] = evento[0x303:0x309]
    exigir(resumo(saida)==HASH,'Imagem privada divergente')
    return bytes(saida)


def controle(original):
    # Contraprova: retirar somente as duas atribuições de null na réplica.
    c = {}
    analisar(original,corpos=c)
    b = bytearray(replica(original))
    p = c[1085][0]+0x7e
    exigir(b[p:p+14].hex()=='09147de302000409147de4020004','Guarda contratual')
    b[p:p+14] = bytes(14)
    return bytes(b)
