"""Transação exclusiva de bancada. Opera apenas sobre cópias de blocos em bytes."""
from .a0513 import amostra, exigir, mapa, u, LISTA
from .a05131 import vinculos


class Replica:
    def __init__(self, blocos, *, sondas=None):
        self.sondas=dict(sondas or {})
        self.dados={p:bytearray(v) for p,v in blocos.items()}
        self.envios=self.reparos=0
        self.estado='pronta'
        self.antes=self.foto()
        fichas,blocos=self.ler_par()
        exigir((fichas,blocos)==self.ler_par(),'Par instável')
        vetor=u(blocos[LISTA-4],4)
        self.origem,self.destino=[u(blocos[vetor],4*f['indice']) for f in fichas]
        exigir(self.origem!=self.destino,'Autoclonagem')
        self.novo=self.antes[self.origem][28:30]
        self.velho=self.antes[self.destino][28:30]
        exigir((self.velho,self.novo)==(b'\x48\0',b'\x55\0'),'Pesos fora do caso')

    def foto(self):
        return {p:bytes(v) for p,v in self.dados.items()}

    def ler_par(self):
        def ler(p,n):
            for base,v in self.dados.items():
                if base<=p and p+n<=base+len(v):
                    return bytes(v[p-base:p-base+n])
            if (p,n) in self.sondas:
                return self.sondas[p,n]
            raise ValueError('Leitura incompleta')
        return amostra(ler,(2111614,2882),mapa(),auditar=vinculos)

    def previsto(self,n):
        v=self.antes.copy()
        obj=v[self.destino]
        v[self.destino]=obj[:28]+self.novo[:n]+obj[28+n:]
        return v

    def executar(self, *, mascara=16383, transferidos=2, retorno=2, falha='', evento=None):
        exigir(self.estado=='pronta','Sessão encerrada')
        exigir(transferidos in (0,1,2) and falha in ('','envio','leitura','reparo','persistente'),
               'Injeção inválida')
        self.estado='bloqueada'
        def etapa(nome):
            if evento:
                evento(nome,self.dados)
        etapa('antes')
        if mascara!=16383 or self.foto()!=self.antes:
            return self.estado
        self.ler_par()
        if self.foto()!=self.antes:
            return self.estado
        self.envios+=1
        self.dados[self.destino][28:28+transferidos]=self.novo[:transferidos]
        etapa('depois')
        atual=self.foto()
        try:
            if falha=='envio' or retorno!=2 or transferidos!=2:
                raise OSError('Transferência incompleta ou incerta')
            if falha in ('leitura','persistente'):
                raise OSError('Verificação indisponível')
            exigir(atual==self.previsto(2),'Divergência após envio')
            self.ler_par()
            if falha=='reparo':
                raise OSError('Forçar compensação')
        except (OSError,ValueError):
            self.estado='bloqueada'
        else:
            self.estado='confirmada'
            return self.estado
        # A réplica conhece os bytes copiados. Um retorno curto não prova o efeito.
        if falha=='persistente':
            return self.estado
        etapa('recuperar')
        observado=self.foto()
        if observado!=atual or observado!=self.previsto(transferidos):
            return self.estado
        if observado!=self.antes:
            self.reparos+=1
            if falha!='reparo':
                self.dados[self.destino][28:30]=self.velho
            etapa('conferir')
        if self.foto()==self.antes:
            self.estado='restaurada' if self.reparos else 'intacta'
        return self.estado
