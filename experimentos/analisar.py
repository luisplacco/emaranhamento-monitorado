"""Resume traços independentes e diagnostica o cruzamento de I3."""

import argparse
from collections import defaultdict
from csv import DictReader
import json
from pathlib import Path

import numpy as np

from experimentos.referencia import TAMANHOS, TAXAS
from experimentos.varrer import condicoes
from monitorado.circuito import semente_de


MEDIDAS = ("s_2n", "i3_2n", "s_4n", "i3_4n")
METRICAS = ("s", "i3", "deriva_s", "deriva_i3")


def ler_trajetorias(arquivo):
    saida = {}
    with arquivo.open(encoding="utf8", newline="") as f:
        for r in DictReader(f):
            n, p, i = (int(r[c]) for c in ("n", "p_ppm", "trajetoria"))
            chave = r["grupo"], n, p, i
            s2, i32, s4, i34 = valores = tuple(int(r[c]) for c in MEDIDAS)
            medidas, aleatorias = int(r["medidas"]), int(r["aleatorias"])
            if (not (0 <= s2 <= n // 2 and 0 <= s4 <= n // 2)
                    or min(i32, i34) < -n or max(i32, i34) > n
                    or not 0 <= aleatorias <= medidas <= 4 * n * n or chave in saida):
                raise ValueError(f"Trajetória inválida ou repetida: {chave}")
            saida[chave] = valores
    return saida


def estatisticas(linhas: np.ndarray, rng, replicas):
    s2, i32, s4, i34 = linhas.T
    pontos = np.column_stack([s4, i34, s4 - s2, i34 - i32])
    ensaios = rng.integers(0, len(pontos), size=(replicas, len(pontos)))
    medias = pontos[ensaios].mean(axis=1)
    centro = pontos.mean(axis=0)
    limites = np.quantile(medias, (0.025, 0.975), axis=0)
    return {nome: [float(centro[i]), float(limites[0, i]), float(limites[1, i])]
            for i, nome in enumerate(METRICAS)}, medias[:, 1]


def cruzamentos(xs, ys):
    """Raízes isoladas de uma interpolação linear. Platôs são ambíguos."""
    raizes = []
    for x, y, prox_x, prox_y in zip(xs[:-1], ys[:-1], xs[1:], ys[1:], strict=True):
        if y == prox_y == 0:
            return None
        if y == 0:
            raizes.append(float(x))
        elif y * prox_y < 0:
            raizes.append(float(x - y * (prox_x - x) / (prox_y - y)))
    if ys[-1] == 0:
        raizes.append(float(xs[-1]))
    return raizes


def cruzar(tabela, bootstrap):
    resultados = []
    for a, b in ((32, 64), (64, 128), (128, 256)):
        taxas = sorted(set(p for (n, p) in bootstrap if n == a and (b, p) in bootstrap
                            and 120_000 <= p <= 200_000))
        if len(taxas) != 7:
            continue
        xs = np.array(taxas) / 1e6
        ys = [tabela[a, p]["i3"][0] - tabela[b, p]["i3"][0] for p in taxas]
        originais = cruzamentos(xs, ys)
        replicados = np.column_stack([bootstrap[a, p] - bootstrap[b, p] for p in taxas])
        unicas = []
        for linha in replicados:
            candidatas = cruzamentos(xs, linha)
            if candidatas is not None and len(candidatas) == 1:
                unicas.append(candidatas[0])
        resultados.append({
            "tamanhos": [a, b], "janela": [float(xs[0]), float(xs[-1])],
            "raizes": originais, "frac_uma_raiz": len(unicas) / len(replicados),
            "intervalo_se_uma_raiz": np.quantile(unicas, (0.025, 0.975)).tolist() if unicas else None
        })
    return resultados


def resumir_referencia(caminho, *, parcial=False):
    plano = {(n, p): repeticoes for n, repeticoes in TAMANHOS for p in TAXAS}
    grupos = defaultdict(list)
    vistos = set()
    with caminho.open(encoding="utf8", newline="") as f:
        for row in DictReader(f):
            n, p, i, t, c, limite = (int(row[k]) for k in
                                     ("n", "p_ppm", "trajetoria", "primeira_purificacao", "censurada", "limite"))
            chave = n, p, i
            if (not 0 <= i < plano.get((n, p), 0) or chave in vistos or limite != 4 * n
                    or not 1 <= t <= limite or c not in (0, 1) or (c and t != limite)):
                raise ValueError("História de referência inconsistente.")
            vistos.add(chave)
            grupos[n, p].append((t, bool(c)))
    if not parcial and len(vistos) != sum(plano.values()):
        raise ValueError("O ensaio de referência não está completo.")
    saida = []
    for (n, p), linhas in sorted(grupos.items()):
        t, censurada = np.array(linhas).T
        tempos = np.arange(17) * n // 4
        saida.append({"n": n, "p_ppm": p, "amostras": len(t),
                      "sobrevivencia": [float(np.mean((t > x) | censurada.astype(bool))) for x in tempos],
                      "tempo_restrito_por_n": float(np.mean(t) / n)})
    return saida


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--entrada", type=Path, default=Path("dados/trajetorias.csv"))
    cli.add_argument("--referencia", type=Path, default=Path("dados/referencia.csv"))
    cli.add_argument("--plano", type=Path, default=Path("experimentos/plano.json"))
    cli.add_argument("--saida", type=Path, default=Path("dados/resumo.json"))
    cli.add_argument("--replicas", type=int, default=2400)
    cli.add_argument("--parcial", action="store_true")
    args = cli.parse_args()
    if args.replicas < 100:
        cli.error("Use pelo menos 100 réplicas de bootstrap.")
    plano = json.loads(args.plano.read_text(encoding="utf8"))
    dados = ler_trajetorias(args.entrada)
    esperadas = defaultdict(list)
    for grupo in ("controle", "principal", "grande"):
        for chave in condicoes(plano, grupo):
            esperadas[chave[:3]].append(chave)
    if not args.parcial and len(dados) != sum(map(len, esperadas.values())):
        raise ValueError("A varredura não está completa.")
    linhas, principais, boot = [], {}, {}
    for (grupo, n, p), chaves in esperadas.items():
        if any(chave not in dados for chave in chaves):
            if args.parcial:
                continue
            raise ValueError(f"Condição incompleta: {grupo}, {n}, {p}")
        amostras = np.array([dados[chave] for chave in chaves], dtype=int)
        rng = np.random.default_rng(semente_de(621708, grupo, n, p))
        observaveis, i3 = estatisticas(amostras, rng, args.replicas)
        item = {"grupo": grupo, "n": n, "p_ppm": p, "amostras": len(amostras), **observaveis}
        linhas.append(item)
        if grupo == "principal":
            principais[n, p] = item
            boot[n, p] = i3
    referencia = (resumir_referencia(args.referencia, parcial=args.parcial)
                  if args.referencia.exists() else [])
    saida = {"parcial": args.parcial, "replicas": args.replicas, "condicoes": linhas,
             "cruzamentos": cruzar(principais, boot), "referencia": referencia}
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(saida, ensure_ascii=False, separators=(",", ":")) + "\n",
                          encoding="utf8", newline="\n")
    print(f"{len(linhas)} condições, {sum(x['amostras'] for x in linhas)} trajetórias resumidas.")


if __name__ == "__main__":
    main()
