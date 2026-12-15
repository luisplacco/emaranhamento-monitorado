import sqlite3
import unittest

from experimentos.varrer import executar, gravar, iniciar, ler
from monitorado.circuito import Circuito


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

    def test_prescrever_as_medidas_reproduz_as_colunas_da_varredura(self):
        sorteado, prescrito = Circuito(12, 137), Circuito(12, 137)
        for taxa in (0, 150_000, 350_000, 150_000, 1_000_000, 80_000) * 3:
            prescrito.passo_prescrito(sorteado.passo(taxa))
            self.assertEqual(sorteado.tabela.x, prescrito.tabela.x)
            self.assertEqual(sorteado.tabela.z, prescrito.tabela.z)
            self.assertEqual(sorteado.total_medidas, prescrito.total_medidas)
            self.assertEqual(sorteado.total_aleatorias, prescrito.total_aleatorias)
