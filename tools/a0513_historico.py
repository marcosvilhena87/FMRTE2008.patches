"""Conferência local de capturas anteriores. Não extrai saves nem publica ponteiros."""
import json
import zipfile
from pathlib import Path
from .a0513 import FM,exigir,mapa,sha

ZIP='2d439188f5fc5e13160f7e90e5c4bf753d4967c609f22c49ebbd7bbaf74a015f'
ARQUIVOS={
    'A06-447-9e6f8c4aee53.json':'2bd76dc9950fd2a9b5268e1ca042f5e877e380f7019f9bc8bc4f96534ecb796b',
    'A06-447-4961b41151e7.json':'7b0381918430fa2304ee7870f5921b81068979f50c36352e2fbb47325a8d08fb',
    'A06-447-23663e013246-indices.json':'0072521ea9c72452304feb866c423ccb0805a72d1275a65db8f48774be4fe78e'}


def cobertura(ficha,pers,comum):
    hab=bytes(ficha['posicoes']+ficha['vizinhos'])
    exigir(len(hab)==80 and len(pers)==8 and max(hab[:25])<=20,'Blocos')
    partes={'HAB':[(28,hab)],'PERS':[(28,pers)],
            'O':[(28,ficha['peso'].to_bytes(2,'little')),
                 (310 if comum else 366,ficha['ano'].to_bytes(2,'little'))]}
    if comum:
        partes['O']+=list(zip((280,316,30,36,308,327),
                             map(bytes.fromhex,ficha['identidade']+ficha['demais']),strict=True))
    dados={}
    for r in mapa():
        off=int(r['comum' if comum else 'hibrido'])
        n=int(r['bytes'])
        for pos,raw in partes[r['base']]:
            if pos<=off and off+n<=pos+len(raw):
                dados[int(r['campo'])]=int.from_bytes(raw[off-pos:off-pos+n],'little')
    return dados


def auditar(arquivo,pasta):
    exigir(sha(arquivo.read_bytes())==ZIP,'ZIP diferente')
    casos={}
    with zipfile.ZipFile(arquivo) as z:
        for nome in z.namelist():
            if not nome.endswith('/antes.json'):
                continue
            a=json.loads(z.read(nome))
            exigir(a['build']==52395 and a['fm'][2]==FM and not a['alertas'],'Sessão')
            fichas={}
            for f in a['dados'].values():
                v=cobertura(f,bytes.fromhex(f['personalidade'][0]),True)
                exigir(len(v)==100 and f['perfil']=='jogador' and v[753]==f['pais'],'Comum')
                exigir(f['sonda_368']==[0,None] and not f['emprestimo'],'Sonda comum')
                fichas[f['id']]={k:v[k] for k in v if k not in (748,749,750,753)}
            casos[a['numero']]=fichas
    exigir(set(casos)=={10,11,12} and casos[10]==casos[11]==casos[12],'Diferença comum')
    h=[]
    for nome,digest in ARQUIVOS.items():
        raw=(pasta/nome).read_bytes()
        exigir(sha(raw)==digest,'Registro divergente')
        d=json.loads(raw)
        exigir(d['build']==52395 and d['sessao'][2]==FM,'Sessão híbrida')
        f=d['ficha']['perfil']
        exigir(str(f['jogador'])=='2882' and d['controles']['contrato']=='FULL_CONTRACT','Híbrido')
        h.append(cobertura(f,bytes(d['controles']['bytes_28_35']),False))
    exigir(h[0]==h[1]==h[2] and len(h[0])==88,'Diferença híbrida')
    exigir(d['triagem']['origem']['id']=='2111614' and d['indices']==[2682,42],'Par histórico')
    return dict(comuns=sorted(casos[10]),campos_comuns=100,escalares_comparados=96,
                hibrido=2882,campos_hibrido=len(h[0]),
                ausentes=sorted({int(r['campo']) for r in mapa()}-h[0].keys()),
                colecoes={k:v['quantidade'] for k,v in d['ficha']['dorinel']['colecoes'].items()},
                pesos=[d['triagem']['origem']['peso'],h[0][764]],gravacao_autorizada=False)


if __name__=='__main__':
    import sys
    print(json.dumps(auditar(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
