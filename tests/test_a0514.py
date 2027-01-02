import json
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from test_a05132 import preparar,imagem
from tools import a0514 as t


class Persistencia(TestCase):
    def setUp(self):
        self.b=preparar()
        self.b.blocos[0x30000][456]=1
        self.antes=imagem(self.b)
        self.r={'sessoes':[]}
        ref=t.referencia(t.capturas(self.b.ler)[0])
        mock=patch.object(t,'BASE',ref)
        mock.start()
        self.addCleanup(mock.stop)
        self.envios=[]

    def enviar(self,p,peso):
        self.assertEqual(p,0x30000+28)
        self.envios.append(peso)
        self.b.blocos[0x30000][28:30]=peso.to_bytes(2,'little')
        return True,2

    def test_ciclo(self):
        for i in range(3):
            t.etapa(self.b.ler,self.enviar if i<2 else None,self.r,i)
        self.assertEqual(self.envios,[85,72])
        self.assertEqual(imagem(self.b),self.antes)
        self.assertEqual([s['peso'] for s in self.r['sessoes']],[72,85,72])

    def test_divergencias(self):
        t.etapa(self.b.ler,self.enviar,self.r,0)
        for p,j in [(0x30000,28),(0x30000+6000,14),(0x30000+8000,16),
                    (0x30000+1024,48),(0x20000,28),(0x50100,4),(0x30000,456)]:
            self.b.blocos[p][j]^=1
            with self.assertRaises(ValueError):
                t.etapa(self.b.ler,self.enviar,{'sessoes':self.r['sessoes'][:]},1)
            self.b.blocos[p][j]^=1
        self.assertEqual(self.envios,[85])

    def test_curto(self):
        def curto(p,v):
            self.enviar(p,v)
            return True,1 if v==85 else 2
        with self.assertRaises(ValueError):
            t.etapa(self.b.ler,curto,self.r,0)
        self.assertTrue(self.r['sessoes'][0]['compensado'])
        self.assertEqual(imagem(self.b),self.antes)

    def test_salvar_como(self):
        with TemporaryDirectory() as d:
            pasta=Path(d)
            original=pasta/'base.fm'
            original.write_bytes(b'base')
            def digitar(msg):
                if msg.startswith('Digite'):
                    return msg.split('exatamente ')[1].split(' :')[0]
                nome=next(pasta.glob('A06-0214-????????????.fm')).stem
                peso=self.envios[-1]
                (pasta/(nome+'-'+str(peso)+'.fm')).write_bytes(bytes([peso]))
                self.b=preparar()
                self.b.blocos[0x30000][456]=1
                self.b.blocos[0x30000][28]=peso
            def executar(pid,r,operacao):
                operacao(self.b.ler,self.enviar,r)
            with patch.object(t,'instancia',side_effect=[[],[1],[],[2],[],[3]]), \
                 patch.object(t,'executar',executar),patch('builtins.input',digitar), \
                 patch.object(t,'processo',side_effect=lambda pid:nullcontext(self.b.ler)):
                t.campanha(original,pasta)
            self.assertTrue(json.loads(next(pasta.glob('*.json')).read_text(encoding='utf8'))['aprovado'])
            self.assertEqual(original.read_bytes(),b'base')
