"""Capacidade do corte de rede de tensores condicionado às medidas."""

from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Corte:
    capacidade: int
    fios: tuple[tuple[int, int], ...]


def _ligar(grafo, a, b):
    grafo[a][b] = grafo[a].get(b, 0) + 1
    grafo[b][a] = grafo[b].get(a, 0) + 1


def _fluxo(grafo, fonte, sorvedouro):
    total = 0
    while True:
        pai = {fonte: fonte}
        fila = deque([fonte])
        while fila and sorvedouro not in pai:
            origem = fila.popleft()
            for destino, capacidade in grafo[origem].items():
                if capacidade and destino not in pai:
                    pai[destino] = origem
                    fila.append(destino)
        if sorvedouro not in pai:
            return total, pai
        u = sorvedouro
        while u != fonte:
            v = pai[u]
            grafo[v][u] -= 1
            grafo[u][v] += 1
            u = v
        total += 1


def corte_minimo(n: int, medidas: list[int], regiao) -> Corte:
    """Um fio (t,q) é a saída do qubit q depois da camada t, começando em 0."""
    if n < 4 or n % 2:
        raise ValueError("Use um anel par com ao menos quatro qubits.")
    a = set(regiao)
    if any(q < 0 or q >= n for q in a):
        raise ValueError("Região fora do anel.")
    if not medidas or not a or len(a) == n:
        return Corte(0, ())
    if any(m < 0 or m >= 1 << n for m in medidas):
        raise ValueError("Máscara de medidas inválida.")

    metade = n // 2
    fonte = len(medidas) * metade
    sorvedouro = fonte + 1
    grafo = [{} for _ in range(sorvedouro + 1)]
    fios = []
    anteriores = [-1] * n
    for t, medidas_t in enumerate(medidas):
        for indice, q in enumerate(range(t & 1, n, 2)):
            porta = t * metade + indice
            for i in (q, (q + 1) % n):
                if t and not medidas[t - 1] & (1 << i):
                    de = anteriores[i]
                    _ligar(grafo, de, porta)
                    fios.append((de, porta, t - 1, i))
                anteriores[i] = porta
    for q, de in enumerate(anteriores):
        if not medidas_t & (1 << q):
            destino = fonte if q in a else sorvedouro
            _ligar(grafo, de, destino)
            fios.append((de, destino, len(medidas) - 1, q))

    capacidade, lado = _fluxo(grafo, fonte, sorvedouro)
    cortados = tuple((t, q) for u, v, t, q in fios if (u in lado) != (v in lado))
    if capacidade != len(cortados):
        raise RuntimeError("Capacidade e testemunha do corte divergiram.")
    return Corte(capacidade, cortados)
