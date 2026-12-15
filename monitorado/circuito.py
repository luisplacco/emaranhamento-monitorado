"""Trajetórias em anel com pares alternados e medidas locais."""

from dataclasses import dataclass
from hashlib import blake2b
from random import Random

from .tabela import Tabela


def semente_de(semente, *chaves):
    texto = "|".join(map(str, (semente, *chaves)))
    return int.from_bytes(blake2b(texto.encode("ascii"), digest_size=16).digest(), "little")


@dataclass(frozen=True)
class Metricas:
    meia_cadeia: int
    i3: int


class Circuito:
    def __init__(self, n: int, semente: int, *, referencia: bool = False):
        if n < 4 or n % 4:
            raise ValueError("Use tamanho múltiplo de quatro, a partir de quatro.")
        self.n = n
        self.referencia = referencia
        self.tabela = Tabela(n + int(referencia))
        self.portas = Random(semente_de(semente, "portas"))
        self.medidas = Random(semente_de(semente, "medidas"))
        self.rodada = 0
        self.total_medidas = 0
        self.total_aleatorias = 0
        self.pares = tuple(tuple((a, (a + 1) % n) for a in range(p, n, 2)) for p in (0, 1))
        l = n // 4
        a, b, c, d = tuple(tuple(range(i * l, (i + 1) * l)) for i in range(4))
        self.regioes = (a, b, c, d, a + b, a + c, b + c)
        if referencia:
            self.tabela.h(n)
            self.tabela.cx(n, 0)

    def passo(self, p_ppm: int) -> int:
        """Aplica uma camada e devolve a máscara dos locais medidos."""
        if not 0 <= p_ppm <= 1_000_000:
            raise ValueError("A taxa em ppm deve estar entre 0 e 1.000.000.")
        mascara = 0
        if p_ppm:
            p = p_ppm / 1_000_000
            random = self.medidas.random
            for q in range(self.n):
                if random() < p:
                    mascara |= 1 << q
        self.passo_prescrito(mascara)
        return mascara

    def passo_prescrito(self, mascara: int) -> None:
        """Aplica as portas sorteadas e mede os qubits marcados, em ordem."""
        if not 0 <= mascara < (1 << self.n):
            raise ValueError("A máscara de medidas contém um qubit fora do anel.")
        for a, b in self.pares[self.rodada & 1]:
            self.tabela.porta(a, b, self.portas.randrange(720))
        self.rodada += 1
        self.total_medidas += mascara.bit_count()
        while mascara:
            bit = mascara & -mascara
            self.total_aleatorias += self.tabela.medir(bit.bit_length() - 1)
            mascara ^= bit

    def metricas(self) -> Metricas:
        if self.referencia:
            raise ValueError("Use I3 nas trajetórias em que o próprio anel está puro.")
        a, b, c, d, ab, ac, bc = (self.tabela._entropia(ids) for ids in self.regioes)
        return Metricas(ab, a + b + c + d - ab - ac - bc)

    def bit_referencia(self) -> int:
        if not self.referencia:
            raise ValueError("Esta trajetória não recebeu um qubit de referência.")
        return self.tabela._entropia((self.n,))
