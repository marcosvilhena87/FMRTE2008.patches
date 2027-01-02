"""Fase 02.13. Leitura da build 52395. Não abre editor ou save."""
import argparse
import csv
import ctypes as C
import hashlib
import json
import struct
from contextlib import contextmanager
from pathlib import Path

FM='157f484be2ead4ab27006d1002c2c666a7228197b88b14c8d026e76f31b1d62d'
MAPA='87172e607c9f34d8ab38d5c577c100927759d0bc0e0ce81ece6d3da197e39569'
LISTA=0x1B1ED4C
TIPOS={0x015ab414:(236,0x015ab12c),0x015ea0d4:(292,0x015e9cdc)}
PERSON=(0x1547B7C,0x1547B68,0x1547B40,0x1547B34,0x1547B0C)
COLECOES=(('lesao',12,0x15e9848,25,(0x129acc4,0x129acb8)),
          ('suspensao',24,0x15e9884,41,(0x15caf08,0x15caefc)),
          ('dias',36,0x15e98fc,6,None))


def exigir(ok,msg):
    if not ok:
        raise ValueError(msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def mapa():
    b=(Path(__file__).resolve().parents[1]/'matriz/clone-100.csv').read_bytes().replace(b'\r\n',b'\n')
    exigir(sha(b)==MAPA,'Matriz divergente')
    return list(csv.DictReader(b.decode().splitlines()))


def u(b,i=0):
    return struct.unpack_from('<I',b,i)[0]


def amostra(ler,ids,rows,*,auditar=None):
    blocos={}
    def exato(p,n):
        exigir(65536<=p<=2**32-n and 0<n<=8000000,'Intervalo inválido')
        b=ler(p,n)
        exigir(len(b)==n,'Leitura parcial')
        return b
    def bloco(p,n):
        exigir(p%4==0 and all(p+n<=q or q+len(v)<=p for q,v in blocos.items()),
               'Raiz desalinhada ou sobreposta')
        blocos[p]=exato(p,n)
        return blocos[p]
    exigir(u(bloco(LISTA-124,4))==0x15982ec,'DATABASE incompatível')
    cab=bloco(LISTA-4,16)
    tag,vetor,total,cap=struct.unpack('<4I',cab)
    exigir(tag==0x154e4f8 and 0<total<=cap<=2000000 and vetor+4*cap<=2**32,'Vetor inválido')
    slots=bloco(vetor,total*4)
    encontrados={}
    for slot,(o,) in enumerate(struct.iter_unpack('<I',slots)):
        if not o:
            continue
        marcador=u(exato(o,4))
        if marcador not in TIPOS:
            continue
        p,_=TIPOS[marcador]
        ident=u(exato(o+p+20,4))
        if ident in ids:
            exigir(ident not in encontrados,'ID duplicado')
            encontrados[ident]=(slot,o,marcador)
    exigir(len(encontrados)==2,'IDs ausentes ou de tipo desconhecido')
    fichas=[]
    for tipo,ident in enumerate(ids):
        slot,o,tag=encontrados[ident]
        p,person=TIPOS[tag]
        exigir(p==(236,292)[tipo],'Perfil incompatível com o par')
        obj=bloco(o,p+208)
        exigir(u(obj)==tag and u(obj,p)==person and u(obj,p+20)==ident,'Identidade instável')
        if tipo:
            exigir(all(u(obj,i)==v for i,v in ((4,0x15ea338),(232,0x15e9fc4),
                   (236,0x15ea32c),(328,0x15e9c64),(332,0x15ea324))),'Subobjetos do híbrido')
        hab=bloco(u(obj,204),108)
        pers=bloco(u(obj,p+204),36)
        exigir(struct.unpack_from('<5I',pers)==PERSON,'PERSON_DATA incompatível')
        exigir(max(hab[28:53])<=20,'Posição fora da escala')
        bases={'O':obj,'HAB':hab,'PERS':pers}
        valores={}
        for r in rows:
            off=int(r[('comum','hibrido')[tipo]])
            n=int(r['bytes'])
            v=bases[r['base']][off:off+n]
            exigir(len(v)==n,'Campo incompleto')
            valores[int(r['campo'])]=int.from_bytes(v,'little')
        exigir(len(valores)==100 and 30<=valores[764]<=180,'Peso ou matriz inválidos')
        # Validar tipo das referências sem divulgar endereços no relatório.
        for f in (748,749,750,753):
            ref=valores[f]
            if ref:
                exigir(ref%4==0 and u(exato(ref,4))==(0x15aa73c if f==753 else 0x150ff24),
                       'Referência de identidade incompatível')
                valores[f]='tipo_compativel'
            else:
                valores[f]='nulo'
        link=u(obj,p+160)
        contrato='ausente'
        emprestimo='nao_determinado_no_hibrido' if tipo else 'ausente'
        detalhes={}
        if auditar:
            contrato,emprestimo,detalhes=auditar(obj,p,bloco)
        elif link:
            refs=bloco(link,4 if tipo else 8)
            if u(refs):
                full=bloco(u(refs),84)
                exigir(u(full)==0x12a7f74,'Contrato desconhecido')
                contrato=sha(b''.join(full[i:i+n] for i,n in
                    ((16,4),(24,4),(32,4),(37,1),(39,11),(72,12))))
            if not tipo and u(refs,4):
                exigir(u(exato(u(refs,4),4))==0x154cf9c,'Empréstimo não confirmado')
                loan=bloco(u(refs,4),60)
                exigir(u(loan)==0x154cf9c,'Segundo vínculo não confirmado como empréstimo')
                emprestimo=sha(loan)
        clin=u(obj,48)
        estado={}
        if auditar:
            exigir(clin,'Raiz clínica ausente')
            protegidos=set(blocos)
        if clin:
            exigir(clin!=u(obj,p+48),'Alias clínico com sobrenome')
            dados=bloco(clin,48)
            for nome,off,marca,tam,tags in COLECOES:
                exigir(u(dados,off)==marca,'Coleção clínica desconhecida')
                v,n=u(dados,off+4),dados[off+8]
                exigir(n<=127,'Quantidade clínica inválida')
                estado[nome]=n
                if n:
                    refs=bloco(v,4*n)
                    for j in range(n):
                        elem=bloco(u(refs,j*4),tam)
                        exigir(not tags or struct.unpack_from('<II',elem)==tags,'Elemento clínico inválido')
        if auditar:
            detalhes['resumo_colecoes']=sha(b''.join(v for k,v in blocos.items() if k not in protegidos))
        fichas.append(dict(id=ident,indice=slot,perfil=('jogador','jogador-tecnico')[tipo],
                           campos=valores,contrato=contrato,emprestimo=emprestimo,
                           clinica=estado or 'raiz_ausente',personalidade='PERSON_DATA',**detalhes))
    exigir(exato(LISTA-4,16)==cab and exato(vetor,total*4)==slots,'Vetor mudou')
    return fichas,blocos


def conferir(ler,ids=(2111614,2882),*,auditar=None):
    exigir(len(set(ids))==len(ids)==2 and all(0<x<2**31 for x in ids),'Par inválido')
    rows=mapa()
    a=amostra(ler,ids,rows,auditar=auditar)
    b=amostra(ler,ids,rows,auditar=auditar)
    exigir(a==b,'As duas capturas divergem. Não prosseguir.')
    origem,destino=a[0]
    peso=origem['campos'][764]
    atual=destino['campos'][764]
    return dict(fase='02.13',build=52395,sha_fm=FM,matriz=MAPA,leituras=2,
                fichas=a[0],gravacao_autorizada=False,
                previa=dict(campo=764,mascara=16383,bytes=2,antes=atual,proposto=peso,
                            mudaria=peso!=atual,envios=0))


@contextmanager
def processo(pid, *, autoteste=False):
    from ctypes import wintypes as W
    k=C.WinDLL('kernel32',use_last_error=True)
    def api(nome,args,result=W.BOOL):
        f=getattr(k,nome)
        f.argtypes=args
        f.restype=result
        return f
    abrir=api('OpenProcess',[W.DWORD,W.BOOL,W.DWORD],W.HANDLE)
    fechar=api('CloseHandle',[W.HANDLE])
    nome=api('QueryFullProcessImageNameW',[W.HANDLE,W.DWORD,W.LPWSTR,C.POINTER(W.DWORD)])
    leitura=api('ReadProcessMemory',[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t)])
    h=abrir(0x1010,False,pid)  # QUERY_LIMITED_INFORMATION | VM_READ
    if not h:
        raise C.WinError(C.get_last_error())
    try:
        buf=C.create_unicode_buffer(32768)
        size=W.DWORD(len(buf))
        if not nome(h,0,buf,C.byref(size)):
            raise C.WinError(C.get_last_error())
        arquivo=Path(buf.value)
        if autoteste:
            import os
            exigir(pid==os.getpid(),'Autoteste somente no próprio processo')
        else:
            exigir(arquivo.name.lower()=='fm.exe' and sha(arquivo.read_bytes())==FM,'FM diferente da build 52395')
        def ler(p,n):
            saida=C.create_string_buffer(n)
            lidos=C.c_size_t()
            if not leitura(h,p,saida,n,C.byref(lidos)):
                raise C.WinError(C.get_last_error())
            exigir(lidos.value==n,'Transferência parcial')
            return saida.raw
        yield ler
    finally:
        fechar(h)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pid',type=int)
    ap.add_argument('saida',type=Path)
    args=ap.parse_args()
    try:
        exigir(0<args.pid<2**32,'PID inválido')
        with processo(args.pid) as ler:
            resultado=conferir(ler)
        with args.saida.open('x',encoding='utf8') as f:
            json.dump(resultado,f,ensure_ascii=False,indent=2)
        print('Duas leituras conferidas. Sem gravação no jogo.',args.saida)
    except (ValueError,OSError) as e:
        ap.error(str(e))
