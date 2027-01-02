"""Conferência de arquivos da Fase 02. Sem processo do FM ou escrita em partida."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from .patches import executar, backup_de
from .verificar import analisar, exigir
from .a0513 import FM, MAPA, sha
from .a0514 import referencia, BASE

ROOT=Path(__file__).resolve().parents[1]
CAB=['versao','receita','bytes_diferentes','rids_com_codigo_diferente','fora_dos_corpos','sha256_resultado','restaurado']


def receitas(exe):
    original=exe.read_bytes()
    c={}
    analisar(original,corpos=c)
    resultados=[]
    for path in sorted((ROOT/'patches').glob('PT-A*-lab.json')):
        m=json.loads(path.read_bytes())
        with TemporaryDirectory() as d:
            lab,rest=Path(d)/'lab',Path(d)/'rest'
            executar('aplicar',exe,path,lab)
            b=lab.read_bytes()
            exigir(len(b)==len(original) and sha(b)==m['resultado'],'Imagem divergente')
            exigir(backup_de(lab).read_bytes()==original,'Backup divergente')
            dif={i for i,(a,v) in enumerate(zip(original,b)) if a!=v}
            rids=[]
            fora=dif.copy()
            for rid,(p,body,_) in c.items():
                if original[p:p+len(body)]!=b[p:p+len(body)]:
                    rids.append(rid)
                    fora.difference_update(range(p,p+len(body)))
            exigir(fora.issubset(range(c[1085][0]-12,c[1085][0]+1016)),'Fora da janela 1085')
            executar('reverter',lab,path,rest)
            exigir(rest.read_bytes()==original==exe.read_bytes(),'Falha de reversão')
            resultados.append([m['versao'],m['id'],len(dif),' '.join(map(str,sorted(rids))),
                               len(fora),sha(b),'sim'])
    exigir(sorted(x[0] for x in resultados)==list(range(5,14)),'Receitas incompletas')
    return sorted(resultados)


def ler(path):
    def unico(pares):
        exigir(len(pares)==len(dict(pares)),'Chave duplicada')
        return dict(pares)
    return json.loads(path.read_bytes(),object_pairs_hook=unico)


def evidencias(ciclo,persistencia):
    a,b=ler(ciclo),ler(persistencia)
    for r,fase in [(a,'02.13.6'),(b,'02.14')]:
        exigir((r['fase'],r['build'],r['sha_fm'],r['matriz'],r['mascara'])==
               (fase,52395,FM,MAPA,16383) and r['aprovado'] is True,'Contexto inválido')
    exigir(all(a[k] is True for k in ('reversao_confirmada','dupla_leitura_final','arquivos_iguais'))
           and b['arquivos_preservados'] is True,'Preservação não confirmada')
    exigir(a['envios']==[dict(peso=p,confirmado=True,sucesso_nativo=True,bytes=2)
                         for p in (85,72)],'Ciclo divergente')
    v=a['verificacoes']
    exigir([(e['etapa'],e['peso']) for e in v]==list(zip(
        ['antes','apos_envio','antes_reversao','final'],[72,85,85,72])),'Sequência')
    x,y,z,w=[bytes.fromhex(e['imagem']) for e in v]
    exigir(len(x)==len(y)==32 and x==w and y==z and x!=y,'Resumos divergentes')
    sessoes=b['sessoes']
    exigir(len(sessoes)==3 and a['bytes_monitorados']==27637,'Amostra inesperada')
    for i,s in enumerate(sessoes):
        peso=(72,85,72)[i]
        exigir(s['conforme'] is True and s['peso']==peso and
               s['bytes_monitorados']==a['bytes_monitorados'],'Sessão divergente')
        if i<2:
            alvo=(85,72)[i]
            exigir(s['novo_save_verificado'] is True and s['peso_relido']==alvo and
                   s['envios']==[dict(peso=alvo,sucesso_nativo=True,bytes=2)],'Salvamento')
        else:
            exigir(s['envios']==[],'Envio na última sessão')
        exigir(referencia(s['fichas'])==BASE and len(s['clinica'])==2 and
               s['clinica']==sessoes[0]['clinica'],'Referência ou clínica divergente')
        for j,f in enumerate(s['fichas']):
            esperado=dict(a['fichas'][j]['campos'])
            exigir(len(esperado)==100 and esperado['764']==(85,72)[j],'Peso inicial')
            if j:
                esperado['764']=peso
            exigir(f['campos']==esperado,'Campo protegido alterado')
            exigir({k:len(v) for k,v in s['clinica'][j].items()}==f['clinica'] and
                   all(len(bytes.fromhex(h))==32 for l in s['clinica'][j].values() for h in l),
                   'Projeções incompletas')
    exigir(referencia(a['fichas'])==BASE,'Ficha inicial divergente')


if __name__=='__main__':
    import argparse
    import sys
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('editor',type=Path)
    ap.add_argument('--relatorios',nargs=2,type=Path)
    args=ap.parse_args()
    if args.relatorios:
        evidencias(*args.relatorios)
    csv.writer(sys.stdout,lineterminator='\n').writerows([CAB]+receitas(args.editor))
