"""Confere arquivos e testa a reversão em pasta temporária. Não inicia processos."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .patches import executar
from .verificar import SHA, exigir, resumo

FM = "157f484be2ead4ab27006d1002c2c666a7228197b88b14c8d026e76f31b1d62d"
PILOTO = "7f1aaaea2e0e4b74b3edfcf730a6032e959099f9bd639ae3b686fb8b26a6b23d"
PLANO = Path(__file__).resolve().parents[1]/"patches/PT-A05.3-lab.json"


def conferir(editor, jogo):
    exigir(resumo(jogo.read_bytes())==FM, "Imagem FM 52395 divergente")
    original = editor.read_bytes()
    exigir(resumo(original)==SHA, "Editor divergente")
    with TemporaryDirectory() as pasta:
        a,r = Path(pasta)/'piloto.lab',Path(pasta)/'restaurado.lab'
        executar('aplicar',editor,PLANO,a)
        novo = a.read_bytes()
        exigir(resumo(novo)==PILOTO and len(novo)==len(original),"Piloto divergente")
        executar('reverter',a,PLANO,r)
        exigir(r.read_bytes()==editor.read_bytes()==original,"Reversão divergente")
        return dict(build=52395, editor=SHA, jogo=FM, piloto=PILOTO,
                    bytes_alterados=sum(x!=y for x,y in zip(original,novo)),
                    reversao_integral=True, escopo="somente arquivos",
                    liberado_para_partida=False)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("editor",type=Path)
    p.add_argument("jogo",type=Path)
    args = p.parse_args()
    try:
        print(json.dumps(conferir(args.editor,args.jogo),indent=2))
    except (OSError,ValueError) as erro:
        p.error(str(erro))
