"""Diagnóstico exploratório de escala finita para I₃."""

import argparse
from collections import defaultdict
import json
from pathlib import Path

import numpy as np

from experimentos.analisar import ler_trajetorias


TAMANHOS = (32, 64, 96, 128, 192, 256)
GRADE_P = np.arange(144_000, 174_001, 250) / 1e6
GRADE_NU = np.arange(70, 221, 2.5) / 100
JANELA_ESTREITA = (140_000, 180_000)
JANELA_AMPLA = (120_000, 200_000)


def desenho(n, p, centro, nu, correcao):
    coordenada = (p - centro) * 100 * (n / 128) ** (1 / nu)
    colunas = np.polynomial.polynomial.polyvander(coordenada, 3)
    if correcao:
        colunas = np.column_stack([colunas, 128 / n])
    return colunas


def ajustar(pontos, *, correcao=False):
    n, p, media, erro = pontos.T
    alvo = media / erro
    melhor = None
    for nu in GRADE_NU:
        for centro in GRADE_P:
            colunas = desenho(n, p, centro, nu, correcao) / erro[:, None]
            coef, *_ = np.linalg.lstsq(colunas, alvo, rcond=None)
            residuos = alvo - colunas @ coef
            escore = np.mean(residuos ** 2)
            if melhor is None or escore < melhor[0]:
                melhor = float(escore), float(centro), float(nu), coef
    escore, centro, nu, coef = melhor
    return {"p_estrela": centro, "nu": nu, "rms_padronizado": float(np.sqrt(escore)),
            "borda_da_grade": centro in (GRADE_P[0], GRADE_P[-1]) or nu in (GRADE_NU[0], GRADE_NU[-1]),
            "coeficientes": coef.tolist()}


def estatisticas(dados, tamanhos, janela, instante):
    inicio, fim = janela
    grupos = defaultdict(list)
    for (grupo, n, p, _), resultados in dados.items():
        if grupo == "principal" and n in tamanhos and inicio <= p <= fim:
            grupos[n, p].append(resultados[1 if instante == 2 else 3])
    taxas = (140_000, 150_000, 160_000, 170_000, 180_000)
    if janela == JANELA_AMPLA:
        taxas = (120_000, *taxas, 200_000)
    pontos = []
    for n in tamanhos:
        for p in taxas:
            valores = grupos[n, p]
            if len(valores) < 2:
                raise ValueError(f"Dados insuficientes para o colapso em N={n}, p_ppm={p}.")
            # O termo de 0,25 bits² dá peso finito a condições amostradas sem dispersão.
            erro = np.sqrt((np.var(valores, ddof=1) + .25) / len(valores))
            pontos.append((n, p / 1e6, np.mean(valores), erro))
    return np.array(pontos)


def diagnosticar(dados):
    casos = (
        ("base_4n", TAMANHOS, JANELA_ESTREITA, 4, False),
        ("profundidade_2n", TAMANHOS, JANELA_ESTREITA, 2, False),
        ("janela_ampla_4n", TAMANHOS, JANELA_AMPLA, 4, False),
        ("sem_32_4n", TAMANHOS[1:], JANELA_ESTREITA, 4, False),
        ("correcao_4n", TAMANHOS, JANELA_ESTREITA, 4, True),
        ("previsao_256_4n", TAMANHOS[:-1], JANELA_ESTREITA, 4, False),
    )
    saida = {}
    for nome, tamanhos, janela, instante, correcao in casos:
        pontos = estatisticas(dados, tamanhos, janela, instante)
        saida[nome] = {"tamanhos": tamanhos, "janela_ppm": janela, "profundidade_por_n": instante,
                       "correcao_inversa": correcao, "condicoes": len(pontos),
                       **ajustar(pontos, correcao=correcao)}

    ajuste = saida["previsao_256_4n"]
    n, p, media, erro = estatisticas(dados, (256,), JANELA_ESTREITA, 4).T
    previsao = desenho(n, p, ajuste["p_estrela"], ajuste["nu"], False) @ ajuste["coeficientes"]
    ajuste["teste_n256"] = [
        {"p_ppm": int(round(taxa * 1e6)), "previsto": float(y), "observado": float(obs), "erro": float(se)}
        for taxa, y, obs, se in zip(p, previsao, media, erro, strict=True)
    ]
    ajuste["rms_padronizado_n256"] = float(np.sqrt(np.mean(((previsao - media) / erro) ** 2)))
    return saida


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--entrada", type=Path, default=Path("dados/trajetorias.csv"))
    cli.add_argument("--saida", type=Path, default=Path("dados/colapso.json"))
    args = cli.parse_args()
    documento = diagnosticar(ler_trajetorias(args.entrada))
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(documento, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
