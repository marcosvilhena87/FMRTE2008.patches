"""Preparação de cópia descartável e auditoria exclusivamente em leitura."""
import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path
import uuid

from .a0513 import exigir, mapa, processo, sha
from .a05134 import preparar

BASE='dc518fd0a9c4abbabe781559c9a3b8d66efb66ffb34e5829647f1a2d5abfc3d7'


def resumo(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def duplicar(origem, *, fase="02135"):
    exigir(fase in ("02135","02136","0214"),"Fase inválida")
    exigir(origem.is_file() and origem.suffix.lower()=='.fm' and origem.stat().st_size>0,
           'Selecione um arquivo .fm não vazio')
    destino=origem.with_name('A06-'+fase+'-'+uuid.uuid4().hex[:12]+'.fm')
    parcial=destino.with_suffix('.parcial')
    h=hashlib.sha256()
    with origem.open('rb') as src, parcial.open('xb') as out:
        while bloco:=src.read(1024*1024):
            exigir(out.write(bloco)==len(bloco),'Cópia incompleta')
            h.update(bloco)
        out.flush()
        os.fsync(out.fileno())
    digest=h.hexdigest()
    exigir(resumo(origem)==digest==resumo(parcial),'Cópia divergente. Não carregar.')
    if os.name=='nt':
        parcial.rename(destino)  # Windows recusa colisões.
    else:
        os.link(parcial,destino)
        parcial.unlink()
    return destino,digest


def escopo(mascara):
    rows=mapa()
    permitidos=[r for r in rows if not mascara & (1<<int(r['grupo']))]
    exigir(mascara==16383 and len(permitidos)==1,'Seleção fora do peso')
    r=permitidos[0]
    exigir([r[k] for k in ('campo','rid_hibrido','base','comum','hibrido','bytes')]==
           ['764','1293','O','28','28','2'],'Endereço de peso divergente')
    exigir({int(r['campo']) for r in rows if r['ressalva'] in ('P02','P07')}==
           {748,749,750,753,798,799} and not r['ressalva'],'Perímetro divergente')


def comparar(r):
    escopo(r['previa']['mascara'])
    exigir(r['gravacao_autorizada'] is False and r['previa']['envios']==0,'Estado inesperado')
    # Normalizar chaves inteiras de campos para comparar com o JSON exportado.
    fichas=json.loads(json.dumps(r['fichas']))
    dados=[{k:v for k,v in f.items() if k not in ('resumo_colecoes','indice')} for f in fichas]
    igual=sha(json.dumps(dados,sort_keys=True,separators=(',',':')).encode())==BASE
    r['fase']='02.13.5'
    r['referencia_02134']=igual
    r['pre_ensaio_conforme']=igual and r['simulacao']=='uma_alteracao_e_duas_restauracoes_em_copias'
    r['vinculo_partida']='declarado_pelo_operador'
    return r


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('origem',type=Path)
    args=ap.parse_args()
    try:
        pasta=Path(__file__).resolve().parents[1]/'json'
        pasta.mkdir(exist_ok=True)
        copia,digest=duplicar(args.origem)
        print('Cópia verificada:',copia)
        print('Abra somente essa cópia no FM, pause e desative o salvamento automático.')
        exigir(input('Digite o nome da cópia sem .fm para confirmar: ').strip()==copia.stem,
               'Confirmação divergente')
        pid=int(subprocess.check_output(['powershell.exe','-NoProfile','-Command',
            '$p=@(Get-Process -Name fm -ErrorAction Stop); if ($p.Count -ne 1) {exit 1}; $p[0].Id'],
            text=True).strip())
        exigir(0<pid<2**32,'PID inválido')
        with processo(pid) as ler:
            r=comparar(preparar(ler))
        exigir(resumo(copia)==digest==resumo(args.origem),'Arquivo alterado durante o ensaio')
        r['arquivos_iguais']=True
        saida=pasta/(copia.stem+'.json')
        with saida.open('x',encoding='utf8') as f:
            json.dump(r,f,ensure_ascii=False,indent=2)
        print('Conforme:',r['pre_ensaio_conforme'],'Zero envios ao FM.',saida)
    except (ValueError,OSError,EOFError,subprocess.CalledProcessError) as e:
        ap.error(str(e))


if __name__=='__main__':
    main()
