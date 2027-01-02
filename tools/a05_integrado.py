"""Fase 03.4. Apenas a janela de 1085 sobre a base M03 verificada."""
from . import m03,a057
from .verificar import SHA,analisar,exigir,resumo

FINAL='d64018b1914c9a465730d22fe14e7cea9f3b6b3be5185ab4415cff4d4b0a573f'
PLANO=dict(versao=17,id='PT-M03-A05-lab',original=SHA,resultado=FINAL)


def montar(dados):
    c={}
    analisar(dados,corpos=c)
    p,old,_=c[1085]
    base=m03.preparar(dados,m03.PLANO)[0]
    janela=slice(p-12,p+1016)
    exigir(base[janela]==dados[janela],'Colisão no clique')
    click=a057.preparar(dados,a057.PLANO)[0][janela]
    exigir(sum(x!=y for x,y in zip(click,base[janela]))==510,'Delta do clique')
    out=bytearray(base)
    out[janela]=click
    for rid in (749,357,364):
        q,code,_=c[rid]
        exigir(out[q:q+len(code)]==code,'Gravador alterado')
    return bytes(out)


def preparar(dados,plano):
    exigir(plano==PLANO and type(plano['versao']) is int,'Manifesto A05 integrado')
    b=montar(dados)
    exigir(resumo(b)==FINAL,'Resultado A05 integrado')
    return b,dict(original=SHA,resultado=FINAL,experimental=True,aviso='Somente CLR isolado')
