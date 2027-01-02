"""Auditoria estática exclusiva da imagem original. Não carrega o assembly."""
import argparse
import csv
import hashlib
import json
import struct
import uuid
from collections import Counter
from pathlib import Path

SHA = "e7ba25394eb1f69fc73814a4cbe198a45a5681670f7472a07d9ba9f2a0b3fb07"
MATRIZ = "175cc02600b547ff738d7502e56265985300be9759d7ec87814eb7ed0a53f8a8"
COLUNAS = "rid RVA cabecalho bytes instrucoes clausulas SHA256_codigo".split()


def exigir(ok, mensagem):
    if not ok:
        raise ValueError(mensagem)


def resumo(dados):
    return hashlib.sha256(dados).hexdigest()


def contar(codigo, frequencias, limites=None):
    """Percorre operandos ECMA-335 e verifica destinos de saltos locais."""
    if limites is None:
        limites = set()
    saltos = set()
    pos = 0
    while pos < len(codigo):
        limites.add(pos)
        op = codigo[pos]
        pos += 1
        if op == 254:
            op = 0xfe00 + codigo[pos]
            pos += 1
        frequencias[op] += 1
        if op == 0x45:
            n = struct.unpack_from("<I", codigo, pos)[0]
            pos += 4
            fim = pos + 4*n
            saltos.update(fim + d for d, in struct.iter_unpack("<i", codigo[pos:fim]))
            pos = fim
        elif 43 <= op <= 68 or op in (221, 222):
            size = 1 if op <= 55 or op == 222 else 4
            delta = int.from_bytes(codigo[pos:pos+size], "little", signed=True)
            pos += size
            saltos.add(pos + delta)
        elif op in (33, 35):
            pos += 8
        elif op in (32, 34, 40, 111, 114, 115, 116, 117, 121, 123, 124, 125,
                    126, 128, 140, 141, 143, 165, 208, 0xfe06, 0xfe15, 0xfe16):
            pos += 4
        elif 14 <= op <= 19 or op == 31:
            pos += 1
        # Os demais opcodes desta imagem autenticada não têm operando.
    exigir(pos == len(codigo) and saltos <= limites, "CIL ou salto inválido")
    return len(limites)


def comparar(linhas, referencia=None):
    if referencia is not None:
        with referencia.open(encoding="utf-8-sig", newline="") as arquivo:
            mapa = csv.DictReader(arquivo)
            exigir(mapa.fieldnames[:7] == COLUNAS, "Colunas divergentes")
            esperado = [[r[c] for c in COLUNAS] for r in mapa]
        exigir(len(esperado) == len(linhas), "Quantidade de métodos divergente")
        for a, b in zip(linhas, esperado):
            exigir(a == b, "Divergência no RID " + a[0])
    dados = "".join(",".join(r) + "\n" for r in linhas)
    exigir(resumo(dados.encode()) == MATRIZ, "Inventário CIL divergente")


