import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from tools.a05135 import duplicar,escopo,resumo,comparar
from tools.verificar import analisar


class Preparo(unittest.TestCase):
    def test_copia(self):
        with TemporaryDirectory() as d:
            base=Path(d)/'partida base.fm'
            base.write_bytes(b'')
            with self.assertRaises(ValueError):
                duplicar(base)
            base.write_bytes(b'a'*1100000)
            with patch('tools.a05135.uuid.uuid4') as gerar:
                gerar.return_value.hex='0123456789abcdef'
                copia,digest=duplicar(base)
                self.assertEqual(resumo(copia),digest)
                self.assertEqual(resumo(base),digest)
                copia.write_bytes(b'protegido')
                with self.assertRaises(FileExistsError):
                    duplicar(base)
                self.assertEqual(copia.read_bytes(),b'protegido')
                self.assertEqual(resumo(base),digest)

    def test_escopo(self):
        escopo(16383)
        for i in range(15):
            with self.assertRaises(ValueError):
                escopo(16383^(1<<i))

    def test_rejeita(self):
        r=dict(previa=dict(mascara=16383,envios=0),gravacao_autorizada=False,fichas=[])
        self.assertFalse(comparar(r)['pre_ensaio_conforme'])
        r['previa']['envios']=1
        with self.assertRaises(ValueError):
            comparar(r)

    @unittest.skipUnless(os.getenv('FMRTE_EXE'),'Defina FMRTE_EXE')
    def test_pop(self):
        corpos={}
        analisar(Path(os.environ['FMRTE_EXE']).read_bytes(),corpos=corpos)
        for rid,offset,api in [(1411,0x16,1417),(1413,0x0d,1418)]:
            _,code,lim=corpos[rid]
            self.assertIn(offset,lim)
            self.assertIn(offset+5,lim)
            self.assertEqual(code[offset:offset+6],b'\x28'+(0x06000000+api).to_bytes(4,'little')+b'\x26')
