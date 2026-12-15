import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from experimentos.analisar import cruzamentos, estatisticas, resumir_referencia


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

    def test_sobrevivencia_distingue_evento_final_de_censura(self):
        with TemporaryDirectory() as pasta:
            entrada = Path(pasta) / "referencia.csv"
            cabecalho = "n,p_ppm,trajetoria,primeira_purificacao,censurada,limite\n"
            dados = "16,80000,0,64,0,64\n16,80000,1,64,1,64\n"
            entrada.write_text(cabecalho + dados, encoding="utf8")
            resumo = resumir_referencia(entrada, parcial=True)[0]
            self.assertEqual(resumo["sobrevivencia"], [1.0] * 16 + [0.5])
            self.assertEqual(resumo["tempo_restrito_por_n"], 4.0)
            with self.assertRaisesRegex(ValueError, "não está completo"):
                resumir_referencia(entrada)
            entrada.write_text(cabecalho + dados + dados, encoding="utf8")
            with self.assertRaisesRegex(ValueError, "inconsistente"):
                resumir_referencia(entrada, parcial=True)
