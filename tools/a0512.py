"""Mapa de endereçamento da 52395 extraído da imagem original, sem processo."""
import csv
from pathlib import Path
from .verificar import analisar, exigir

GRUPOS=((748,749),(750,),(753,),(769,770),range(803,811),
        tuple(i for i in range(811,865) if i!=859),range(778,803),
        (766,),(767,),(771,),(772,),(773,),(774,),(765,),(764,))
HIBRIDO={748:1274,749:1275,750:1276,753:1273,769:1304,770:1305,
         766:1307,767:1306,771:1309,772:1310,773:1311,774:1312,765:1292,764:1293}
CAB=('grupo','campo','nome','bytes','base','comum','hibrido','rid_hibrido','leitura','envio','ressalva')


def constantes(c,n):
    _,a,lim=c[n]
    prev=None
    out={}
    for i in sorted(lim):
        if a[i]==0x80:
            rid=int.from_bytes(a[i+1:i+4],'little')
            exigir(prev is not None and 0x15<=a[prev]<=0x20,'Constante CIL')
            out[rid]=(a[prev]-22 if a[prev]<31 else int.from_bytes(a[prev+1:i],'little',signed=True))
        prev=i
    return out


def mapa(original):
    c={};campos={}
    analisar(original,corpos=c,nomes=campos)
    off={**constantes(c,754),**constantes(c,1171)}
    exigir([off[k] for k in (777,776,752,1291)]==[204,-88,440,204],'Raízes')
    linhas=[]
    for g,ids in enumerate(GRUPOS):
        for f in ids:
            h=HIBRIDO.get(f,f)
            largura=4 if g in (0,1,2,7,8) else 2 if g in (3,13,14) else 1
            base,ler,salvar={
                4:('PERS',672,673),5:('HAB',958,959),6:('HAB',844,845)
            }.get(g,('O',747,749) if g<3 else ('O',715,716))
            obs='P02' if g<3 else 'P07' if f in (798,799) else ''
            linhas.append((g,f,campos[f],largura,base,off[f],off[h]+(292 if h!=f else 0),h,ler,salvar,obs))
    return linhas


if __name__=='__main__':
    import os,sys
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(CAB)
    w.writerows(mapa(Path(os.environ['FMRTE_EXE']).read_bytes()))
