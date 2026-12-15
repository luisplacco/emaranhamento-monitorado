"""Oráculo independente em amplitudes complexas para sistemas pequenos."""

from itertools import combinations
from random import Random
import unittest

import numpy as np

from monitorado.clifford import mapas
from monitorado.circuito import Circuito
from monitorado.tabela import Tabela


class Denso:
    def __init__(self, n):
        self.n = n
        self.psi = np.zeros(1 << n, dtype=complex)
        self.psi[0] = 1
        self.indices = np.arange(len(self.psi))

    def primitiva(self, tipo, a, b):
        baixo = self.indices[(self.indices & (1 << a)) == 0]
        alto = baixo ^ (1 << a)
        if tipo == "h":
            u, v = self.psi[baixo].copy(), self.psi[alto].copy()
            self.psi[baixo] = (u + v) / np.sqrt(2)
            self.psi[alto] = (u - v) / np.sqrt(2)
        elif tipo == "s":
            self.psi[alto] *= 1j
        else:
            permutacao = self.indices ^ (((self.indices >> a) & 1) << b)
            self.psi = self.psi[permutacao]

    def medir(self, q, sorteio):
        setor = (self.indices >> q) & 1
        p = float(np.sum(np.abs(self.psi[setor == 1])**2))
        saida = int(sorteio < p)
        self.psi[setor != saida] = 0
        self.psi /= np.linalg.norm(self.psi)
        return 1e-10 < p < 1 - 1e-10

    def entropia(self, ids):
        # O vetor em ordem C usa o bit menos significativo no último eixo.
        ordem = [self.n - 1 - q for q in ids]
        ordem += [i for i in range(self.n) if i not in ordem]
        estado = self.psi.reshape([2] * self.n).transpose(ordem).reshape(1 << len(ids), -1)
        p = np.linalg.svd(estado, compute_uv=False)**2
        p = p[p > 1e-13]
        return float(-np.sum(p * np.log2(p)))


class VerificacaoDensa(unittest.TestCase):
    def test_entropias_e_aleatoriedade_de_trajetorias(self):
        rng = Random(24617)
        for n, repeticoes in [(4, 14), (6, 12), (8, 6)]:
            regioes = [r for tamanho in (1, n // 2) for r in combinations(range(n), tamanho)]
            for repeticao in range(repeticoes):
                tab, denso = Tabela(n), Denso(n)
                taxa = [0.05, 0.20, 0.55][repeticao % 3]
                for rodada in range(12):
                    for a in range(rodada % 2, n, 2):
                        b = (a + 1) % n
                        indice = rng.randrange(720)
                        tab.porta(a, b, indice)
                        for tipo, local in mapas()[indice][1]:
                            par = (a, b) if local == 0 else (b, a)
                            denso.primitiva(tipo, *par)
                    for q in range(n):
                        if rng.random() < taxa:
                            self.assertEqual(tab.medir(q), denso.medir(q, rng.random()))
                    for r in regioes:
                        self.assertAlmostEqual(tab.entropia(r), denso.entropia(r), places=9)

    def test_limites_da_taxa_e_referencia(self):
        a = Circuito(12, 345)
        b = Circuito(12, 346, referencia=True)
        self.assertEqual(b.bit_referencia(), 1)
        for _ in range(20):
            a.passo(1_000_000)
            self.assertEqual(a.metricas().meia_cadeia, 0)
            self.assertEqual(a.metricas().i3, 0)
            b.passo(0)
            self.assertEqual(b.bit_referencia(), 1)
        b.passo(1_000_000)
        self.assertEqual(b.bit_referencia(), 0)
