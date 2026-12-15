"""Gera a figura estática das entropias, da deriva e da memória."""

import argparse
from collections import defaultdict
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np


TAMANHOS = (32, 64, 128, 256)
CORES = ("#185486", "#ab461f", "#21745a", "#7a4c87")
MARCADORES = ("o", "^", "s", "D")


def series_entropia(eixo, grupos, chave, *, dividir_por_n=False):
    for n, cor, marcador in zip(TAMANHOS, CORES, MARCADORES, strict=True):
        valores = sorted(grupos[n], key=lambda linha: linha["p_ppm"])
        if not valores:
            continue
        p = np.array([linha["p_ppm"] for linha in valores]) / 10_000
        y, inf, sup = np.array([linha[chave] for linha in valores]).T
        if dividir_por_n:
            y, inf, sup = y / n, inf / n, sup / n
        eixo.errorbar(p, y, yerr=[y - inf, sup - y], color=cor, marker=marcador,
                      label=f"N = {n}", markersize=3.5, linewidth=1.15, capsize=2)
    eixo.set_xlabel("Probabilidade de medição (%)")


def montar(resumo):
    grupos = defaultdict(list)
    for c in resumo["condicoes"]:
        if c["grupo"] == "principal":
            grupos[c["n"]].append(c)
    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(8.2, 6), layout="constrained")
    for eixo in (a, b, c, d):
        eixo.spines[["top", "right"]].set_visible(False)
        eixo.grid(axis="y", color="#d9d9d9", linewidth=.55)
        eixo.set_axisbelow(True)
    fig.suptitle("Emaranhamento monitorado" + (" (prévia)" if resumo["parcial"] else ""))

    series_entropia(a, grupos, "s", dividir_por_n=True)
    a.set_title("A. Entropia de meia cadeia em 4N", loc="left", fontsize=10)
    a.set_ylabel("S(AB) / N (bits por qubit)")
    a.legend(frameon=False, fontsize=8, ncols=2)

    series_entropia(b, grupos, "i3")
    b.set_title("B. Região de cruzamento em 4N", loc="left", fontsize=10)
    b.set_ylabel("Informação mútua tripartida (bits)")
    b.set_xlim(13.7, 20.4)
    valores = [limite for n in TAMANHOS for item in grupos[n] if 140000 <= item["p_ppm"] <= 200000
               for limite in item["i3"][1:]]
    if valores:
        b.set_ylim(min(valores) - .25, max(0, max(valores)) + .25)

    series_entropia(c, grupos, "deriva_s")
    c.set_title("C. Mudança dentro da mesma trajetória", loc="left", fontsize=10)
    c.set_ylabel("S(AB) em 4N menos 2N (bits)")
    c.axhline(0, color="#555", linewidth=.8)

    memoria = {r["p_ppm"]: r for r in resumo["referencia"] if r["n"] == 256}
    for p, cor, estilo in zip((80_000, 160_000, 240_000), CORES[:3], ("-", "--", "-."), strict=True):
        if p not in memoria:
            continue
        d.step(np.arange(17) / 4, memoria[p]["sobrevivencia"], where="post", color=cor, linestyle=estilo,
               label=f"{p / 10000:g}%")
    d.set_title("D. Referência externa em N = 256", loc="left", fontsize=10)
    d.set_xlabel("Camadas monitoradas / N (leitura a cada N/4)")
    d.set_ylabel("Trajetórias ainda emaranhadas")
    d.set_ylim(-.025, 1.025)
    d.yaxis.set_major_formatter(PercentFormatter(xmax=1))
    if memoria:
        d.legend(frameon=False, fontsize=8)
    return fig


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--entrada", type=Path, default=Path("dados/resumo.json"))
    cli.add_argument("--saida", type=Path, default=Path("dados/figura.pdf"))
    args = cli.parse_args()
    resumo = json.loads(args.entrada.read_text(encoding="utf8"))
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    plt.rcParams["pdf.fonttype"] = 42
    fig = montar(resumo)
    metadados = {"Title": "Emaranhamento monitorado", "CreationDate": None, "ModDate": None}
    fig.savefig(args.saida, dpi=180, metadata=metadados if args.saida.suffix.lower() == ".pdf" else None)
    plt.close(fig)


if __name__ == "__main__":
    main()
