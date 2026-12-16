from pathlib import Path
import unittest

from monitorado.circuito import Circuito
from monitorado.nativo import BIBLIOTECA, EvolucaoNativa
from experimentos.varrer_16n import simular


@unittest.skipUnless(Path(BIBLIOTECA).is_file(), "Compile com python -m monitorado.nativo")
class MotorNativo(unittest.TestCase):
    def test_reproduz_colunas_em_anéis_de_larguras_diferentes(self):
        for n in (4, 60, 64, 68, 128, 192, 256, 512, 516, 1024, 1028, 2048):
            for semente in (31813, 201612):
                with self.subTest(n=n, semente=semente):
                    python = Circuito(n, semente)
                    nativo = EvolucaoNativa(n, semente)
                    for camadas, taxa in ((3, 0), (9, 160_000), (5, 1_000_000), (11, 178_000)):
                        for _ in range(camadas):
                            python.passo(taxa)
                        nativo.avancar(camadas, taxa)
                        comparacao = [v for par in zip(python.tabela.x, python.tabela.z, strict=True) for v in par]
                        self.assertEqual(nativo.colunas(), comparacao)
                        self.assertEqual(nativo.totais, (python.total_medidas, python.total_aleatorias))
                        self.assertEqual(nativo.metricas(), python.metricas())
                        if n >= 1024:
                            esperados = [rng.getstate()[1] for rng in (python.portas, python.medidas)]
                            self.assertEqual([tuple(rng) for rng in nativo._estados_rng], esperados)

    def test_leituras_completas_em_tres_marcos(self):
        tarefa = (16, 32, 160_000, 5)
        self.assertEqual(simular((*tarefa, None)), simular((*tarefa, str(BIBLIOTECA))))
