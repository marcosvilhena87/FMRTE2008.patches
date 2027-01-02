"""Comparação independente das duas imagens fixas. Sem importar geradores de patch."""
import csv
import hashlib
import struct
import sys
from pathlib import Path

ORIGINAL='e7ba25394eb1f69fc73814a4cbe198a45a5681670f7472a07d9ba9f2a0b3fb07'
V21='f100f6ea03498d85bf4a975fa4fe0716d1d541d89ba0f2bf603f50dfa3fbda2c'
CAB=['rid','nome','achados','rva_original','rva_v21','il_original','il_v21',
     'eh_original','eh_v21','sha_corpo_original','sha_corpo_v21']
GRUPOS={
    'M01':[1409,1410],
    'M02':[1411,*range(594,602),*range(1344,1349),*range(1372,1375)],
    'M03':[1412,1413,602,603,604,605,1394],
    'A05':[1085],'H01 H02':[747],'H01 H02 P02':[749],'M05':[423]}
ESPERADO={r:k for k,ids in GRUPOS.items() for r in ids}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def exigir(ok,msg):
    if not ok:
        raise ValueError(msg)


def metodos(data,spans=None):
    # Layout PE32 das imagens autenticadas. MethodDef com linhas de 14 bytes.
    def u(p):
        return struct.unpack_from('<I',data,p)[0]
    secoes=[struct.unpack_from('<4I',data,i) for i in (0x180,0x1a8,0x1d0)]
    ranges=[]
    for rid in range(1,1422):
        row=0x76162+14*(rid-1)
        rva=u(row)
        name=0x7f978+struct.unpack_from('<H',data,row+8)[0]
        nome=data[name:data.index(0,name)].decode()
        if not rva:
            yield rid,nome,0,0,0,'-'
            continue
        [(p,lim)]=[(start+rva-base,start+min(size,raw)) for size,base,raw,start in secoes
                   if base<=rva<base+min(size,raw)]
        eh=0
        if data[p]&3==2:
            n=data[p]>>2
            end=p+1+n
        else:
            exigir(data[p]&3==3 and data[p+1]>>4==3,'Cabeçalho')
            n=u(p+4)
            end=p+12+n
            more=data[p]&8
            while more:
                sec=(end+3)&~3
                more=data[sec]&128
                fat=data[sec]&64
                size=u(sec)>>8 if fat else data[sec+1]
                count,left=divmod(size-4,24 if fat else 12)
                exigir(data[sec]&63==1 and count>0 and not left,'EH')
                eh+=count
                end=sec+size
        exigir(p<end<=lim,'Limite PE')
        ranges.append((p,end,rid))
        yield rid,nome,rva,n,eh,sha(data[p:end])
    if spans is not None:
        spans.extend(sorted(ranges))


def conflitos(data):
    spans=[]
    list(metodos(data,spans))
    return [(r,t,hex(q),hex(min(y,z)-1),min(y,z)-q)
            for i,(p,y,r) in enumerate(spans)
            for q,z,t in spans[i+1:] if q<y]


def comparar(a,b):
    exigir((sha(a),sha(b))==(ORIGINAL,V21),'Imagens divergentes')
    exigir(a[0x99e00:0x9e800]==b[0x9a200:0x9ec00] and a[-512:]==b[-512:],'Recursos')
    rows=[]
    meta=bytearray(b[0x73050:0x99d14])
    for x,y in zip(list(metodos(a)),list(metodos(b))):
        r,n,addr,size,eh,digest=x
        exigir(x[:2]==y[:2],'Nome ou RID')
        if x==y:
            continue
        exigir(digest!=y[-1] and r in ESPERADO,'Mudança inesperada')
        pos=0x76162+14*(r-1)-0x73050
        struct.pack_into('<I',meta,pos,addr)
        rows.append([r,n,ESPERADO[r],hex(addr),hex(y[2]),size,y[3],eh,y[4],digest,y[5]])
    exigir(meta==a[0x73050:0x99d14],'Metadados além dos RVAs')
    exigir({x[0] for x in rows}==set(ESPERADO),'Cobertura')
    return rows


if __name__=='__main__':
    a,b=(Path(p).read_bytes() for p in sys.argv[1:])
    print('Sobreposições:',conflitos(b),file=sys.stderr)
    csv.writer(sys.stdout,lineterminator='\n').writerows([CAB]+comparar(a,b))
