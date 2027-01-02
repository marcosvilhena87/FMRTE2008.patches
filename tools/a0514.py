"""Persistência na 52395. Dois Salvar como manuais, três sessões distintas."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess
from .a0513 import COLECOES, FM, LISTA, MAPA, exigir, processo, sha, u
from .a05134 import capturas
from .a05135 import BASE, duplicar, escopo, resumo
from .a05136 import executar


def referencia(fichas):
    dados=json.loads(json.dumps(fichas))
    for f in dados:
        del f['indice'],f['resumo_colecoes']
    dados[1]['campos']['764']=72
    return sha(json.dumps(dados,sort_keys=True,separators=(',',':')).encode())


def clinica(b,raiz):
    # Faixas observáveis da 52395 conforme campos_clinicos da investigação anterior.
    cab=b[u(b[raiz],48)]
    dados={}
    for nome,off,*_ in COLECOES:
        itens=[]
        for i in range(cab[off+8]):
            v=b[u(b[u(cab,off+4)],4*i)]
            if nome=='lesao':
                item=v[16:20]+v[21:25]
            elif nome=='suspensao':
                item=(v[8:11]+v[12:15]+v[16:18]+v[24:28]+v[32:33]
                      +bytes([bool(u(v,36))])+v[40:41])
            else:
                item=v
            itens.append(sha(item))
        dados[nome]=sorted(itens)
    return dados


def etapa(ler,enviar,rel,indice):
    exigir(indice in (0,1,2) and len(rel['sessoes'])==indice,'Ordem inválida')
    peso=(72,85,72)[indice]
    alvo=(85,72,None)[indice]
    escopo(16383)
    f,b,_=capturas(ler)
    vetor=u(b[LISTA-4],4)
    raizes=[u(b[vetor],4*x['indice']) for x in f]
    o=raizes[1]
    registro=dict(fichas=f,clinica=[clinica(b,p) for p in raizes],peso=f[1]['campos'][764],
                  bytes_monitorados=sum(map(len,b.values())),envios=[])
    rel['sessoes'].append(registro)
    exigir(f[0]['id']==2111614 and f[1]['id']==2882 and u(b[o])==0x15ea0d4
           and u(b[o],312)==2882 and registro['peso']==peso,'Identidade ou peso inesperado')
    exigir(referencia(f)==BASE,'Divergência dos campos, contrato ou vínculos')
    exigir(registro['clinica']==rel['sessoes'][0]['clinica'],'Divergência das coleções')
    if alvo is None:
        exigir(enviar is None,'Última sessão somente em leitura')
        registro['conforme']=True
        return
    esperado=dict(b)
    esperado[o]=b[o][:28]+alvo.to_bytes(2,'little')+b[o][30:]
    fichas_esperadas=deepcopy(f)
    fichas_esperadas[1]['campos'][764]=alvo

    def conferir(blocos):
        for p,v in blocos.items():
            exigir(ler(p,len(v))==v,'Mudança em bloco monitorado')
        for p in (LISTA-4,vetor,raizes[0],o):
            exigir(ler(p,len(blocos[p]))==blocos[p],'Raiz instável')

    def escrever(valor):
        evento=dict(peso=valor)
        registro['envios'].append(evento)
        ok,n=enviar(o+28,valor)
        evento.update(sucesso_nativo=ok,bytes=n)
        exigir(ok and n==2,'Transferência não confirmada')

    conferir(b)
    try:
        escrever(alvo)
        conferir(esperado)
        depois,atual,_=capturas(ler)
        exigir(depois==fichas_esperadas and atual==esperado,'Divergência depois do envio')
    except Exception:
        registro['compensado']=False
        # Nunca compensar se outra célula mudou ou o estado estiver incerto.
        conferir(esperado)
        escrever(peso)
        conferir(b)
        registro['compensado']=True
        raise
    registro.update(conforme=True,peso_relido=alvo)


def instancia():
    s=subprocess.check_output(['powershell.exe','-NoProfile','-Command',
        '$ErrorActionPreference="Stop"; @(Get-Process | Where-Object ProcessName -eq fm) | ForEach-Object { $_.Id }'],
        text=True)
    return [int(v) for v in s.split()]


def campanha(origem,pasta):
    exigir(not instancia(),'Feche o FM antes de iniciar')
    copia,digest=duplicar(origem,fase='0214')
    caminhos=[copia]+[copia.with_name(copia.stem+'-'+p+'.fm') for p in ('85','72')]
    exigir(not any(p.exists() for p in caminhos[1:]),'Nome já utilizado')
    protegidos={origem:digest,copia:digest}
    r=dict(fase='02.14',build=52395,sha_fm=FM,matriz=MAPA,mascara=16383,sessoes=[],
           partida='declarada_pelo_operador',aprovado=False)
    pasta.mkdir(exist_ok=True)
    saida=pasta/(copia.stem+'.json')

    def conferir_arquivos():
        exigir(all(resumo(p)==h for p,h in protegidos.items()),'Arquivo protegido alterado')

    def registrar():
        temp=saida.with_suffix('.json.tmp')
        with temp.open('x',encoding='utf8') as f:
            json.dump(r,f,ensure_ascii=False,indent=2)
        temp.replace(saida)

    saida.touch(exist_ok=False)
    print('Relatório:',saida)
    try:
        for i,atual in enumerate(caminhos):
            print('Abra somente',atual)
            print('Pause, desative o salvamento automático e não avance a data.')
            frase=atual.stem+(' 72-85',' 85-72','')[i]
            exigir(input('Digite exatamente '+frase+' : ').strip()==frase,'Confirmação divergente')
            ids=instancia()
            exigir(len(ids)==1 and 0<ids[0]<2**32,'Abra uma única instância')
            conferir_arquivos()
            if i==2:
                with processo(ids[0]) as ler:
                    etapa(ler,None,r,i)
                conferir_arquivos()
                break
            seguinte=caminhos[i+1]
            exigir(not seguinte.exists(),'O destino já existe')
            executar(ids[0],r,operacao=lambda ler,envio,rel:etapa(ler,envio,rel,i))
            registrar()
            print('Peso confirmado. Use SALVAR COMO na mesma pasta. Não sobrescreva arquivos.')
            print('Nome sem extensão:',seguinte.stem)
            input('Aguarde o salvamento terminar, feche o FM completamente e pressione Enter. ')
            exigir(not instancia(),'O FM ainda está aberto')
            conferir_arquivos()
            exigir(seguinte.is_file() and seguinte.stat().st_size>0 and not seguinte.is_symlink(),
                   'Novo arquivo ausente ou inválido')
            exigir(not any(seguinte.samefile(p) for p in protegidos),'Arquivo compartilhado')
            h=resumo(seguinte)
            exigir(h!=protegidos[atual],'O save não mudou')
            protegidos[seguinte]=h
            r['sessoes'][i]['novo_save_verificado']=True
            registrar()
        r.update(aprovado=True,arquivos_preservados=True)
        print('Ciclo confirmado. Feche o FM sem salvar novamente.')
    except Exception as e:
        r['erro']=str(e)
        raise
    finally:
        registrar()
        print('Relatório:',saida)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('origem',type=Path)
    args=ap.parse_args()
    campanha(args.origem,Path(__file__).resolve().parents[1]/'json')
