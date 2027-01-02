"""Aplicação conservadora sobre cópia. Nunca escreve no arquivo de entrada."""
import argparse
import json
import os
import re
import tempfile
from pathlib import Path

from .verificar import SHA, analisar, exigir, resumo


def objeto(pares):
    valor = dict(pares)
    exigir(len(valor) == len(pares), "Chave JSON repetida")
    return valor


def chaves(obj, nomes):
    exigir(type(obj) is dict and set(obj) == set(nomes.split()), "Estrutura inválida")


def lista(valor):
    exigir(type(valor) is list, "Esperada lista")
    return valor


def identificador(valor):
    exigir(type(valor) is str and re.fullmatch(r"PT-[A-Z][0-9]{2}", valor), "ID inválido")
    return valor


def ler_plano(plano):
    chaves(plano, "versao original resultado patches")
    exigir(type(plano["versao"]) is int and plano["versao"] == 1, "Versão inválida")
    exigir(plano["original"] == SHA, "Base incompatível")
    alvo = plano["resultado"]
    exigir(alvo is None or (type(alvo) is str and re.fullmatch("[0-9a-f]{64}", alvo)),
           "SHA-256 de saída inválido")
    ids, conflitos, itens = set(), set(), []
    for patch in lista(plano["patches"]):
        chaves(patch, "id conflitos alteracoes")
        nome = identificador(patch["id"])
        exigir(nome not in ids, "ID repetido")
        ids.add(nome)
        conflitos.update(identificador(x) for x in lista(patch["conflitos"]))
        exigir(lista(patch["alteracoes"]), "Patch vazio")
        for item in patch["alteracoes"]:
            chaves(item, "rid il antes depois")
            rid, il = item["rid"], item["il"]
            exigir(type(rid) is int and type(il) is int and rid > 0 and il >= 0, "RID/IL inválido")
            for k in ("antes", "depois"):
                exigir(type(item[k]) is str and re.fullmatch(r"(?:[0-9a-fA-F]{2})+", item[k]),
                       "Hexadecimal inválido")
            a, b = bytes.fromhex(item["antes"]), bytes.fromhex(item["depois"])
            exigir(a != b and len(a) == len(b), "Alteração vazia ou com tamanho diferente")
            itens.append((rid, il, a, b, nome))
    exigir(ids and not ids & conflitos, "Plano vazio ou conflito declarado")
    return itens


def validar_cil(a, b, campos):
    # O formato v1 preserva o opcode e a forma da pilha por construção.
    larguras = {0x1f: 2, 0x20: 5, 0x21: 9, 0x7e: 5}
    exigir(a[0] == b[0] and larguras.get(a[0]) == len(a) == len(b), "CIL não suportado")
    if a[0] == 0x7e:
        origem, destino = (campos.get(int.from_bytes(x[1:], "little")) for x in (a, b))
        exigir(origem and origem == destino and origem[1] & 0x10, "Campo incompatível")


