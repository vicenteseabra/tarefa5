# -*- coding: utf-8 -*-
"""Extrai os números do relatório (docx) das fontes: saida/<config>/resultados.json e data.csv do VictimSim.
Reaproveita as funções de codigo/resultados.py (sem repetir regra). Grava docs/dados_relatorio.json.
Uso (a partir de tarefa5/codigo):  python ../docs/dados_relatorio.py"""
import json
import os
import sys

DOCS = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, os.path.join(DOCS, "..", "codigo"))
from comum import CONFIGS                                                              # noqa: E402
from metricas_exp import sobreposicao                                                  # noqa: E402
from resultados import (carregar, comparacao, conferir, contar_estados, dados_reais,   # noqa: E402
                        linha_acumulada, por_tipo, tabela1)


def exploradores(res, reais):
    """Tabela de exploração: por explorador e estado, mais a linha acumulada (sem repetições)."""
    exp = por_tipo(res, "EXP")
    linhas = [{"agente": k, **contar_estados(a["encontradas"], reais), "total": len(a["encontradas"]),
               "tempo_sobrando": a["tlim"] - a["consumido"], "estado": a["estado"]} for k, a in sorted(exp.items())]
    distintas = sorted(set().union(*(a["encontradas"] for a in exp.values())))
    soma = sum(len(a["encontradas"]) for a in exp.values())
    return {"linhas": linhas, "acumulado": {**contar_estados(distintas, reais), "total": len(distintas)},
            "soma_vi": soma, "V": len(distintas),
            "sobreposicao": sobreposicao(a["encontradas"] for a in exp.values())}


def socorristas(res, reais):
    t1 = tabela1(res, reais)
    soc = por_tipo(res, "SOC")
    # to_dict (e não to_json): to_json trunca em 10 casas e muda o arredondamento de valores como 199,52499999…
    return {"linhas": t1.to_dict("records"),
            "media": {"Total": float(t1.Total.mean()), "Custo": float(t1["Custo trajeto A*"].mean())},
            "desvio": {"Total": float(t1.Total.std(ddof=0)), "Custo": float(t1["Custo trajeto A*"].std(ddof=0))},
            "puladas": {k: len(a["puladas"]) for k, a in soc.items()},
            "sobra": {k: a["tlim"] - a["consumido"] for k, a in soc.items()},
            "estados": sorted({a["estado"] for a in res["agentes"].values()})}


if __name__ == "__main__":
    reais = dados_reais()
    resultados = {c: carregar(c) for c in CONFIGS}
    for r in resultados.values():
        conferir(r, reais)               # as regras do enunciado valem para os números que vão ao relatório
    acumulada = {c: linha_acumulada(r, reais) for c, r in resultados.items()}
    saida = {"exploracao": {c: exploradores(r, reais) for c, r in resultados.items()},
             "socorro": {c: socorristas(r, reais) for c, r in resultados.items()},
             "acumulada": acumulada,
             "celulas": {c: r["celulas_mapa"] for c, r in resultados.items()},
             "comparacao": comparacao(resultados, acumulada).to_dict("records")}
    destino = os.path.join(DOCS, "dados_relatorio.json")
    with open(destino, "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, indent=1, default=float)
    print("gravado", destino)
