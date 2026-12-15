import unittest

import numpy as np

from experimentos.analisar import cruzamentos, estatisticas


class Inferencia(unittest.TestCase):
    def test_bootstrap_preserva_as_diferencas_pareadas(self):
        condicao = np.array([[0, -1, 1, 1], [3, -5, 4, -3], [5, -7, 6, -5]])
        dados, _ = estatisticas(condicao, np.random.default_rng(123), 1000)
        self.assertEqual(dados["deriva_s"], [1.0, 1.0, 1.0])
        self.assertEqual(dados["deriva_i3"], [2.0, 2.0, 2.0])

    def test_cortes_de_curvas_preservam_raizes_multiplas_e_empates(self):
        self.assertEqual(cruzamentos([0., 1., 2.], [-1, 1, -1]), [0.5, 1.5])
        self.assertEqual(cruzamentos([0., 1., 2.], [1, 0, 1]), [1.0])
        self.assertIsNone(cruzamentos([0., 1.], [0, 0]))
