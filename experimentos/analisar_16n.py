"""Estima os cruzamentos sem perder o pareamento entre profundidades."""

import argparse
from csv import DictReader
import json
from pathlib import Path

import numpy as np

from experimentos.varrer_16n import (
    CAMPOS, MARCOS, PLANO, chaves_do_plano, colunas_das_leituras, ler_plano, repeticoes_na_taxa,
)
from monitorado.circuito import semente_de


def ler_csv(caminho, plano, marcos=MARCOS):
    esperadas = set(chaves_do_plano(plano))
    colunas = colunas_das_leituras(marcos)
    dados = {}
    with caminho.open(encoding="utf8", newline="") as f:
        tab = DictReader(f)
        if tuple(tab.fieldnames or ()) != colunas:
            raise ValueError(f"Cabeçalho incompatível com os marcos {marcos}.")
        for r in tab:
            chave = tuple(int(r[c]) for c in colunas[:3])
            if chave not in esperadas or chave in dados:
                raise ValueError(f"Chave inesperada ou repetida: {chave}")
            n, _, _ = chave
            leituras = [[int(r[f"{c}_{m}n"]) for c in CAMPOS] for m in marcos]
            med_ant = ale_ant = 0
            anterior = 0
            for marco, (s, i3, med, ale) in zip(marcos, leituras, strict=True):
                if (not 0 <= s <= n // 2 or abs(i3) > n
                        or not 0 <= ale - ale_ant <= med - med_ant <= (marco - anterior) * n * n):
                    raise ValueError(f"Observação fora dos limites: {chave}, {marco}N")
                med_ant, ale_ant, anterior = med, ale, marco
            dados[chave] = leituras
    if len(dados) != len(esperadas):
        raise ValueError(f"Coleta incompleta: {len(dados)}/{len(esperadas)} trajetórias.")
    return dados


def conferir_4n(dados, anterior):
    superpostas = []
    with anterior.open(encoding="utf8", newline="") as f:
        for linha in DictReader(f):
            if linha["grupo"] not in ("principal", "grande"):
                continue
            chave = tuple(int(linha[c]) for c in ("n", "p_ppm", "trajetoria"))
            if chave not in dados:
                continue
            antigas = [int(linha[c]) for c in ("s_4n", "i3_4n", "medidas", "aleatorias")]
            if antigas != dados[chave][0]:
                raise ValueError(f"Leitura histórica incompatível em {chave}.")
            superpostas.append(chave)
    if len(set(superpostas)) != len(superpostas):
        raise ValueError("Chaves históricas repetidas.")
    return len(superpostas)


def cruzamentos(taxas, valores):
    """Raízes direcionadas, igualdades e platôs na janela fixa."""
    saida = {c: [] for c in ("descendentes", "ascendentes", "toques", "bordas", "platos")}
    i = 0
    while i < len(taxas):
        y = valores[i]
        if y == 0:
            j = i
            while j + 1 < len(taxas) and valores[j + 1] == 0:
                j += 1
            if i != j:
                saida["platos"].append([int(taxas[i]), int(taxas[j])])
            elif i == 0 or i == len(taxas) - 1:
                saida["bordas"].append(int(taxas[i]))
            elif valores[i - 1] * valores[i + 1] < 0:
                direcao = "descendentes" if valores[i - 1] > 0 else "ascendentes"
                saida[direcao].append(float(taxas[i]))
            else:
                saida["toques"].append(int(taxas[i]))
            i = j + 1
            continue
        if i + 1 < len(taxas):
            b = valores[i + 1]
            if y * b < 0:
                x, z = taxas[i:i + 2]
                direcao = "descendentes" if y > 0 else "ascendentes"
                saida[direcao].append(float(x - y * (z - x) / (b - y)))
        i += 1
    return saida


def raiz_unica(desc):
    candidatas = desc["descendentes"]
    if len(candidatas) == 1 and not (desc["ascendentes"] or desc["platos"] or desc["toques"]):
        return candidatas[0]
    return np.nan


def intervalo(amostras):
    return np.quantile(amostras, [0.025, 0.975], axis=0).T.tolist() if len(amostras) else None


def resumo_ponto(valores, estimativa, amostras):
    limites = intervalo(amostras)
    return {
        "media": float(estimativa),
        "ic95": limites,
        "desvio_entre_trajetorias": float(np.std(valores, ddof=1)),
    }


