"""Fase 02.13.1. Auditoria somente em leitura na build 52395."""
import argparse
import json
from pathlib import Path
from .a0513 import conferir, exigir, processo, sha, u

FULL=0x12a7f74
LOAN=0x154cf9c
ANTERIOR='998d23a2d3f08598e60c4a7b9618b88b28734e585634edf46481a5dc7dff64ad'


def vinculos(obj,p,bloco):
    exigir(u(obj,p+156)==0x159cc44,'Coleção de contratos incompatível')
    base,n=u(obj,p+160),obj[p+164]
    exigir(n<=127 and bool(base)==bool(n),'Quantidade ou vetor de contratos inconsistente')
    refs=bloco(base,n*4) if n else b''
    tipos=[]
    full=loan='ausente'
    for i in range(n):
        addr=u(refs,i*4)
        # Registrar o cabeçalho separadamente para determinar a extensão antes de ler.
        tag=u(bloco(addr,4))
        exigir(tag in (FULL,LOAN),'Tipo contratual não reconhecido')
        tamanho=84 if tag==FULL else 64
        dados=tag.to_bytes(4,'little')+bloco(addr+4,tamanho-4)
        if tag==FULL:
            exigir(full=='ausente','Mais de um FULL')
            full=sha(b''.join(dados[a:a+b] for a,b in
                     ((16,4),(24,4),(32,4),(37,1),(39,11),(72,12))))
            tipos.append('FULL')
        else:
            exigir(loan=='ausente','Mais de um LOAN')
            loan=sha(dados)
            tipos.append('LOAN')
    return full,loan,dict(vinculos=tipos,quantidade=n)


def verificar(ler):
    r=conferir(ler,auditar=vinculos)
    a,b=r['fichas']
    r['fase']='02.13.1'
    r['comparacao_0213']=dict(
        origem_sem_vinculos=not a['vinculos'],
        contrato_destino=b['contrato']==ANTERIOR,
        contagens=[x['clinica'] for x in (a,b)]==[
            dict(lesao=0,suspensao=0,dias=0),dict(lesao=0,suspensao=1,dias=2)],
        pesos=[x['campos'][764] for x in (a,b)]==[85,72])
    r['bloqueios']=['sem_homologacao_de_escrita','P02','P07']
    if not all(r['comparacao_0213'].values()):
        r['bloqueios'].append('divergencia_0213')
    if b['emprestimo']!='ausente':
        r['bloqueios'].append('emprestimo_destino')
    return r


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pid',type=int)
    ap.add_argument('saida',type=Path)
    args=ap.parse_args()
    try:
        exigir(0<args.pid<2**32,'PID inválido')
        with processo(args.pid) as ler:
            resultado=verificar(ler)
        with args.saida.open('x',encoding='utf8') as f:
            json.dump(resultado,f,ensure_ascii=False,indent=2)
        print('Vinculos de Dorinel:',resultado['fichas'][1]['vinculos'])
        print('Zero envios. Gravacao bloqueada.',args.saida)
    except (ValueError,OSError) as e:
        ap.error(str(e))
