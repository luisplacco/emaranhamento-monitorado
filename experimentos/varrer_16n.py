"""Simula o plano de 16N com três leituras pareadas e retomada por trajetória."""

import argparse
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from contextlib import closing
from itertools import islice
import json
from pathlib import Path
import sqlite3
from time import perf_counter

from experimentos.varrer import PROGRAMA, exportar
from monitorado.circuito import Circuito, semente_de
from monitorado.nativo import BIBLIOTECA, MAX_QUBITS, EvolucaoNativa, carregar


PLANO = Path("experimentos/plano_16n.json")
MARCOS = (4, 8, 16)
CAMPOS = ("s", "i3", "medidas", "aleatorias")


def colunas_das_leituras(marcos):
    return ("n", "p_ppm", "trajetoria", *(f"{c}_{m}n" for m in marcos for c in CAMPOS))


COLUNAS = colunas_das_leituras(MARCOS)


def ler_plano(caminho, marcos=MARCOS):
    plano = json.loads(caminho.read_text(encoding="utf8"))
    if tuple(plano["profundidades"]) != marcos:
        raise ValueError(f"Profundidades incompatíveis com os marcos {marcos}.")
    ns, ps = plano["tamanhos"], plano["taxas_ppm"]
    por_taxa = plano.get("repeticoes_por_taxa_ppm")
    if por_taxa is not None and set(por_taxa) != {str(p) for p in ps}:
        raise ValueError("Informe as repetições de todas as taxas do plano.")
    if (not ns or not ps or len(set(ns)) != len(ns) or len(set(ps)) != len(ps)
            or any(n < 4 or n > MAX_QUBITS or n % 4 for n in ns)
            or any(not 0 <= p <= 1_000_000 for p in ps)
            or any(type(repeticoes_na_taxa(plano, p)) is not int or repeticoes_na_taxa(plano, p) < 1
                   for p in ps)):
        raise ValueError("Tamanhos, taxas ou repetições inválidos no plano.")
    return plano


def repeticoes_na_taxa(plano, p):
    if "repeticoes_por_taxa_ppm" in plano:
        return plano["repeticoes_por_taxa_ppm"][str(p)]
    return plano["repeticoes"]


def chaves_do_plano(plano):
    return [(n, p, i) for n in plano["tamanhos"] for p in plano["taxas_ppm"]
            for i in range(repeticoes_na_taxa(plano, p))]


def simular(tarefa, marcos=MARCOS):
    mestre, n, p, indice, biblioteca = tarefa
    semente = semente_de(mestre, PROGRAMA, n, p, indice)
    circuito = Circuito(n, semente) if biblioteca is None else EvolucaoNativa(n, semente, biblioteca)
    leitura = []
    anterior = 0
    for marco in marcos:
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


def iniciar(db, marcos=MARCOS):
    campos = ", ".join(c + " INTEGER NOT NULL" for c in colunas_das_leituras(marcos))
    db.execute(f"""CREATE TABLE IF NOT EXISTS leituras_{marcos[-1]}n (
      protocolo TEXT NOT NULL, semente INTEGER NOT NULL, {campos},
      PRIMARY KEY (protocolo, semente, n, p_ppm, trajetoria)
    )""")


def carregar_linhas(db, semente, marcos=MARCOS):
    campos = ", ".join(colunas_das_leituras(marcos))
    protocolo = f"anel-{marcos[-1]}n-v1"
    return {r[:3]: r for r in db.execute(
        f"SELECT {campos} FROM leituras_{marcos[-1]}n WHERE protocolo=? AND semente=?",
        (protocolo, semente))}


def gravar(db, semente, linha, marcos=MARCOS):
    marcadores = ", ".join("?" for _ in range(2 + len(colunas_das_leituras(marcos))))
    protocolo = f"anel-{marcos[-1]}n-v1"
    with db:
        db.execute(f"INSERT OR IGNORE INTO leituras_{marcos[-1]}n VALUES ({marcadores})",
                   (protocolo, semente, *linha))


def rodar(db, semente, faltam, processos, biblioteca, marcos=MARCOS):
    comeco = perf_counter()
    tarefas = ((semente, *chave, biblioteca) for chave in sorted(faltam, key=lambda r: (r[2], r[1], r[0])))
    feitas = 0
    with ProcessPoolExecutor(max_workers=processos) as pool:
        pendentes = {pool.submit(simular, tarefa, marcos) for tarefa in islice(tarefas, 2 * processos)}
        while pendentes:
            prontas, pendentes = wait(pendentes, return_when=FIRST_COMPLETED)
            for futuro in prontas:
                linha = futuro.result()
                gravar(db, semente, linha, marcos)
                tarefa = next(tarefas, None)
                if tarefa is not None:
                    pendentes.add(pool.submit(simular, tarefa, marcos))
                feitas += 1
                if feitas <= 3 or feitas % 12 == 0 or feitas == len(faltam):
                    n, p, _ = linha[:3]
                    print(f"{feitas}/{len(faltam)} novas | N={n} p={p / 10000:g}% | "
                          f"{perf_counter() - comeco:.1f} s", flush=True)


def main(marcos=MARCOS):
    sufixo = f"{marcos[-1]}n"
    cli = argparse.ArgumentParser(description=f"Simula e retoma trajetórias até {sufixo.upper()}.")
    cli.add_argument("--plano", type=Path, default=Path(f"experimentos/plano_{sufixo}.json"))
    cli.add_argument("--db", type=Path, default=Path(f"work/ensaio-{sufixo}.sqlite"))
    cli.add_argument("--csv", type=Path, default=Path(f"work/trajetorias-{sufixo}.csv"))
    cli.add_argument("--biblioteca", type=Path, default=BIBLIOTECA)
    cli.add_argument("--processos", type=int, default=2)
    cli.add_argument("--motor", choices=("nativo", "python"), default="nativo")
    modos = cli.add_mutually_exclusive_group()
    modos.add_argument("--estado", action="store_true")
    modos.add_argument("--somente-exportar", action="store_true")
    args = cli.parse_args()
    if args.processos < 1:
        cli.error("Informe pelo menos um processo.")
    plano = ler_plano(args.plano, marcos)
    chaves = chaves_do_plano(plano)
    semente = plano["semente"]
    args.db.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(args.db, timeout=30)) as db:
        iniciar(db, marcos)
        linhas = carregar_linhas(db, semente, marcos)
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
                for agrupado in {n > 512 for n, _, _ in faltam}:
                    carregar(biblioteca, agrupado)
            rodar(db, semente, faltam, args.processos, biblioteca, marcos)
            linhas = carregar_linhas(db, semente, marcos)
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    exportar(args.csv, chaves, linhas, colunas=colunas_das_leituras(marcos))
    print(f"{sum(c in linhas for c in chaves)} trajetórias exportadas.", flush=True)


if __name__ == "__main__":
    main()
