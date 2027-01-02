"""Experimento exclusivo em réplica sintética. Nunca gera editor operacional."""
from collections import Counter
from .a054 import campo, inc
from .a057_lab import replica as anterior
from .verificar import analisar, contar, exigir, resumo, SHA

FINAL = "f3e805006737bc06f98815068bd2dfa8c910479fbb8b454a1a9d3789e7ffa430"
PLANO = dict(versao=10, id="PT-A06-peso-lab", original=SHA, resultado=FINAL)
# BOOL falso invalida inclusive contagem integral. Em sucesso devolver
# o número de bytes, que o chamador deve comparar com a largura exata.
RETORNO = bytes.fromhex('2d04 05 15 54 2a 05 06 69 54 2a')


def replica(original):
    c = {}
    analisar(original, corpos=c)
    b = bytearray(anterior(original))
    h = bytes.fromhex

    def instalar(rid, corpo):
        p, old, _ = c[rid]
        exigir(len(corpo)<=len(old), 'Reserva insuficiente')
        corpo = corpo[:-1].ljust(len(old)-1,b'\0')+corpo[-1:]
        contar(corpo,Counter())
        b[p:p+len(old)] = corpo

    # Sem P/Invoke. Injetar bytes e BOOL no ponto em que a API retornaria.
    for rid in (1412,1413):
        a = c[rid][1]
        exigir(a[-16:]==h('288a050006 26 05 1200 28bc02000a 54 2a'),'Assinatura')
        stub = campo(126,1376)+h('d3 0a')+campo(126,1272)
        instalar(rid,stub.ljust(len(a)-11,b'\0')+RETORNO)

    # Banco int[] privado de ScanFunctions. Mesmo quando há falha, simular
    # efeito possível. 867 perturba o valor escrito para testar a releitura.
    banco = campo(126,669)
    instalar(598,banco+h('02 94 68 2a'))
    instalar(604,inc(866)+banco+h('02 03')+campo(126,867)+h(
        '58 9e 737d050006 02 d3 14 1200 6f85050006 06 2a'))

    info = campo(123,737)
    peso = info+h('6fb4020006')
    addr = info+campo(123,703)+campo(126,764)+h('58')
    erro = h('7232950070 73db01000a 7a')
    # 749 isolado. Exigir largura 2 e igualdade na leitura posterior.
    # Não há caminho para os blocos clínicos, identidade ou contratos.
    salvar = h('02')+addr+h('0a 06 02')+peso+h('285c020006 18')
    conferir = h('06 2856020006 02')+peso
    # Na réplica, 870 registra o endereço do último peso confirmado.
    confirmar = h('06')+campo(128,870)+h('2a')
    instalar(749,salvar+bytes([0x33,len(conferir)+2+len(confirmar)])+
             conferir+bytes([0x33,len(confirmar)])+confirmar+erro)

    # A validação global e os redirecionamentos são da v9. Aqui só peso
    # (opção 14) está autorizado. Comparar com a ficha privada do destino.
    p = c[1085][0]
    bloco = bytearray()
    def pular(codigo, op):
        bloco.extend(codigo+bytes([op]))
        bloco.extend((756-260-len(bloco)-4).to_bytes(4,'little',signed=True))
    pular(h('02 7b35040004 1f0e 6f3f00000a'),0x3a)
    pular(h('09')+peso+h('08')+peso,0x3b)
    bloco += h('08')+addr+h('2856020006 08')+peso+bytes([0x2e,len(erro)])+erro
    bloco += h('09 6fed020006')
    exigir(len(bloco)<496 and b[p+756]==7,'Limites')
    b[p+260:p+756] = bloco.ljust(496,b'\0')
    contar(b[p:p+981],Counter())
    return bytes(b)


def preparar(dados, plano):
    exigir(plano==PLANO and type(plano['versao']) is int,'Receita inválida')
    b = replica(dados)
    exigir(resumo(b)==FINAL,'Réplica divergente')
    return b,dict(original=SHA,resultado=FINAL,experimental=True,
                  aviso='Somente réplica sintética. Não iniciar como editor.')