def preparar(dados, plano):
    if isinstance(plano, dict) and plano.get("versao") == 21:
        from .p02 import preparar as preparar_p02
        return preparar_p02(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 20:
        from .m05 import preparar as preparar_m05
        return preparar_m05(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 19:
        from .h01 import preparar as preparar_h01
        return preparar_h01(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 18:
        from .h02 import preparar as preparar_h02
        return preparar_h02(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 17:
        from .a05_integrado import preparar as preparar_integrado
        return preparar_integrado(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 16:
        from .m03 import preparar as preparar_m03
        return preparar_m03(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 15:
        from .m02 import preparar as preparar_m02
        return preparar_m02(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 14:
        from .m01 import preparar as preparar_m01
        return preparar_m01(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 13:
        from .a0511 import preparar as preparar_0511
        return preparar_0511(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 12:
        from .a0510 import preparar as preparar_0510
        return preparar_0510(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 11:
        from .a059 import preparar as preparar_059
        return preparar_059(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 10:
        from .a058 import preparar as preparar_058
        return preparar_058(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 8:
        from .a056 import preparar as preparar_056
        return preparar_056(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 9:
        from .a057 import preparar as preparar_057
        return preparar_057(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 7:
        from .a053 import preparar as preparar_053
        return preparar_053(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 6:
        from .a052 import preparar as preparar_052
        return preparar_052(dados, plano)
    if isinstance(plano, dict) and plano.get("versao") == 5:
        from .a05 import preparar_a05
        return preparar_a05(dados, plano)
    itens = ler_plano(plano)
    corpos, campos = {}, {}
    analisar(dados, corpos=corpos, campos=campos)
    mudancas = []
    for rid, il, a, b, nome in itens:
        exigir(rid in corpos, "Método ausente ou sem corpo")
        inicio, corpo, limites = corpos[rid]
        exigir(il in limites, "IL fora de instrução")
        fim = min((p for p in limites if p > il), default=len(corpo))
        exigir(corpo[il:fim] == a, f"{nome} RID {rid} IL {il}: instrução anterior divergente")
        validar_cil(a, b, campos)
        mudancas.append((inicio+il, a, b, nome))
    saida = bytearray(dados)
    anterior = 0
    for pos, a, b, nome in sorted(mudancas):
        exigir(pos >= anterior, "Instruções sobrepostas")
        anterior = pos + len(a)
        saida[pos:anterior] = b
    conferir_saida(dados, saida, mudancas, campos)
    digest = resumo(saida)
    exigir(plano["resultado"] in (None, digest), "SHA-256 final divergente")
    return bytes(saida), dict(original=SHA, resultado=digest, instrucoes=len(itens),
                              patches=[p["id"] for p in plano["patches"]])


def conferir_saida(original, saida, mudancas, campos):
    inverso = bytearray(saida)
    for pos, a, b, nome in mudancas:
        trecho = saida[pos:pos+len(b)]
        exigir(trecho == b, f"{nome}: instrução posterior divergente")
        validar_cil(a, trecho, campos)
        inverso[pos:pos+len(a)] = a
    exigir(inverso == original, "Alteração fora do plano")


def publicar(destino, conteudo):
    # Link no mesmo volume torna visível somente o arquivo completo, sem substituir.
    fd, caminho = tempfile.mkstemp(dir=destino.parent, prefix=".fmrte-", suffix=".tmp")
    tmp = Path(caminho)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(conteudo)
            f.flush()
            os.fsync(f.fileno())
        exigir(tmp.read_bytes() == conteudo, "Falha na verificação do temporário")
        os.link(tmp, destino)
    finally:
        tmp.unlink(missing_ok=True)


def backup_de(destino):
    return destino.with_name(destino.name + ".original.bak")


def executar(acao, entrada, manifesto, destino=None):
    exigir(acao in ("simular", "aplicar", "reverter"), "Ação inválida")
    plano = json.loads(manifesto.read_text(encoding="utf-8-sig"), object_pairs_hook=objeto)
    exigir(acao == "simular" or destino is not None, "Informe o destino")
    if acao != "simular":
        exigir(plano.get("resultado") if isinstance(plano, dict) else False, "Fixe o SHA-256 final")
        exigir(not os.path.lexists(destino), "Destino já existe")
    origem = backup_de(entrada) if acao == "reverter" else entrada
    exigir(not origem.is_symlink() and origem.is_file(), "Origem ou backup inválido")
    dados = origem.read_bytes()
    corrigido, relatorio = preparar(dados, plano)
    if acao == "aplicar":
        backup = backup_de(destino)
        if not os.path.lexists(backup):
            publicar(backup, dados)
        exigir(not backup.is_symlink() and backup.is_file() and not backup.samefile(entrada)
               and backup.read_bytes() == dados,
               "Backup divergente")
        exigir(entrada.read_bytes() == dados, "Entrada mudou durante a operação")
        publicar(destino, corrigido)
        relatorio["backup"] = str(backup)
    elif acao == "reverter":
        exigir(entrada.is_file() and not entrada.is_symlink() and entrada.read_bytes() == corrigido,
               "Cópia corrigida divergente")
        publicar(destino, dados)
    if acao != "simular":
        relatorio.update(destino=str(destino), sha256_publicado=SHA if acao == "reverter"
                         else relatorio["resultado"])
    return dict(acao=acao, **relatorio)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acao", choices=["simular", "aplicar", "reverter"])
    parser.add_argument("entrada", type=Path)
    parser.add_argument("manifesto", type=Path)
    parser.add_argument("destino", nargs="?", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(executar(**vars(args)), indent=2))
    except (ValueError, OSError) as erro:
        parser.error(str(erro))
