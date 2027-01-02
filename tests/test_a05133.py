import unittest
from tools.a05133 import Replica
from tools.a0513 import mapa
from test_a05132 import preparar, imagem


def mudar(quando,p,i):
    def evento(etapa,dados):
        if etapa==quando:
            dados[p][i]^=1
    return evento


class Auditoria5133(unittest.TestCase):
    def test_exclusoes(self):
        b=preparar()
        a=imagem(b)
        r=Replica(a)
        f=r.ler_par()[0]
        self.assertEqual(r.executar(),'confirmada')
        f[1]['campos'][764]=85
        self.assertEqual(r.ler_par()[0],f)
        self.assertEqual(r.foto(),r.previsto(2))
        self.assertEqual(imagem(b),a)
        for bit in range(15):
            r=Replica(a)
            self.assertEqual(r.executar(mascara=16383^(1<<bit)),'bloqueada')
            self.assertEqual(r.envios,0)

    def test_todos_campos(self):
        a=imagem(preparar())
        for o,col in [(0x20000,'comum'),(0x30000,'hibrido')]:
            for linha in mapa():
                p=o+dict(O=0,HAB=1024,PERS=2048)[linha['base']]
                r=Replica(a)
                self.assertEqual(r.executar(evento=mudar('antes',p,int(linha[col]))),'bloqueada')
                self.assertEqual(r.envios,0)

    def test_recuperacao(self):
        for n in range(3):
            for retorno in (-1,0,1,2,3):
                for falha in ('','leitura','envio'):
                    if (n,retorno,falha)==(2,2,''):
                        continue
                    r=Replica(imagem(preparar()))
                    self.assertEqual(r.executar(transferidos=n,retorno=retorno,falha=falha),
                                     'restaurada' if n else 'intacta')
                    self.assertEqual(r.foto(),r.antes)
                    self.assertEqual((r.envios,r.reparos),(1,int(n>0)))
                    with self.assertRaises(ValueError):
                        r.executar()

    def test_conflitos(self):
        for p in (0x10000,0x20000,0x30000,0x30000+7000,0x30000+8000,0x40000,
                  0x30000+4000,0x30000+6000,0x50100):
            for etapa in ('antes','depois','recuperar','conferir'):
                r=Replica(imagem(preparar()))
                self.assertEqual(r.executar(retorno=1,evento=mudar(etapa,p,-1)),'bloqueada')
                self.assertEqual(r.reparos,int(etapa=='conferir'))
                self.assertNotEqual(r.foto()[p][-1],r.antes[p][-1])

    def test_incerto(self):
        for falha in ('persistente','reparo'):
            r=Replica(imagem(preparar()))
            self.assertEqual(r.executar(falha=falha),'bloqueada')
            self.assertEqual(r.reparos,int(falha=='reparo'))
            self.assertNotEqual(r.foto(),r.antes)
