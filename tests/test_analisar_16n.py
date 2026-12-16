import unittest

import numpy as np

from experimentos.analisar_16n import analisar, cruzamentos, raiz_unica
from experimentos.analisar_32n import conferir_prefixos


class Inferencia16N(unittest.TestCase):
    def test_conferencia_dos_prefixos_compara_os_mesmos_marcos(self):
        chave = 512, 160_000, 0
        anterior = {chave: [[1, -1, 3, 2], [2, -2, 8, 4], [3, -3, 14, 7]]}
        extensa = {chave: [[2, -2, 8, 4], [3, -3, 14, 7], [4, -4, 20, 8]]}
        self.assertEqual(conferir_prefixos(extensa, anterior), {"trajetorias": 1, "8n": 1, "16n": 1})
        extensa[chave][1][3] += 1
        with self.assertRaisesRegex(ValueError, "incompatível"):
            conferir_prefixos(extensa, anterior)

    def test_cruzamento_direcional_interpolado_e_igualdade_na_borda(self):
        taxas = [150_000, 155_000, 160_000, 165_000, 170_000]
        d = cruzamentos(taxas, [2.0, 1.0, -2.0, -1.0, 0.0])
        self.assertAlmostEqual(raiz_unica(d), 156_666.66666666666)
        self.assertEqual(d["bordas"], [170_000])
        self.assertEqual(cruzamentos(taxas, [2, 1, 0, -1, -2])["descendentes"], [160_000])
        plat = cruzamentos(taxas, [2, 0, 0, -1, -2])
        self.assertEqual(plat["platos"], [[155_000, 160_000]])
        self.assertTrue(np.isnan(raiz_unica(plat)))

    def test_duas_passagens_e_toque_sao_ambiguos(self):
        taxas = [150_000, 155_000, 160_000, 165_000, 170_000]
        for valores in ([1, -1, 1, -1, -1], [2, 0, 2, -1, -1]):
            d = cruzamentos(taxas, valores)
            self.assertTrue(np.isnan(raiz_unica(d)))

    def test_reamostra_a_mesma_trajetoria_nos_tres_tempos(self):
        plano = {"semente": 7, "taxas_ppm": [150_000, 160_000, 170_000], "tamanhos": [128, 256],
                 "janela_cruzamento_ppm": [150_000, 170_000], "vizinhanca_ppm": [155_000, 165_000],
                 "repeticoes": 4, "replicas": 100}
        dados = {}
        for k, p in enumerate(plano["taxas_ppm"]):
            for i in range(4):
                leitura_menor = (2, i - 1 - 4 * k, 0, 0)
                leitura_maior = (2, i - 5, 0, 0)
                dados[128, p, i] = [leitura_menor] * 3
                dados[256, p, i] = [leitura_maior] * 3
        resumo = analisar(dados, plano)
        doc = resumo["pares"][0]["deriva_raiz"]["16n-4n"]
        self.assertEqual(doc["frac_ambas_unicas"], 1.0)
        self.assertEqual(doc["ic95_condicional_ppm"], [0.0, 0.0])
        for item in resumo["condicoes"]:
            self.assertEqual(item["deriva"]["16n-4n"]["i3"]["ic95"], [0.0, 0.0])
