"""Pré-ensaio da 52395. Leitura do FM e simulação exclusiva em cópias Python."""
import argparse
import json
from pathlib import Path
from .a0513 import LISTA, u, amostra, exigir, mapa, processo
from .a05131 import verificar, vinculos
from .a05133 import Replica


def capturas(ler):
    ids=(2111614,2882)
    rows=mapa()
    def capturar():
        leituras={}
        def copiar(p,n):
            dado=bytes(ler(p,n))
            exigir(leituras.setdefault((p,n),dado)==dado,'Leitura mudou durante a captura')
            return dado
        a=amostra(copiar,ids,rows,auditar=vinculos)
        return a,leituras

    (fichas,blocos),leituras=capturar()
    exigir(((fichas,blocos),leituras)==capturar(),'Par ou vetor instável')
    # Preservar as referências de identidade lidas fora dos blocos de amostra.
    for ficha in fichas:
        for row in rows:
            if int(row['grupo'])>=3:
                continue
            vetor=u(blocos[LISTA-4],4)
            raiz=u(blocos[vetor],4*ficha['indice'])
            coluna='comum' if ficha['id']==ids[0] else 'hibrido'
            ref=u(blocos[raiz],int(row[coluna]))
            if ref:
                exigir(all(ref+4<=p or p+len(v)<=ref for p,v in blocos.items() if p!=ref),
                       'Referência sobreposta')
                exigir(ref not in blocos or blocos[ref]==leituras[ref,4],'Referência ambígua')
                blocos[ref]=leituras[ref,4]

    return fichas,blocos,leituras


def preparar(ler):
    fichas,blocos,leituras=capturas(ler)
    def replay(p,n):
        return leituras[p,n]
    r=verificar(replay)
    exigir(r['fichas']==fichas,'Reprodução inconsistente')
    r['fase']='02.13.4'
    r['simulacao']='recusada'
    if (all(r['comparacao_0213'].values()) and fichas[1]['vinculos']==['FULL']
            and fichas[0]['vinculos']==[]):
        # Replica precisa apenas dos registros selecionados, mas amostra percorre
        # também as demais entradas. Reproduzir sondas externas por tabela privada.
        for n,ret in ((2,2),(1,1),(2,0)):
            copia=Replica(blocos,sondas=leituras)
            estado=copia.executar(transferidos=n,retorno=ret)
            exigir(estado==('confirmada' if ret==2 else 'restaurada'),'Falha na réplica')
            exigir(copia.foto()==(copia.previsto(2) if ret==2 else copia.antes),'Imagem divergente')
        r['simulacao']='uma_alteracao_e_duas_restauracoes_em_copias'
    return r


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pid',type=int)
    ap.add_argument('saida',type=Path)
    args=ap.parse_args()
    try:
        exigir(0<args.pid<2**32,'PID inválido')
        with processo(args.pid) as ler:
            resultado=preparar(ler)
        with args.saida.open('x',encoding='utf8') as f:
            json.dump(resultado,f,ensure_ascii=False,indent=2)
        print(resultado['simulacao'],'Zero envios ao jogo.',args.saida)
    except (ValueError,OSError) as e:
        ap.error(str(e))
