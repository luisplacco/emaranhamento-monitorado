"""Analisa a coleta em 8N, 16N e 32N e confere os prefixos publicados."""

import argparse
import json
from pathlib import Path

from experimentos.analisar_16n import analisar, ler_csv
from experimentos.varrer_16n import MARCOS as MARCOS_16N, ler_plano
from experimentos.varrer_32n import MARCOS


PLANO = Path("experimentos/plano_32n.json")


def conferir_prefixos(dados, anterior, marcos=MARCOS):
    chaves = dados.keys() & anterior.keys()
    for chave in sorted(chaves):
        if dados[chave][:2] != anterior[chave][1:]:
            raise ValueError(f"Observação histórica incompatível em {chave}.")
    return {"trajetorias": len(chaves), **{f"{m}n": len(chaves) for m in marcos[:2]}}


def main(marcos=MARCOS, marcos_anteriores=MARCOS_16N):
    sufixo = f"{marcos[-1]}n"
    anterior_sufixo = f"{marcos_anteriores[-1]}n"
    cli = argparse.ArgumentParser(description=f"Analisa os cruzamentos até {sufixo.upper()}.")
    cli.add_argument("--entrada", type=Path, default=Path(f"dados/trajetorias-{sufixo}.csv"))
    cli.add_argument("--anterior", type=Path, default=Path(f"dados/trajetorias-{anterior_sufixo}.csv"))
    cli.add_argument("--plano", type=Path, default=Path(f"experimentos/plano_{sufixo}.json"))
    cli.add_argument("--saida", type=Path, default=Path(f"dados/resumo-{sufixo}.json"))
    args = cli.parse_args()
    plano = ler_plano(args.plano, marcos)
    dados = ler_csv(args.entrada, plano, marcos)
    plano_anterior = ler_plano(Path(f"experimentos/plano_{anterior_sufixo}.json"), marcos_anteriores)
    anterior = ler_csv(args.anterior, plano_anterior, marcos_anteriores)
    prefixos = conferir_prefixos(dados, anterior, marcos)
    resumo = analisar(dados, plano, marcos)
    resumo["prefixos_auditados"] = prefixos
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(resumo, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n",
                          encoding="utf8", newline="\n")
    print(f"{len(dados)} trajetórias. {prefixos['trajetorias']} prefixos conferidos em {marcos[0]}N e {marcos[1]}N.")


if __name__ == "__main__":
    main()
