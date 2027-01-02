"""Inventário estático de chamadas diretas. Não executa nem modifica o editor."""
import csv
from pathlib import Path
from .verificar import analisar, exigir
from .auditar_p0 import auditar

ROOT=Path(__file__).resolve().parents[1]
CAB=['achado','chamador','IL','alvo','opcode','pop_imediato']
ALVOS={1409:'M01',1410:'M01',1411:'M02',1412:'M03',1413:'M03',
       749:'M05',**dict.fromkeys(range(602,606),'M03')}


def rotas(dados):
    auditar(dados)
    c={}
    analisar(dados,corpos=c)
    linhas=[]
    for rid,(p,b,lim) in sorted(c.items()):
        for i in sorted(lim):
            if b[i] not in (40,111):
                continue
            alvo=int.from_bytes(b[i+1:i+5],'little')-0x06000000
            if alvo in ALVOS:
                linhas.append([ALVOS[alvo],rid,f'{i:04X}',alvo,
                               'call' if b[i]==40 else 'callvirt',
                               int(b[i+5:i+6]==b'\x26')])
    return linhas


def validar():
    def dados(nome):
        with (ROOT/'matriz'/nome).open(encoding='utf8') as f:
            return list(csv.DictReader(f))
    plano=dados('plano.csv')
    ids={r['id'] for r in plano}
    p0={r['id']:r for r in plano if r['fila']=='P0'}
    decisoes=dados('fase03-p0.csv')
    controles={r['caso'] for r in dados('controle52395.csv')}
    pontos=dados('p0.csv')
    exigir(len(ids)==len(plano)==82 and len(p0)==len(decisoes)==8,'Cobertura')
    feitos=set()
    for i,r in enumerate(decisoes,1):
        k=r['id']
        exigir(k in p0 and k not in feitos and r['etapa']==f'03.{i}','Ordem ou ID')
        exigir(r['gravidade']==p0[k]['gravidade'] and all(r.values()),'Registro incompleto')
        exigir(set(r['controles'].split())<=controles,'Controle inexistente')
        exigir(set(r['interacoes'].split())<=ids,'Interação desconhecida')
        deps=set(p0[k]['dependências'].split())
        exigir(deps<=set(r['interacoes'].split()),'Interação histórica omitida')
        anteriores=set(r['requer_ensaio'].split())-{'-'}
        exigir(anteriores<=feitos,'Antecedente P0 fora de ordem')
        refs=[p for p in pontos if p['id']==k]
        exigir(len(refs)==int(r['referencias']) and
               {p['rid'] for p in refs}<=set(r['rids'].split()),'Referência CIL ausente')
        feitos.add(k)


if __name__=='__main__':
    import sys
    validar()
    csv.writer(sys.stdout,lineterminator='\n').writerows([CAB]+rotas(Path(sys.argv[1]).read_bytes()))
