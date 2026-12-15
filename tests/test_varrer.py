import sqlite3
import unittest

from experimentos.varrer import executar, gravar, iniciar, ler


class Retomada(unittest.TestCase):
    def test_mesma_trajetoria_e_mesma_medida(self):
        chave = (21, "principal", 16, 130_000, 2)
        self.assertEqual(executar(chave), executar(chave))

    def test_lote_repetido_nao_duplica_resultados(self):
        plano = {"semente": 87}
        dados = executar((87, "principal", 16, 230_000, 1))
        with sqlite3.connect(":memory:") as db:
            iniciar(db)
            gravar(db, plano, [dados, dados])
            guardadas = ler(db, plano)
            self.assertEqual(len(guardadas), 1)
            self.assertEqual(guardadas[dados[:4]], dados)
