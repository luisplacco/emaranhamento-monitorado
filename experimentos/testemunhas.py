"""Procura trajetórias de mesmo calendário de medidas e entropias diferentes."""

import argparse
import json
from pathlib import Path
from random import Random

from monitorado.circuito import Circuito, semente_de
from monitorado.corte import corte_minimo


def estudar(n, profundidade, p, geometria, candidatos, *, mestre=20261215):
    cortes_por_camada = []
    referencia = None
    menor = maior = None
    sementes_portas = []
    for indice in range(candidatos):
        semente = semente_de(mestre, "testemunha", geometria, indice)
        circuito = Circuito(n, semente)
        circuito.medidas = Random(semente_de(mestre, "calendario", geometria))
        medidas, entropias = [], []
        for _ in range(profundidade):
            medidas.append(circuito.passo(p))
            entropias.append(circuito.metricas().meia_cadeia)
        if referencia is None:
            referencia = medidas
        if medidas != referencia:
            raise RuntimeError("As geometrias comparadas divergiram.")
        resultado = {"indice": indice, "entropias": entropias, "semente": str(semente)}
        sementes_portas.append(entropias[-1])
        if menor is None or entropias[-1] < menor["entropias"][-1]:
            menor = resultado
        if maior is None or entropias[-1] > maior["entropias"][-1]:
            maior = resultado
    metade = range(n // 2)
    for camada in range(profundidade):
        cortes_por_camada.append(corte_minimo(n, referencia[:camada + 1], metade).capacidade)
    corte = corte_minimo(n, referencia, metade)
    return {
        "n": n, "profundidade": profundidade, "p_ppm": p, "geometria": geometria,
        "candidatos": candidatos, "mestre": mestre,
        "medidas": referencia, "corte_por_camada": cortes_por_camada, "fios_do_corte_final": corte.fios,
        "menor": menor, "maior": maior, "entropias_finais": sementes_portas,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--saida", type=Path, default=Path("dados/testemunhas.json"))
    args = cli.parse_args()
    casos = [estudar(24, 64, p, i, 96) for i, p in enumerate((70_000, 160_000, 350_000))]
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(casos, ensure_ascii=False, separators=(",", ":")) + "\n",
                          encoding="utf8", newline="\n")
    for caso in casos:
        print(caso["p_ppm"], min(caso["entropias_finais"]), max(caso["entropias_finais"]),
              caso["corte_por_camada"][-1])


if __name__ == "__main__":
    main()
