"""Tabela estabilizadora sem fases, com um inteiro por coluna do quadro."""

from collections.abc import Iterable

from .clifford import aplicadores


def posto(vetores: Iterable[int]) -> int:
    base = {}
    for valor in vetores:
        while valor:
            pivo = valor.bit_length()
            anterior = base.get(pivo)
            if anterior is None:
                base[pivo] = valor
                break
            valor ^= anterior
    return len(base)


class Tabela:
    """O bit j em cada coluna representa o gerador estabilizador j."""

    def __init__(self, n: int):
        if n < 1:
            raise ValueError("Informe pelo menos um qubit.")
        self.x = [0] * n
        self.z = [1 << j for j in range(n)]
        self._portas = aplicadores()

    def h(self, q: int) -> None:
        self.x[q], self.z[q] = self.z[q], self.x[q]

    def cx(self, c: int, t: int) -> None:
        self.x[t] ^= self.x[c]
        self.z[c] ^= self.z[t]

    def porta(self, a: int, b: int, mapa: int) -> None:
        x, z = self.x, self.z
        xa, xb, za, zb = x[a], x[b], z[a], z[b]
        xx, zz = xa ^ xb, za ^ zb
        x[a], x[b], z[a], z[b] = self._portas[mapa]((
            0, xa, xb, xx, za, xa ^ za, xb ^ za, xx ^ za,
            zb, xa ^ zb, xb ^ zb, xx ^ zb, zz, xa ^ zz, xb ^ zz, xx ^ zz,
        ))

    def medir(self, q: int) -> bool:
        """Projeta em Z. Devolve se o resultado físico era aleatório."""
        x, z = self.x, self.z
        anti = x[q]
        if anti == 0:
            return False
        pivo = anti & -anti
        for j in range(len(x)):
            if x[j] & pivo:
                x[j] ^= anti
            if z[j] & pivo:
                z[j] ^= anti
        z[q] |= pivo
        return True

    def entropia(self, regiao: Iterable[int]) -> int:
        """Entropia de von Neumann da trajetória pura, em bits."""
        ids = tuple(regiao)
        if len(set(ids)) != len(ids) or any(q < 0 or q >= len(self.x) for q in ids):
            raise ValueError("Selecione qubits válidos, sem repetição.")
        return self._entropia(ids)

    def _entropia(self, ids: tuple[int, ...]) -> int:
        return posto(v for q in ids for v in (self.x[q], self.z[q])) - len(ids)
