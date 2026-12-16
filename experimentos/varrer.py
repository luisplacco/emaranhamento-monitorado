"""Amostra trajetórias puras, guarda progresso no SQLite e exporta CSV."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
from csv import writer
from itertools import islice
import json
from pathlib import Path
import sqlite3

from monitorado.circuito import Circuito, semente_de


PROGRAMA = "v1-anel-clifford"
COLUNAS = ["grupo", "n", "p_ppm", "trajetoria", "s_2n", "i3_2n", "s_4n", "i3_4n", "medidas", "aleatorias"]
COLUNA_SQL = "grupo,n,p,idx,s2,i32,s4,i34,medidas,aleatorias"


def condicoes(plano, grupo):
    config = plano if grupo == "principal" else plano[grupo]
    return [(grupo, n, p, i) for n, repeticoes in config["tamanhos"]
            for p in config["taxas_ppm"] for i in range(repeticoes)]


def executar(tarefa):
    semente, grupo, n, p, i = tarefa
    circuito = Circuito(n, semente_de(semente, PROGRAMA, n, p, i))
    passo = circuito.passo
    for _ in range(2 * n):
        passo(p)
    meio = circuito.metricas()
    for _ in range(2 * n):
        passo(p)
    fim = circuito.metricas()
    return (grupo, n, p, i, meio.meia_cadeia, meio.i3, fim.meia_cadeia, fim.i3,
            circuito.total_medidas, circuito.total_aleatorias)


def iniciar(db):
    db.execute("""
        CREATE TABLE IF NOT EXISTS amostras (
            protocolo TEXT, semente INTEGER, grupo TEXT, n INTEGER, p INTEGER, idx INTEGER,
            s2 INTEGER, i32 INTEGER, s4 INTEGER, i34 INTEGER, medidas INTEGER, aleatorias INTEGER,
            PRIMARY KEY (protocolo,semente,grupo,n,p,idx)
        )
    """)


def ler(db, plano):
    return {
        tuple(linha[:4]): linha
        for linha in db.execute(
            f"SELECT {COLUNA_SQL} FROM amostras WHERE protocolo=? AND semente=?",
            (PROGRAMA, plano["semente"]),
        )
    }


def gravar(db, plano, linhas):
    with db:
        db.executemany(
            "INSERT OR IGNORE INTO amostras VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            ((PROGRAMA, plano["semente"], *r) for r in linhas),
        )


def rodar(db, plano, faltam, processos):
    tarefas = ((plano["semente"], *chave) for chave in faltam)
    finalizados = 0
    with ProcessPoolExecutor(max_workers=processos) as pool:
        while bloco := list(islice(tarefas, 32)):
            linhas = list(pool.map(executar, bloco, chunksize=2))
            gravar(db, plano, linhas)
            finalizados += len(linhas)
            _, n, p, *_ = linhas[-1]
            print(f"{finalizados}/{len(faltam)} novas trajetórias · n={n} p={p/1e6:g}", flush=True)


def exportar(destino, chaves, exportaveis, *, colunas=COLUNAS):
    temporario = destino.with_suffix(destino.suffix + ".tmp")
    with temporario.open("w", encoding="utf8", newline="") as f:
        tab = writer(f, lineterminator="\n")
        tab.writerow(colunas)
        tab.writerows(exportaveis[c] for c in chaves if c in exportaveis)
    temporario.replace(destino)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--plano", type=Path, default=Path("experimentos/plano.json"))
    cli.add_argument("--db", type=Path, default=Path("work/emaranhamento.sqlite"))
    cli.add_argument("--csv", type=Path, default=Path("work/trajetorias.csv"))
    cli.add_argument("--grupos", nargs="+", choices=["controle", "principal", "grande"],
                     default=["controle", "principal", "grande"])
    cli.add_argument("--processos", type=int, default=2)
    modos = cli.add_mutually_exclusive_group()
    modos.add_argument("--estado", action="store_true")
    modos.add_argument("--somente-exportar", action="store_true")
    args = cli.parse_args()
    if args.processos < 1 or len(set(args.grupos)) != len(args.grupos):
        cli.error("Use ao menos um processo e grupos sem repetição.")
    plano = json.loads(args.plano.read_text(encoding="utf8"))
    chaves = [c for grupo in args.grupos for c in condicoes(plano, grupo)]
    args.db.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(args.db)) as db:
        iniciar(db)
        existentes = ler(db, plano)
        faltam = [c for c in chaves if c not in existentes]
        if args.estado:
            print(json.dumps({"concluidas": len(chaves) - len(faltam), "planejadas": len(chaves)}))
            return
        if not args.somente_exportar and faltam:
            rodar(db, plano, faltam, args.processos)
        linhas = ler(db, plano)
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    exportar(args.csv, chaves, linhas)
    print(f"{sum(c in linhas for c in chaves)} trajetórias exportadas.")


if __name__ == "__main__":
    main()
