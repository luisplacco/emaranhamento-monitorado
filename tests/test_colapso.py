import unittest

import numpy as np

from experimentos.colapso import ajustar, desenho


class Colapso(unittest.TestCase):
    def test_recupera_parametros_de_uma_curva_cubica_sintetica(self):
        n = np.repeat([32, 64, 128, 256], 5)
        p = np.tile([.14, .15, .16, .17, .18], 4)
        centro, nu = .1595, 1.3
        coef = [-.42, .55, -.18, .035]
        dados = desenho(n, p, centro, nu, False) @ coef
        pontos = np.column_stack([n, p, dados, np.full(len(n), .1)])
        ajuste = ajustar(pontos)
        self.assertAlmostEqual(ajuste["p_estrela"], centro)
        self.assertAlmostEqual(ajuste["nu"], nu)
        self.assertLess(ajuste["rms_padronizado"], 1e-10)
