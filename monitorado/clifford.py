"""Grupo simplético de dois qubits na base (X0, X1, Z0, Z1)."""

from collections import deque
from functools import lru_cache
from operator import itemgetter


def combinar(mascara, colunas):
    saida = 0
    while mascara:
        bit = mascara & -mascara
        saida ^= colunas[bit.bit_length() - 1]
        mascara ^= bit
    return saida


def comutador(a: int, b: int) -> int:
    return ((((a & 3) & (b >> 2)) ^ ((b & 3) & (a >> 2))).bit_count()) & 1


# Cada linha indica os quatro Paulis de saída para entradas unitárias.
_IDENTIDADE = (1, 2, 4, 8)
_GERADORES = {
    ("h", 0): (4, 2, 1, 8),
    ("h", 1): (1, 8, 4, 2),
    ("s", 0): (5, 2, 4, 8),
    ("s", 1): (1, 10, 4, 8),
    ("cx", 0): (3, 2, 4, 12),
    ("cx", 1): (1, 3, 12, 8),
}


@lru_cache(maxsize=1)
def mapas():
    """Enumera 720 ações distintas. Cada caminho é uma testemunha em portas."""
    fila = deque([_IDENTIDADE])
    historico = {_IDENTIDADE: ()}
    while fila:
        atual = fila.popleft()
        for porta, transformacao in _GERADORES.items():
            proximo = tuple(combinar(coluna, transformacao) for coluna in atual)
            if proximo not in historico:
                historico[proximo] = historico[atual] + (porta,)
                fila.append(proximo)
    return tuple(historico.items())


@lru_cache(maxsize=1)
def aplicadores():
    """Transpõe as colunas do mapa para selecionar XORs de colunas da tabela."""
    return tuple(itemgetter(*indices_das_saidas(mapa)) for mapa, _ in mapas())


def indices_das_saidas(mapa):
    return tuple(sum(((col >> i) & 1) << j for j, col in enumerate(mapa))
                 for i in range(4))