def analisar(dados, plano, marcos=MARCOS):
    tempos = [str(m) + "n" for m in marcos]
    taxas = sorted(plano["taxas_ppm"])
    tamanhos = sorted(plano["tamanhos"])
    replicas = plano["replicas"]
    j0, j1 = plano["janela_cruzamento_ppm"]
    v0, v1 = plano["vizinhanca_ppm"]
    janela = [p for p in taxas if j0 <= p <= j1]
    pares_tempos = ((0, 1), (1, 2), (0, 2))
    tabela, valores, boots = [], {}, {}
    for n in tamanhos:
        for p in taxas:
            m = repeticoes_na_taxa(plano, p)
            ensaios = np.array([dados[n, p, i] for i in range(m)])[:, :, :2]
            rng = np.random.default_rng(semente_de(plano["semente"], "bootstrap-16n-v1", n, p))
            reamostras = rng.integers(0, m, size=(replicas, m))
            media = ensaios.mean(axis=0)
            replicas_media = ensaios[reamostras].mean(axis=1)
            valores[n, p], boots[n, p] = media, replicas_media
            ponto = {"n": n, "p_ppm": p, "trajetorias": m, "tempos": {}, "deriva": {}}
            for t, tempo in enumerate(tempos):
                ponto["tempos"][tempo] = {
                    c: resumo_ponto(ensaios[:, t, k], media[t, k], replicas_media[:, t, k])
                    for k, c in enumerate(CAMPOS[:2])}
            for a, b in pares_tempos:
                ponto["deriva"][f"{tempos[b]}-{tempos[a]}"] = {
                    c: resumo_ponto(ensaios[:, b, k] - ensaios[:, a, k],
                                    media[b, k] - media[a, k], replicas_media[:, b, k] - replicas_media[:, a, k])
                    for k, c in enumerate(CAMPOS[:2])}
            tabela.append(ponto)

    pares = []
    for menor, maior in zip(tamanhos[:-1], tamanhos[1:], strict=True):
        diff = {p: valores[menor, p][:, 1] - valores[maior, p][:, 1] for p in taxas}
        draws = {p: boots[menor, p][:, :, 1] - boots[maior, p][:, :, 1] for p in taxas}
        par = {"tamanhos": [menor, maior], "tempos": {}, "deriva_raiz": {}}
        raizes = []
        for t, tempo in enumerate(tempos):
            central = cruzamentos(janela, [diff[p][t] for p in janela])
            classificacoes = [cruzamentos(janela, linha)
                              for linha in np.column_stack([draws[p][:, t] for p in janela])]
            amostras = np.array([raiz_unica(item) for item in classificacoes])
            raizes.append(amostras)
            porcentagens = {classe: sum(bool(item[classe]) for item in classificacoes) / replicas
                            for classe in central}
            ponto = raiz_unica(central)
            par["tempos"][tempo] = {
                "estimativas": central, "raiz_central_unica_ppm": None if np.isnan(ponto) else ponto,
                "frac_raiz_unica": float(np.mean(np.isfinite(amostras))),
                "frac_raiz_unica_na_vizinhanca": float(np.mean((amostras >= v0) & (amostras <= v1))),
                "frac_eventos_na_janela": porcentagens,
                "ic95_raiz_unica_ppm": intervalo(amostras[np.isfinite(amostras)]),
                "diferencas_i3": [
                    {"p_ppm": p, "media": float(diff[p][t]), "ic95": intervalo(draws[p][:, t])} for p in taxas],
            }
        for a, b in pares_tempos:
            delta = raizes[b] - raizes[a]
            validos = delta[np.isfinite(delta)]
            par["deriva_raiz"][f"{tempos[b]}-{tempos[a]}"] = {
                "frac_ambas_unicas": len(validos) / replicas,
                "mediana_condicional_ppm": float(np.median(validos)) if len(validos) else None,
                "ic95_condicional_ppm": intervalo(validos),
            }
        pares.append(par)
    return {"condicoes": tabela, "pares": pares, "replicas": replicas,
            "trajetorias": len(dados), "janela_ppm": [j0, j1], "vizinhanca_ppm": [v0, v1]}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--entrada", type=Path, default=Path("dados/trajetorias-16n.csv"))
    cli.add_argument("--anterior", type=Path, default=Path("dados/trajetorias.csv"))
    cli.add_argument("--plano", type=Path, default=PLANO)
    cli.add_argument("--saida", type=Path, default=Path("dados/resumo-16n.json"))
    args = cli.parse_args()
    plano = ler_plano(args.plano)
    dados = ler_csv(args.entrada, plano)
    resumo = analisar(dados, plano)
    resumo["leituras_4n_conferidas"] = conferir_4n(dados, args.anterior)
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(resumo, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n",
                          encoding="utf8", newline="\n")
    print(f"{len(dados)} trajetórias. {resumo['leituras_4n_conferidas']} leituras de 4N conferidas.")


if __name__ == "__main__":
    main()
