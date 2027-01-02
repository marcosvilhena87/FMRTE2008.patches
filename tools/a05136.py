"""Ciclo único do peso de Dorinel em cópia descartável da 52395."""
import argparse
import ctypes as C
import json
from pathlib import Path
import signal
import subprocess
from .a0513 import FM, LISTA, MAPA, exigir, processo, sha, u
from .a05134 import capturas, preparar
from .a05135 import comparar, duplicar, resumo


def plano(ler):
    fichas,antes,leituras=capturas(ler)
    r=comparar(preparar(lambda p,n:leituras[p,n]))
    exigir(r['pre_ensaio_conforme'] and r['fichas']==fichas,'Par divergente da referência 02.13.4')
    a,b=fichas
    exigir((a['id'],b['id'])==(2111614,2882) and b['vinculos']==['FULL']
           and not a['vinculos'] and b['emprestimo']=='ausente','Vínculos divergentes')
    vetor=u(antes[LISTA-4],4)
    origem,destino=[u(antes[vetor],4*f['indice']) for f in fichas]
    obj=antes[destino]
    exigir(u(obj)==0x15ea0d4 and u(obj,312)==2882 and obj[28:30]==b'H\0'
           and antes[origem][28:30]==b'U\0','Peso ou identidade inválidos')
    meio=dict(antes)
    meio[destino]=obj[:28]+b'U\0'+obj[30:]
    return fichas,antes,meio,destino


def ciclo(ler,envio,rel):
    fichas,antes,meio,destino=plano(ler)
    rel.update(fichas=fichas,bytes_monitorados=sum(map(len,antes.values())),
               envios=[],verificacoes=[],reversao_confirmada=False,aprovado=False)
    def conferir(etapa):
        # Raízes e slot do destino novamente ao final da comparação.
        atual={p:ler(p,len(v)) for p,v in antes.items()}
        vetor=u(antes[LISTA-4],4)
        for p in (LISTA-4,vetor,destino):
            exigir(ler(p,len(atual[p]))==atual[p],'Mudança durante a conferência')
        estado=72 if atual==antes else 85 if atual==meio else None
        rel['verificacoes'].append(dict(etapa=etapa,peso=estado,
            imagem=sha(b''.join(atual[p] for p in sorted(atual)))))
        return estado
    def gravar(peso):
        item=dict(peso=peso,confirmado=False)
        rel['envios'].append(item)
        ok,n=envio(destino+28,peso)
        item.update(sucesso_nativo=ok,bytes=n,confirmado=ok and n==2)
        return item['confirmado']
    exigir(conferir('antes')==72,'Pré-condição alterada')
    ida=False
    try:
        envio_ok=gravar(85)
        ida=conferir('apos_envio')==85 and envio_ok
    finally:
        estado=conferir('antes_reversao')
        if estado==85:
            volta=gravar(72)
            final=conferir('final')==72
            rel['reversao_confirmada']=volta and final
        elif estado==72:
            rel['sem_efeito_observado']=True
        else:
            raise ValueError('Conflito nos blocos protegidos. Não repetir nem salvar.')
    exigir(ida and rel['reversao_confirmada'],'Ciclo não confirmado. Feche sem salvar.')
    posteriores,blocos,_=capturas(ler)
    exigir(posteriores==fichas and blocos==antes,'Divergência na dupla leitura final')
    rel['dupla_leitura_final']=True


def executar(pid,rel,*,operacao=None):
    from ctypes import wintypes as W
    k=C.WinDLL('kernel32',use_last_error=True)
    abrir=k.OpenProcess
    abrir.argtypes=[W.DWORD,W.BOOL,W.DWORD]
    abrir.restype=W.HANDLE
    fechar=k.CloseHandle
    fechar.argtypes=[W.HANDLE]
    escrever=k.WriteProcessMemory
    escrever.argtypes=[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t)]
    escrever.restype=W.BOOL
    # Manter o objeto do processo aberto durante toda a validação e o ciclo.
    h=abrir(0x28,False,pid)
    if not h:
        raise C.WinError(C.get_last_error())
    try:
        with processo(pid) as ler:
            def enviar(p,peso):
                exigir(peso in (72,85),'Peso inválido')
                v=C.c_int16(peso)
                n=C.c_size_t()
                ok=escrever(h,p,C.byref(v),2,C.byref(n))
                return bool(ok),n.value
            anterior=signal.signal(signal.SIGINT,signal.SIG_IGN)
            try:
                (operacao or ciclo)(ler,enviar,rel)
            finally:
                signal.signal(signal.SIGINT,anterior)
    finally:
        fechar(h)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('origem',type=Path)
    args=ap.parse_args()
    pasta=Path(__file__).resolve().parents[1]/'json'
    pasta.mkdir(exist_ok=True)
    copia,digest=duplicar(args.origem,fase='02136')
    saida=pasta/(copia.stem+'.json')
    print('Cópia verificada:',copia)
    print('Abra somente a cópia, pause e desative o salvamento automático. Não salve.')
    confirmar=copia.stem+' 72-85-72'
    exigir(input('Para executar o ciclo em memória digite '+confirmar+' : ').strip()==confirmar,
           'Nome ou sequência incorreta')
    rel=dict(fase='02.13.6',build=52395,sha_fm=FM,matriz=MAPA,mascara=16383,
             partida='declarada_pelo_operador',aprovado=False,envios=[])
    with saida.open('x',encoding='utf8') as f:
        try:
            exigir(resumo(copia)==digest==resumo(args.origem),'Arquivos alterados')
            pid=int(subprocess.check_output(['powershell.exe','-NoProfile','-Command',
                '$p=@(Get-Process -Name fm -ErrorAction Stop); if ($p.Count -ne 1) {exit 1}; $p[0].Id'],
                text=True).strip())
            exigir(0<pid<2**32,'PID inválido')
            executar(pid,rel)
            rel['arquivos_iguais']=resumo(copia)==digest==resumo(args.origem)
            exigir(rel['arquivos_iguais'],'Arquivos divergentes após ciclo')
            rel['aprovado']=True
        except Exception as e:
            rel['erro']=str(e)
            raise
        finally:
            json.dump(rel,f,ensure_ascii=False,indent=2)
            print('Feche a cópia SEM salvar. Relatório:',saida)


if __name__=='__main__':
    main()
