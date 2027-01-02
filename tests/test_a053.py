from copy import deepcopy
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tools.a052 import montar as v6
from tools.a053 import montar as v7
from tools.a052_lote import lote
from tools.patches import executar
from tools.verificar import analisar, resumo
from test_a05 import jogador, trecho
from test_a05_auditoria import decodificar, ESPERADO


def ficha(ptr, ident, valor):
    p = jogador(ptr,3)
    p[734] = ident
    for grupo in ESPERADO:
        for obj,campo in grupo:
            if campo not in (738,742,741):
                (p[obj] if obj else p)[campo] = valor
    return p


class Estabilidade(unittest.TestCase):
    def test_deteccao(self):
        for modo in ('origem','outro','relations','anterior','normal'):
            banco = {k:ficha(k*1000,k,70+k) for k in (1,2,3)}
            def preparar(p,d):
                if modo=='origem':
                    banco[1][737][712] += 1
                if modo=='outro':
                    banco[3][739] = None
                p[729],p[739],p[740] = d[729],None,None
                return p
            def confirmar(k,p):
                self.assertEqual(p[743], banco[k][743])
                banco[k][737][712] = p[737][712]
                if modo=='relations':
                    banco[k][743].append(0)
                if modo=='anterior' and k==3:
                    banco[2][740] = None
                return True
            r = lote(1,[2,3],banco.__getitem__,preparar,confirmar)
            if modo=='normal':
                self.assertEqual(r['confirmados'],[2,3])
            elif modo in ('origem','outro'):
                self.assertIn('erro',r)
                self.assertEqual(banco[2][737][712],72)
            else:
                self.assertEqual(r['incerto'],2 if modo=='relations' else 3)


@unittest.skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
class Comparacao(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe = Path(os.environ['FMRTE_EXE'])
        cls.b = cls.exe.read_bytes()
        cls.c = {}
        analisar(cls.b,corpos=cls.c)
        cls.pos = cls.c[1085][0]

    def test_22_por_versao(self):
        casos = [(-1,12,0),(0,12,0),(42,12,0),(10000,12,0),(20000,11,0),
                 (20000,12,0),(30000,13,32767)] + [(20000,12,1<<i) for i in range(15)]
        for montar in (v6,v7):
            il = montar(self.b)[self.pos:self.pos+940]
            grupos = decodificar(il,self.c)
            self.assertEqual(grupos,ESPERADO)
            for n,(key,ident,mask) in enumerate(casos):
                with self.subTest(versao=montar.__module__,cenario=n+1):
                    src,dst = ficha(10000,11,85),ficha(key,ident,72)
                    banco = {'indices':{key:key},key:dst,10000:src}
                    antes = deepcopy(banco)
                    locais = {0:key}
                    args = (il,30 if montar is v7 else 36,252,{1067:42,1068:src},locais,banco)
                    if n < 5:
                        with self.assertRaisesRegex(ValueError,'Veto CIL'):
                            trecho(*args)
                        self.assertEqual(banco,antes)
                        continue
                    trecho(*args)
                    p,d = locais[3],locais[2]
                    self.assertEqual(p[743],dst[743] if montar is v7 else src[743])
                    for i,grupo in enumerate(grupos):
                        for obj,campo in grupo:
                            a,t = (p[obj],d[obj]) if obj else (p,d)
                            if mask & (1<<i):
                                a[campo] = t[campo]
                            if campo in (738,742,741):
                                self.assertEqual(a[campo] is t[campo],bool(mask & (1<<i)))
                            else:
                                self.assertEqual(a[campo],72 if mask & (1<<i) else 85)
                    self.assertEqual(trecho(self.c[749][1],174,212,p,{},{}),[])
                    self.assertEqual(banco,antes)

    def test_reversao(self):
        plano = Path(__file__).resolve().parents[1]/'patches/PT-A05.3-lab.json'
        with TemporaryDirectory() as d:
            a,r = Path(d)/'a',Path(d)/'r'
            executar('aplicar',self.exe,plano,a)
            b = a.read_bytes()
            self.assertEqual(len(b),len(self.b))
            self.assertEqual(b[:self.pos+30],self.b[:self.pos+30])
            self.assertEqual(b[self.pos+252:],self.b[self.pos+252:])
            self.assertEqual(sum(x!=y for x,y in zip(b,self.b)),212)
            executar('reverter',a,plano,r)
            self.assertEqual(r.read_bytes(),self.b)
            self.assertEqual(resumo(v7(self.b,True)),
                             '80db40efaed1085b948333a96d20b6ed291ee8a7bf0965be655ee3a08f7c2b1d')
