import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.patches import (SHA, backup_de, conferir_saida, executar, ler_plano,
                           objeto, preparar, publicar, validar_cil)


def exemplo():
    # Identificador reservado aos testes. Nenhum binário gerado é iniciado.
    return dict(versao=1, original=SHA, resultado=None, patches=[
        dict(id="PT-X01", conflitos=[], alteracoes=[
            dict(rid=9, il=247, antes="2030010000", depois="2031010000")])])


class Regras(unittest.TestCase):
    def test_json(self):
        with self.assertRaises(ValueError):
            json.loads('{"id":1,"id":2}', object_pairs_hook=objeto)
        for extra in ({"versao": True}, {"original": "0"*64}, {"patches": []},
                      {"resultado": "x"}, {"outra": 1}):
            with self.assertRaises(ValueError):
                ler_plano({**exemplo(), **extra})

    def test_conflito_unilateral_e_id(self):
        p = exemplo()
        p["patches"].append(exemplo()["patches"][0])
        with self.assertRaisesRegex(ValueError, "repetido"):
            ler_plano(p)
        p["patches"][1].update(id="PT-X02", conflitos=["PT-X01"])
        with self.assertRaisesRegex(ValueError, "conflito"):
            ler_plano(p)

    def test_cil(self):
        a = bytes.fromhex("7e01000004")
        b = bytes.fromhex("7e02000004")
        campos = {0x04000001: (1, 16, 2), 0x04000002: (1, 16, 2)}
        validar_cil(a, b, campos)
        for valor in [(2, 16, 2), (1, 16, 3), (1, 0, 2)]:
            campos[0x04000002] = valor
            with self.assertRaises(ValueError):
                validar_cil(a, b, campos)
        with self.assertRaises(ValueError):
            validar_cil(a, bytes.fromhex("2802000004"), campos)

    def test_fora_do_plano(self):
        with self.assertRaises(ValueError):
            conferir_saida(b"abc", b"abd", [], {})

    def test_sem_substituicao(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "existente"
            p.write_bytes(b"anterior")
            with self.assertRaises(FileExistsError):
                publicar(p, b"novo")
            self.assertEqual(p.read_bytes(), b"anterior")


@unittest.skipUnless(os.getenv("FMRTE_EXE"), "Defina FMRTE_EXE")
class Integracao(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pasta = Path(tmp.name)
        self.base, self.saida, self.volta, self.doc = [
            self.pasta / n for n in ("base.exe", "teste.exe", "volta.exe", "teste.json")]
        self.dados = Path(os.environ["FMRTE_EXE"]).read_bytes()
        self.base.write_bytes(self.dados)
        self.plano = exemplo()
        self.gravar()

    def gravar(self):
        self.doc.write_text(json.dumps(self.plano), encoding="utf8")

    def fixar(self):
        r = executar("simular", self.base, self.doc)
        self.plano["resultado"] = r["resultado"]
        self.gravar()

    def aplicar(self):
        executar("aplicar", self.base, self.doc, self.saida)

    def reverter(self):
        executar("reverter", self.saida, self.doc, self.volta)

    def tearDown(self):
        self.assertEqual(self.base.read_bytes(), self.dados)
        self.assertFalse(list(self.pasta.glob("*.tmp")))

    def test_ciclo(self):
        self.plano["patches"].append(dict(id="PT-X02", conflitos=[], alteracoes=[
            dict(rid=9, il=252, antes="205a010000", depois="205b010000")]))
        self.gravar()
        self.fixar()
        self.assertEqual(set(self.pasta.iterdir()), {self.base, self.doc})
        self.aplicar()
        self.assertEqual(backup_de(self.saida).read_bytes(), self.dados)
        self.assertEqual(sum(a != b for a, b in zip(self.dados, self.saida.read_bytes())), 2)
        self.reverter()
        self.assertEqual(self.volta.read_bytes(), self.dados)
        with self.assertRaises(ValueError):
            self.aplicar()
        with self.assertRaises(ValueError):
            preparar(self.saida.read_bytes(), self.plano)

    def test_campo_estatico(self):
        self.plano["patches"][0]["alteracoes"] = [
            dict(rid=87, il=22, antes="7e9e020004", depois="7e9f020004")]
        self.gravar()
        self.fixar()
        self.aplicar()
        self.reverter()
        self.assertEqual(self.volta.read_bytes(), self.dados)

    def test_hash_obrigatorio(self):
        with self.assertRaises(ValueError):
            self.aplicar()
        self.plano["resultado"] = "0"*64
        self.gravar()
        with self.assertRaises(ValueError):
            self.aplicar()
        self.assertFalse(backup_de(self.saida).exists())

    def test_recusas(self):
        for mudanca in [dict(rid=2000), dict(il=248), dict(antes="2032010000"),
                        dict(depois="2030"), dict(depois="2801000006")]:
            p = exemplo()
            p["patches"][0]["alteracoes"][0].update(mudanca)
            with self.assertRaises(ValueError):
                preparar(self.dados, p)
        p = exemplo()
        p["patches"].append({**exemplo()["patches"][0], "id": "PT-X02"})
        with self.assertRaisesRegex(ValueError, "sobrepostas"):
            preparar(self.dados, p)

    def test_interrupcao(self):
        self.fixar()
        link = os.link

        def falhar(a, b):
            if b == self.saida:
                raise OSError("falha antes da publicação")
            link(a, b)

        with patch("tools.patches.os.link", side_effect=falhar):
            with self.assertRaises(OSError):
                self.aplicar()
        self.assertFalse(self.saida.exists())
        self.assertEqual(backup_de(self.saida).read_bytes(), self.dados)
        self.aplicar()
        self.reverter()

    def test_backup_corrompido(self):
        self.fixar()
        backup_de(self.saida).write_bytes(b"invalido")
        with self.assertRaises(ValueError):
            self.aplicar()
        self.assertFalse(self.saida.exists())

    def test_reversao_recusada(self):
        self.fixar()
        self.aplicar()
        copia = self.saida.read_bytes()
        self.saida.write_bytes(b"outra")
        with self.assertRaises(ValueError):
            self.reverter()
        self.saida.write_bytes(copia)
        backup_de(self.saida).write_bytes(b"outra")
        with self.assertRaises(ValueError):
            self.reverter()
        self.assertFalse(self.volta.exists())
