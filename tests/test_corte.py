from itertools import product
from random import Random
import unittest

from monitorado.circuito import Circuito
from monitorado.corte import corte_minimo


class Cortes(unittest.TestCase):
    def test_rede_curta_com_corte_exaustivo(self):
        # Camada 0 liga 0–1 e 2–3. Camada 1 liga 1–2 e 3–0.
        entrada, saida = [0, 0, 1, 1], [3, 2, 2, 3]
        for m0, m1 in product(range(16), repeat=2):
            frestas = [(de, para) for q, (de, para) in enumerate(zip(entrada, saida, strict=True))
                       if not m0 & 1 << q]
            frestas += [(porta, 4 + int(q >= 2)) for q, porta in enumerate(saida) if not m1 & 1 << q]
            opcoes = (sum(((lado >> u) ^ (lado >> v)) & 1 for u, v in frestas)
                      for lado in (g | (1 << 4) for g in range(16)))
            self.assertEqual(corte_minimo(4, [m0, m1], (0, 1)).capacidade, min(opcoes))

    def test_corte_e_cota_para_a_entropia_em_circuitos_pequenos(self):
        rng = Random(3295)
        for n in (4, 8, 12):
            for p in (0, 120_000, 280_000, 650_000, 1_000_000):
                a = Circuito(n, rng.getrandbits(64))
                medidas = []
                a_reg = tuple(range(n // 2))
                for _ in range(4 * n):
                    medidas.append(a.passo(p))
                    corte = corte_minimo(n, medidas, a_reg)
                    self.assertLessEqual(a.tabela.entropia(a_reg), corte.capacidade)
                    self.assertLessEqual(corte.capacidade, n // 2)
                    self.assertTrue(all(not medidas[t] & (1 << q) for t, q in corte.fios))

    def test_corte_quando_as_medidas_finais_separam_a_regiao(self):
        self.assertEqual(corte_minimo(4, [0, 0], [0, 1]).capacidade, 2)
        self.assertEqual(corte_minimo(4, [0, 3], [0, 1]).capacidade, 0)
