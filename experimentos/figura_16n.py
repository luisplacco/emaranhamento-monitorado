"""Desenha as diferenças de I₃ nos três tempos de observação."""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def montar(resumo):
    pares = resumo["pares"]
    fig, eixos = plt.subplots(1, len(pares), figsize=(max(5.5, 4.4 * len(pares)), 3.8),
                              layout="constrained", squeeze=False)
    tempos = list(pares[0]["tempos"])
    estilos = (("#185486", "o", "-"), ("#ab461f", "s", "--"), ("#21745a", "^", "-."))
    v0, v1 = (p / 10_000 for p in resumo["vizinhanca_ppm"])
    for ax, par in zip(eixos[0], pares, strict=True):
        menor, maior = par["tamanhos"]
        ax.axvspan(v0, v1, color="#eeeeee", zorder=0)
        ax.axhline(0, color="#555555", linewidth=.85)
        for tempo, (cor, ponto, linha) in zip(tempos, estilos, strict=True):
            itens = par["tempos"][tempo]["diferencas_i3"]
            xs = [d["p_ppm"] / 10_000 for d in itens]
            ys = [d["media"] for d in itens]
            inf, sup = zip(*(d["ic95"] for d in itens), strict=True)
            ax.vlines(xs, inf, sup, color=cor, linewidth=1.1)
            ax.plot(xs, ys, color=cor, marker=ponto, linestyle=linha,
                    linewidth=1.25, markersize=4, label=tempo.upper())
        ax.set_title(f"N = {menor} e {maior}")
        ax.set_xlabel("Probabilidade de medição (%)")
        ax.set_ylabel(f"I₃({menor}) menos I₃({maior}) (bits)")
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False)
    fig.suptitle("Cruzamento de informação mútua tripartida até " + tempos[-1].upper())
    return fig


def main(profundidade=16):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--entrada", type=Path, default=Path(f"dados/resumo-{profundidade}n.json"))
    cli.add_argument("--saida", type=Path, default=Path(f"dados/figura-{profundidade}n.pdf"))
    args = cli.parse_args()
    resumo = json.loads(args.entrada.read_text(encoding="utf8"))
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    plt.rcParams["pdf.fonttype"] = 42
    fig = montar(resumo)
    metadata = ({"Title": f"Emaranhamento monitorado até {profundidade}N", "CreationDate": None, "ModDate": None}
                if args.saida.suffix == ".pdf" else None)
    fig.savefig(args.saida, dpi=180, metadata=metadata)
    plt.close(fig)


if __name__ == "__main__":
    main()
