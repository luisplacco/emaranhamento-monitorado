"""Simula o plano de 16N com três leituras pareadas e retomada por trajetória."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import closing
from itertools import islice
import json
from pathlib import Path
import sqlite3
from time import perf_counter

from experimentos.varrer import PROGRAMA, exportar
from monitorado.circuito import Circuito, semente_de
from monitorado.nativo import BIBLIOTECA, EvolucaoNativa, carregar


PLANO = Path("experimentos/plano_16n.json")
MARCOS = (4, 8, 16)
CAMPOS = ("s", "i3", "medidas", "aleatorias")
COLUNAS = ("n", "p_ppm", "trajetoria", *(f"{c}_{m}n" for m in MARCOS for c in CAMPOS))
PROTOCOLO = "anel-16n-v1"


def ler_plano(caminho):
    plano = json.loads(caminho.read_text(encoding="utf8"))
    if tuple(plano["profundidades"]) != MARCOS:
        raise ValueError("O banco e o CSV usam marcos em 4N, 8N e 16N.")
    ns, ps = plano["tamanhos"], plano["taxas_ppm"]
    if (not ns or not ps or len(set(ns)) != len(ns) or len(set(ps)) != len(ps)
            or any(n < 4 or n > 512 or n % 4 for n in ns)
            or any(not 0 <= p <= 1_000_000 for p in ps) or plano["repeticoes"] < 1):
        raise ValueError("Tamanhos, taxas ou repetições inválidos no plano.")
    return plano


def chaves_do_plano(plano):
    return [(n, p, i) for n in plano["tamanhos"] for p in plano["taxas_ppm"]
            for i in range(plano["repeticoes"])]


def simular(tarefa):
    mestre, n, p, indice, biblioteca = tarefa
    semente = semente_de(mestre, PROGRAMA, n, p, indice)
    circuito = Circuito(n, semente) if biblioteca is None else EvolucaoNativa(n, semente, biblioteca)
    leitura = []
    anterior = 0
    for marco in MARCOS:
        camadas = (marco - anterior) * n
        if biblioteca is None:
            for _ in range(camadas):
                circuito.passo(p)
            totais = circuito.total_medidas, circuito.total_aleatorias
        else:
            circuito.avancar(camadas, p)
            totais = circuito.totais
        m = circuito.metricas()
        leitura.extend((m.meia_cadeia, m.i3, *totais))
        anterior = marco
    return (n, p, indice, *leitura)


def iniciar(db):
    campos = ", ".join(c + " INTEGER NOT NULL" for c in COLUNAS)
    db.execute(f"""CREATE TABLE IF NOT EXISTS leituras_16n (
      protocolo TEXT NOT NULL, semente INTEGER NOT NULL, {campos},
      PRIMARY KEY (protocolo, semente, n, p_ppm, trajetoria)
    )""")


def carregar_linhas(db, semente):
    campos = ", ".join(COLUNAS)
    return {r[:3]: r for r in db.execute(
        f"SELECT {campos} FROM leituras_16n WHERE protocolo=? AND semente=?",
        (PROTOCOLO, semente))}


def gravar(db, semente, linha):
    marcadores = ", ".join("?" for _ in range(2 + len(COLUNAS)))
    with db:
        db.execute(f"INSERT OR IGNORE INTO leituras_16n VALUES ({marcadores})",
                   (PROTOCOLO, semente, *linha))


def rodar(db, semente, faltam, processos, biblioteca):
    comeco = perf_counter()
    tarefas = ((semente, *chave, biblioteca) for chave in sorted(faltam, key=lambda r: (r[2], r[1], r[0])))
    feitas = 0
    with ProcessPoolExecutor(max_workers=processos) as pool:
        while bloco := list(islice(tarefas, 6 * processos)):
            pendentes = [pool.submit(simular, tarefa) for tarefa in bloco]
            for futuro in as_completed(pendentes):
                linha = futuro.result()
                gravar(db, semente, linha)
                feitas += 1
                if feitas <= 3 or feitas % 12 == 0 or feitas == len(faltam):
                    n, p, _ = linha[:3]
                    print(f"{feitas}/{len(faltam)} novas | N={n} p={p / 10000:g}% | "
                          f"{perf_counter() - comeco:.1f} s", flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--plano", type=Path, default=PLANO)
    cli.add_argument("--db", type=Path, default=Path("work/ensaio-16n.sqlite"))
    cli.add_argument("--csv", type=Path, default=Path("work/trajetorias-16n.csv"))
    cli.add_argument("--biblioteca", type=Path, default=BIBLIOTECA)
    cli.add_argument("--processos", type=int, default=2)
    cli.add_argument("--motor", choices=("nativo", "python"), default="nativo")
    modos = cli.add_mutually_exclusive_group()
    modos.add_argument("--estado", action="store_true")
    modos.add_argument("--somente-exportar", action="store_true")
    args = cli.parse_args()
    if args.processos < 1:
        cli.error("Informe pelo menos um processo.")
    plano = ler_plano(args.plano)
    chaves = chaves_do_plano(plano)
    semente = plano["semente"]
    args.db.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(args.db, timeout=30)) as db:
        iniciar(db)
        linhas = carregar_linhas(db, semente)
        faltam = [c for c in chaves if c not in linhas]
        if args.estado:
            concluidas = len(chaves) - len(faltam)
            total_n = {n: sum(c[0] == n and c in linhas for c in chaves) for n in plano["tamanhos"]}
            print(json.dumps({"concluidas": concluidas, "planejadas": len(chaves), "por_n": total_n}))
            return
        if not args.somente_exportar and faltam:
            biblioteca = None
            if args.motor == "nativo":
                biblioteca = str(args.biblioteca.resolve())
                carregar(biblioteca)
            rodar(db, semente, faltam, args.processos, biblioteca)
            linhas = carregar_linhas(db, semente)
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    exportar(args.csv, chaves, linhas, colunas=COLUNAS)
    print(f"{sum(c in linhas for c in chaves)} trajetórias exportadas.", flush=True)


if __name__ == "__main__":
    main()