def analisar(b, referencia=None, *, corpos=None, campos=None, nomes=None):
    exigir(len(b) == 649728 and resumo(b) == SHA, "Imagem desconhecida (tamanho ou SHA-256)")

    def u(p):
        return struct.unpack_from("<H", b, p)[0]

    def d(p):
        return struct.unpack_from("<I", b, p)[0]

    pe = d(60)
    opt = pe + 24
    exigir(b[:2] == b"MZ" and b[pe:pe+4] == b"PE\0\0" and
           u(pe+4) == 332 and u(opt) == 267, "PE32 incompatível")
    secoes = {}
    for i in range(u(pe+6)):
        p = opt + u(pe+20) + 40*i
        nome = b[p:p+8].rstrip(b"\0").decode()
        secoes[nome] = dict(rva=d(p+12), tamanho=d(p+16), offset=d(p+20))

    def localizar(rva):
        for s in secoes.values():
            delta = rva - s["rva"]
            if 0 <= delta < s["tamanho"]:
                return s["offset"] + delta
        raise ValueError("RVA fora das seções")

    cli = localizar(d(opt+208))
    md = localizar(d(cli+8))
    exigir(b[md:md+4] == b"BSJB" and d(cli+20) == 0x060001f3, "CLI divergente")
    fim = md + 16 + d(md+12)
    runtime = b[md+16:fim].rstrip(b"\0").decode()
    fluxos = {}
    p = fim + 4
    for _ in range(u(fim+2)):
        zero = b.index(0, p+8)
        fluxos[b[p+8:zero].decode()] = md + d(p)
        p = (zero+4) & ~3
    t = fluxos["#~"]
    mask = struct.unpack_from("<Q", b, t+8)[0]
    p = t + 24
    tabelas = Counter()
    for i in range(64):
        if mask >> i & 1:
            tabelas[i] = d(p)
            p += 4
    exigir(b[t+6] & 7 == 0 and not tabelas[3] and not tabelas[5], "Layout incompatível")
    exigir([tabelas[i] for i in (2, 4, 6, 20, 23)] == [100, 1554, 1421, 8, 301],
           "Contagens CLI divergentes")
    guid = fluxos["#GUID"] + 16*(u(p+4)-1)
    metodos = p + 10*tabelas[0] + 6*tabelas[1] + 14*tabelas[2] + 6*tabelas[4]
    if campos is not None or nomes is not None:
        # FieldList e assinatura são índices de 16 bits nesta imagem fixa.
        tipos = p + 10*tabelas[0] + 6*tabelas[1]
        for i in range(tabelas[2]):
            primeiro = u(tipos + 14*i + 10)
            limite = u(tipos + 14*(i+1) + 10) if i+1 < tabelas[2] else tabelas[4]+1
            for rid in range(primeiro, limite):
                campo = metodos - 6*(tabelas[4]-rid+1)
                if nomes is not None:
                    inicio_nome = fluxos["#Strings"] + u(campo+2)
                    nomes[rid] = b[inicio_nome:b.index(0,inicio_nome)].decode()
                if campos is not None:
                    campos[0x04000000 + rid] = (i+1, u(campo), u(campo+4))
    linhas, freq = [], Counter()
    for rid in range(1, tabelas[6]+1):
        rva = d(metodos + 14*(rid-1))
        tipo, corpo, eh = "sem RVA", b"", 0
        if rva:
            a = localizar(rva)
            if b[a] & 3 == 2:
                tipo, inicio, n, mais = "tiny", a+1, b[a] >> 2, False
            else:
                exigir(b[a] & 3 == 3, "Cabeçalho CIL inválido")
                tipo, inicio, n, mais = "fat", a + 4*(u(a) >> 12), d(a+4), b[a] & 8
            corpo = b[inicio:inicio+n]
            end = inicio+n
            while mais:
                sec = (end+3) & ~3
                grande, mais = b[sec] & 64, b[sec] & 128
                tamanho = d(sec) >> 8 if grande else b[sec+1]
                qtd, resto = divmod(tamanho-4, 24 if grande else 12)
                exigir(b[sec] & 63 == 1 and not resto and qtd > 0, "Seção EH inválida")
                eh += qtd
                end = sec + tamanho
        limites = set()
        total = contar(corpo, freq, limites)
        if corpos is not None and rva:
            corpos[rid] = (inicio, corpo, limites)
        linhas.append(list(map(str, [rid, hex(rva), tipo, len(corpo), total,
                                      eh, resumo(corpo) if corpo else ""])))
    comparar(linhas, referencia)
    return dict(sha256=SHA, bytes=len(b), formato="PE32 i386", secoes=secoes,
                runtime=runtime, mvid=str(uuid.UUID(bytes_le=b[guid:guid+16])),
                entrada=hex(d(cli+20)), flags_cli=hex(d(cli+16)), fluxos=fluxos,
                tabelas=dict(tabelas), cabecalhos=Counter(r[2] for r in linhas),
                bytes_cil=sum(int(r[3]) for r in linhas), instrucoes=sum(freq.values()),
                opcodes=len(freq), clausulas=sum(int(r[5]) for r in linhas),
                sha256_matriz=MATRIZ)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("imagem", type=Path)
    parser.add_argument("--referencia", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(analisar(args.imagem.read_bytes(), args.referencia), indent=2))
    except (ValueError, OSError, csv.Error) as erro:
        parser.error(str(erro))
