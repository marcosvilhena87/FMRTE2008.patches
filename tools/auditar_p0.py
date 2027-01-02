"""Confere instruções dos oito P0 sem carregar nem modificar o assembly."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from .verificar import analisar, exigir

REFERENCIA = Path(__file__).resolve().parents[1] / "matriz" / "p0.csv"


def auditar(dados):
    corpos = {}
    analisar(dados, corpos=corpos)
    pontos = Counter()
    with REFERENCIA.open(encoding="utf8", newline="") as arquivo:
        for linha in csv.DictReader(arquivo):
            rid, il = int(linha["rid"]), int(linha["IL"], 16)
            _, codigo, limites = corpos[rid]
            trecho = bytes.fromhex(linha["bytes"])
            exigir(il in limites and trecho and codigo.startswith(trecho, il),
                   f"Divergência em {rid}/{il:04X}")
            pontos[linha["id"]] += 1
    exigir(set(pontos) == set("A05 H01 H02 P02 M01 M02 M03 M05".split()), "Cobertura P0")
    chamadas, descartes, contratos = Counter(), Counter(), Counter()
    rotas = []
    for rid, (_, codigo, limites) in corpos.items():
        for il in sorted(limites):
            if codigo[il] not in (0x28, 0x6f):
                continue
            token = int.from_bytes(codigo[il+1:il+5], "little")
            if token >> 24 != 6:
                continue
            alvo = token & 0xffffff
            if 1409 <= alvo <= 1413:
                chamadas[alvo] += 1
            if alvo == 749:
                rotas.append(f"{rid}/{il:04X}")
            if 602 <= alvo <= 605:
                exigir(codigo[il+5:il+6] == b"\x26", "Resultado sem pop")
                descartes[alvo] += 1
                if rid in (357, 364):
                    contratos[rid] += 1
    exigir(chamadas == {1409:21, 1410:21, 1411:22, 1412:1, 1413:6}, "Serviços")
    exigir(descartes == {602:3, 603:33, 604:51, 605:175}, "Contagens")
    exigir(contratos == {357:12, 364:6}, "Contrato e empréstimo")
    exigir(rotas == "20/001C 423/0156 1085/0304 1144/0085 1145/0085 1146/013F".split(),
           "Chamadores de 749")
    return dict(pontos=pontos, chamadas=chamadas, descartes=descartes,
                gravadores=contratos, rotas_749=rotas)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("imagem", type=Path)
    print(json.dumps(auditar(parser.parse_args().imagem.read_bytes()), indent=2))
