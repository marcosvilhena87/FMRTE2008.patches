"""Réplicas sem acesso ao jogo. A segunda diferencia todos os campos gravados."""
from .a054 import campo
from .a056_lab import replica as base
from .a057 import codigo, montar
from .verificar import analisar, exigir


def replica(original, valores=False):
    c = {}
    analisar(original, corpos=c)
    b = bytearray(base(original))
    p, old, _ = c[1085]
    _, labels = codigo(old)
    b[p-12:p+1016] = montar(original)[p-12:p+1016]
    i, j, k = (p+labels[x] for x in ('sucesso','catch','fim'))
    b[i:j-2] = bytes(j-i-2)
    if not valores:
        b[j:k-2] = b'\x7a'+bytes(k-j-3)
        return bytes(b)
    show = bytes.fromhex('288200000a26')
    exigir(b[j:k].count(show)==2,'Mensagens')
    b[j:k] = b[j:k].replace(show,campo(0x80,963)+b'\0',1).replace(
        show,bytes.fromhex('73db01000a7a'))

    def semente(f, indice):
        return bytes([2,3,31,indice,88])+(b'\x6a' if f==723 else b'')+campo(125,f)

    for ctor,load,ptr,inicio,campos in (
        (653,672,694,2,[695,696,702,697,698,699,700,701]),
        (714,715,703,10,[719,720,721,722,714,710,711,713,712,709,708,707,
                         706,705,704,717,718,716,715,723]),
        (843,844,871,30,range(872,897)),
        (957,958,897,55,range(899,953))):
        p,a,_ = c[ctor]
        b[p+6:p+13] = b'\x02\x03\x28'+(0x06000000+load).to_bytes(4,'little')
        p,a,_ = c[load]
        code = b'\x02\x03'+campo(125,ptr)+b''.join(
            semente(f,i) for i,f in enumerate(campos,inicio))
        exigir(len(code)<len(a),'Carga sintética')
        b[p:p+len(a)] = code.ljust(len(a)-1,b'\0')+b'\x2a'
    p = c[747][0]
    code = b''.join(semente(f,i) for i,f in zip([0,1,109,110,111,112],[735,736,725,726,727,728]))
    exigir(not any(b[p+220:p+220+len(code)]),'Reserva')
    b[p+220:p+220+len(code)] = code
    return bytes(b)
