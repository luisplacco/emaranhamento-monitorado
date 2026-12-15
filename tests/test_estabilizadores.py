from itertools import product
import unittest

from monitorado.clifford import combinar, comutador, mapas
from monitorado.tabela import Tabela, posto


class GrupoClifford(unittest.TestCase):
    def test_720_mapas_bijetivos_e_simpleticos(self):
        grupo = mapas()
        self.assertEqual(len(grupo), 720)
        for mapa, _ in grupo:
            self.assertEqual(len({combinar(p, mapa) for p in range(16)}), 16)
            for a, b in product((1, 2, 4, 8), repeat=2):
                self.assertEqual(comutador(a, b), comutador(combinar(a, mapa), combinar(b, mapa)))

    def test_tabela_aplica_os_mapas_nas_quatro_colunas(self):
        for i, (mapa, _) in enumerate(mapas()):
            tabela = Tabela(2)
            tabela.x[:], tabela.z[:] = [1, 2], [4, 8]
            tabela.porta(0, 1, i)
            esperados = tuple(sum(((col >> j) & 1) << k for k, col in enumerate(mapa))
                               for j in range(4))
            self.assertEqual(tuple(tabela.x + tabela.z), esperados)


class Entropias(unittest.TestCase):
    def test_posto_binario(self):
        self.assertEqual(posto([4, 3, 7, 0, 3]), 2)

    def test_medida_de_um_par_de_bell(self):
        tabela = Tabela(2)
        tabela.h(0)
        tabela.cx(0, 1)
        self.assertEqual([tabela.entropia(r) for r in [(0,), (1,), (0, 1)]], [1, 1, 0])
        self.assertTrue(tabela.medir(1))
        self.assertFalse(tabela.medir(0))
        self.assertEqual(tabela.entropia([0]), 0)
