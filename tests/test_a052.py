import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from copy import deepcopy
from tools.a052 import montar
from tools.a052_lote import lote
from tools.patches import executar
from tools.verificar import analisar, resumo
from test_a05 import jogador, trecho
from test_a05_auditoria import decodificar, ESPERADO


class Lote(unittest.TestCase):
    def setUp(self):
        self.banco = {k:jogador(k*1000,3) for k in (1,2,3,4)}
        for k,p in self.banco.items():
            p[734] = k
        self.inicio = deepcopy(self.banco)

    def preparar(self, src, dst):
        src[729] = dst[729]
        src[739] = src[740] = None
        return src

    def confirmar(self, k, copia):
        self.banco[k][737]['valor'] = copia[737]['valor']
        return True

    def rodar(self, alvos, gravar):
        return lote(1,alvos,self.banco.__getitem__,self.preparar,gravar)

    def test_selecao(self):
        for alvos in ([],[2,1],[2,2],[2,-1],[2,9]):
            self.assertIn('erro',self.rodar(alvos,self.confirmar))
            self.assertEqual(self.banco,self.inicio)

    def test_sucesso(self):
        self.assertEqual(self.rodar([2,3],self.confirmar)['confirmados'],[2,3])
        self.assertEqual(self.inicio[1],self.banco[1])
        for k in (2,3):
            self.assertEqual(self.banco[k][737]['valor'],2000)
            for campo in (739,740):
                self.assertEqual(self.banco[k][campo],self.inicio[k][campo])

    def test_alteracao(self):
        def mudar(k,p):
            self.banco[1][737]['valor'] += 1
            return True
        r = self.rodar([2,3],mudar)
        self.assertEqual(r['incerto'],2)
        self.assertEqual(self.banco[3],self.inicio[3])

    def test_falhas(self):
        for modo in ('parcial','exceção','contrato'):
            self.banco = deepcopy(self.inicio)
            def falhar(k,p):
                if k == 2:
                    return self.confirmar(k,p)
                if modo=='exceção':
                    raise OSError('falha')
                if modo=='contrato':
                    self.banco[k][739] = None
                    return True
                return False
            r = self.rodar([2,3,4],falhar)
            self.assertEqual((r['confirmados'],r['incerto']),([2],3))
            self.assertEqual(self.banco[4],self.inicio[4])


@unittest.skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class Imagem(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = Path(os.environ['FMRTE_EXE'])
        cls.b = cls.original.read_bytes()
        cls.c = {}
        analisar(cls.b,corpos=cls.c)
        cls.pos = cls.c[1085][0]
        cls.lab = montar(cls.b)
        cls.il = cls.lab[cls.pos:cls.pos+940]

    def test_integridade(self):
        self.assertEqual(self.b[:self.pos+36],self.lab[:self.pos+36])
        self.assertEqual(self.b[self.pos+252:],self.lab[self.pos+252:])
        self.assertEqual(decodificar(self.il,self.c),ESPERADO)
        replica = montar(self.b,True)
        self.assertEqual(resumo(replica),'758f41ab13b99efe6dab60142f6f3dc7b948d5bee6e28b1f511c43810d3a6cdf')
        self.assertEqual(replica[self.pos+771:self.pos+777],bytes(6))
        with TemporaryDirectory() as d:
            p = Path(__file__).resolve().parents[1]/'patches/PT-A05.2-lab.json'
            a,r = Path(d)/'a',Path(d)/'r'
            executar('aplicar',self.original,p,a)
            self.assertEqual(a.read_bytes(),self.lab)
            executar('reverter',a,p,r)
            self.assertEqual(r.read_bytes(),self.b)

    def test_desvios_do_piloto(self):
        origem = jogador(1000,3)
        origem[734] = 11
        for chave,ptr,ident,atual in [(-1,2000,12,11),(42,2000,12,11),(2,0,12,11),
                                      (2,1000,11,11),(2,2000,11,11),(2,2000,12,13)]:
            banco = {'indices':{2:ptr},2000:jogador(2000,3),1000:deepcopy(origem)}
            banco[2000][734] = ident
            banco[1000][734] = atual
            with self.assertRaisesRegex(ValueError,'Veto CIL'):
                trecho(self.il,36,252,{1067:42,1068:origem},{0:chave},banco)

    def test_duas_preparacoes(self):
        origem = jogador(1000,3)
        origem[734] = 11
        banco = {'indices':{2:2000,3:3000},1000:deepcopy(origem)}
        for k in (2,3):
            banco[k*1000] = jogador(k*1000,3)
            banco[k*1000][734] = k
        antes = deepcopy(banco)
        for chave in (2,3):
            locais = {0:chave}
            trecho(self.il,36,252,{1067:42,1068:origem},locais,banco)
            p = locais[3]
            self.assertEqual(p[729],chave*1000)
            self.assertEqual(trecho(self.c[749][1],174,212,p,{},{}),[])
            self.assertEqual(p[737][703],chave*1000+737)
            self.assertEqual(banco,antes)
