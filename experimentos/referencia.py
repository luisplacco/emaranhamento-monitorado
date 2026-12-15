"""Mede por quanto tempo um bit de emaranhamento com uma referência sobrevive."""

import argparse
from contextlib import closing
from csv import writer
from pathlib import Path
import sqlite3

from monitorado.circuito import Circuito, semente_de


SEMENTE = 20261215
TAMANHOS = ((16, 160), (32, 144), (64, 112), (128, 96), (256, 64))
TAXAS = (80_000, 140_000, 160_000, 180_000, 240_000, 350_000)
COLUNAS = ["n", "p_ppm", "trajetoria", "primeira_purificacao", "censurada", "limite"]


def simular(n, p, indice):
    circuito = Circuito(n, semente_de(SEMENTE, "purificacao-v1", n, p, indice), referencia=True)
    for _ in range(2 * n):
        circuito.passo(0)
    limite = 4 * n
    for t in range(1, limite + 1):
        circuito.passo(p)
        if circuito.bit_referencia() == 0:
            return n, p, indice, t, 0, limite
    return n, p, indice, limite, 1, limite


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--db", type=Path, default=Path("work/referencia-v1.sqlite"))
    cli.add_argument("--csv", type=Path, default=Path("work/referencia.csv"))
    cli.add_argument("--somente-exportar", action="store_true")
    args = cli.parse_args()
    args.db.parent.mkdir(parents=True, exist_ok=True)
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    # O arquivo e a tabela são específicos da versão deste experimento.
    with closing(sqlite3.connect(args.db)) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS referencia_v1 (
              n INTEGER, p INTEGER, idx INTEGER, t INTEGER, censurada INTEGER, limite INTEGER,
              PRIMARY KEY (n,p,idx)
            )
        """)
        for n, repeticoes in TAMANHOS:
            for p in TAXAS:
                prontos = {r[0] for r in db.execute(
                    "SELECT idx FROM referencia_v1 WHERE n=? AND p=?", (n, p)
                )}
                if prontos.issuperset(range(repeticoes)) or args.somente_exportar:
                    continue
                for i in range(repeticoes):
                    if i not in prontos:
                        linha = simular(n, p, i)
                        with db:
                            db.execute("INSERT OR IGNORE INTO referencia_v1 VALUES (?,?,?,?,?,?)", linha)
                print(f"n={n} p={p/1e6:g}: {repeticoes} trajetórias", flush=True)
        resultados = {
            tuple(row[:3]): row for row in db.execute("SELECT * FROM referencia_v1")
        }
    temporario = args.csv.with_suffix(args.csv.suffix + ".tmp")
    with temporario.open("w", encoding="utf8", newline="") as f:
        tab = writer(f, lineterminator="\n")
        tab.writerow(COLUNAS)
        for n, repeticoes in TAMANHOS:
            for p in TAXAS:
                for i in range(repeticoes):
                    chave = n, p, i
                    if chave in resultados:
                        tab.writerow(resultados[chave])
    temporario.replace(args.csv)


if __name__ == "__main__":
    main()
