"""Controlador de ensaio offline. Não é chamado pelo editor."""
from copy import deepcopy


def lote(origem, destinos, ler, preparar, confirmar):
    """Callbacks de réplica. confirmar retorna True só após conferência integral."""
    resultado = dict(confirmados=[], interrompido=None, incerto=None)
    atual = None
    em_gravacao = False
    try:
        destinos = tuple(destinos)
        if not destinos or any(type(i) is not int or i < 0 for i in (origem, *destinos)):
            raise ValueError("seleção inválida")
        base = deepcopy(ler(origem))
        vistos = {origem}
        ids, ponteiros = set(), set()
        def validar(ficha):
            ident, ptr = ficha[734], ficha[729]
            if (type(ident) is not int or ident <= 0 or type(ptr) is not int
                    or not 0 < ptr < 2**32 or ident in ids or ptr in ponteiros):
                raise ValueError("identidade ausente ou repetida")
            ids.add(ident)
            ponteiros.add(ptr)
        validar(base)
        alvos = {}
        for atual in destinos:
            if atual in vistos:
                raise ValueError("índice repetido")
            vistos.add(atual)
            alvos[atual] = deepcopy(ler(atual))
            validar(alvos[atual])
        def conferir():
            if ler(origem) != base:
                raise ValueError("origem alterada")
            for chave, esperado in alvos.items():
                if ler(chave) != esperado:
                    raise ValueError("destino alterado: %s" % chave)

        for atual, antes in alvos.items():
            conferir()
            copia = preparar(deepcopy(base), deepcopy(antes))
            if copia[729] != antes[729] or copia[739] is not None or copia[740] is not None:
                raise ValueError("isolamento inválido")
            copia[743] = deepcopy(antes[743])
            conferir()
            em_gravacao = True
            if confirmar(atual, copia) is not True:
                raise ValueError("confirmação incompleta")
            depois = ler(atual)
            if ler(origem) != base or any(antes[k] != depois[k] for k in (729,734,739,740,743)):
                raise ValueError("divergência após confirmação")
            alvos[atual] = deepcopy(depois)
            conferir()
            resultado['confirmados'].append(atual)
            em_gravacao = False
    except Exception as erro:
        resultado.update(interrompido=atual, erro=str(erro),
                         incerto=atual if em_gravacao else None)
    return resultado
