import unittest

from experimentos.referencia import simular
from monitorado.circuito import Circuito


class Purificacao(unittest.TestCase):
    def test_extremos_distinguem_evento_e_censura(self):
        self.assertEqual(simular(8, 0, 0)[3:], (32, 1, 32))
        self.assertEqual(simular(8, 1_000_000, 0)[3:], (1, 0, 32))

    def test_uma_vez_pura_referencia_permanece_pura(self):
        a = Circuito(16, 233, referencia=True)
        a.passo(1_000_000)
        for _ in range(40):
            a.passo(130_000)
            self.assertEqual(a.bit_referencia(), 0)
