"""Retira medidas individuais de um calendário e compara pares de trajetórias."""

import argparse
from collections import Counter
import json
from pathlib import Path

from monitorado.circuito import Circuito, semente_de
from monitorado.corte import corte_minimo


def reproduzir(n, calendario, semente, retirar=None):
    circuito = Circuito(n, semente)
    for camada, mascara in enumerate(calendario):
        if retirar is not None and camada == retirar[0]:
            mascara &= ~(1 << retirar[1])
        circuito.passo_prescrito(mascara)
    return circuito.tabela.entropia(range(n // 2))


def ensaiar(caso):
    n = caso["n"]
    calendario = caso["medidas"]
    mestre = caso["mestre"]
    geometria = caso["geometria"]
    sementes = [semente_de(mestre, "retirar-medida-v1", geometria, i) for i in range(16)]
    originais = [reproduzir(n, calendario, s) for s in sementes]
    metade = range(n // 2)
    capacidade = corte_minimo(n, calendario, metade).capacidade
    intervencoes = []
    for camada, mascara in enumerate(calendario[:-1]):
        for qubit in range(n):
            if not mascara & (1 << qubit):
                continue
            editado = calendario.copy()
            editado[camada] ^= 1 << qubit
            teto = corte_minimo(n, editado, metade).capacidade
            if teto < capacidade:
                raise RuntimeError("Restaurar um fio reduziu a capacidade.")
            novos = [reproduzir(n, calendario, s, (camada, qubit)) for s in sementes]
            if max(originais) > capacidade or max(novos) > teto:
                raise RuntimeError("Uma trajetória excedeu sua cota geométrica.")
            deltas = [novo - antes for novo, antes in zip(novos, originais, strict=True)]
            if any(abs(delta) > 1 for delta in deltas):
                raise RuntimeError("Uma remoção alterou a entropia em mais de um bit.")
            intervencoes.append({"camada": camada + 1, "qubit": qubit, "cota": teto, "deltas_s": deltas})
    contagens = Counter(delta for item in intervencoes for delta in item["deltas_s"])
    return {"n": n, "profundidade": len(calendario), "geometria": geometria,
            "sementes_portas": list(map(str, sementes)), "s_original": originais, "cota_original": capacidade,
            "intervencoes": intervencoes, "contagens": dict(sorted(contagens.items()))}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--testemunhas", type=Path, default=Path("dados/testemunhas.json"))
    cli.add_argument("--saida", type=Path, default=Path("dados/intervencoes.json"))
    args = cli.parse_args()
    casos = json.loads(args.testemunhas.read_text(encoding="utf8"))
    caso = next(c for c in casos if c["n"] == 24 and c["p_ppm"] == 160_000)
    resultado = ensaiar(caso)
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(resultado, ensure_ascii=False, separators=(",", ":")) + "\n",
                          encoding="utf8", newline="\n")
    print(resultado["contagens"])


if __name__ == "__main__":
    main()
