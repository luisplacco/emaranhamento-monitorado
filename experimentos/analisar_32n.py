"""Analisa a coleta em 8N, 16N e 32N e confere os prefixos publicados."""

import argparse
import json
from pathlib import Path

from experimentos.analisar_16n import analisar, ler_csv
from experimentos.varrer_16n import PLANO as PLANO_16N, ler_plano
from experimentos.varrer_32n import MARCOS


PLANO = Path("experimentos/plano_32n.json")


def conferir_prefixos(dados, anterior):
    chaves = dados.keys() & anterior.keys()
    for chave in sorted(chaves):
        if dados[chave][:2] != anterior[chave][1:]:
            raise ValueError(f"Observação histórica incompatível em {chave}.")
    return {"trajetorias": len(chaves), "8n": len(chaves), "16n": len(chaves)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--entrada", type=Path, default=Path("dados/trajetorias-32n.csv"))
    cli.add_argument("--anterior", type=Path, default=Path("dados/trajetorias-16n.csv"))
    cli.add_argument("--plano", type=Path, default=PLANO)
    cli.add_argument("--saida", type=Path, default=Path("dados/resumo-32n.json"))
    args = cli.parse_args()
    plano = ler_plano(args.plano, MARCOS)
    dados = ler_csv(args.entrada, plano, MARCOS)
    anterior = ler_csv(args.anterior, ler_plano(PLANO_16N))
    prefixos = conferir_prefixos(dados, anterior)
    resumo = analisar(dados, plano, MARCOS)
    resumo["prefixos_auditados"] = prefixos
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(resumo, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n",
                          encoding="utf8", newline="\n")
    print(f"{len(dados)} trajetórias. {prefixos['8n']} prefixos conferidos em cada um de 8N e 16N.")


if __name__ == "__main__":
    main()
