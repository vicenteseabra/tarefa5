# -*- coding: utf-8 -*-
"""Tabelas de resultados (passo 5 da Fase 3; enunciado §3.1, itens 2c e 3), a partir do que o simulador registrou
(saida/<config>/resultados.json, gravado por main.py) e dos valores reais de tri, sobr e idade das vítimas (data.csv do
VictimSim: a linha i é a vítima seq i, a mesma ordem em que o simulador lê). Não roda a simulação.
Uso: python resultados.py   (main.py também chama ao final). Grava:
  saida/tabelas.md             Tabela 1 de cada config, tabela acumulada e comparação relaxada × restrita (item 3a)
  saida/<config>/tabela1.csv   Tabela 1: uma linha por sequência de socorro
  saida/tabela_acumulada.csv   tabela acumulada: uma linha por config
Decisões (docs/plano_fase3.md, seção 7): estados e sobr REAIS do simulador (D6); sobr média e desvio das vítimas SALVAS
da sequência (D2); desvio padrão populacional, ddof = 0 (D3); custo do trajeto = só a caminhada pelo A* (D4), com o
tempo consumido (caminhada + kits) numa coluna à parte. Antes de montar as tabelas, confere as regras do enunciado."""
import json
import os
import sys
import numpy as np
import pandas as pd
from comum import AGENTES_RESTRITOS, CONFIGS, IDADE_CRIANCA, NOMES_TRI, SAIDA, VICT_DATA
from metricas_exp import sobreposicao

CASAS = {"sobr média": 4, "sobr desvio": 4, "% Ve": 1, "% Vs": 1, "Sobreposição": 3, "Vs/Ve": 3}   # demais: 2


# ---- dados -------------------------------------------------------------------------------------------------------
def dados_reais(arquivo=VICT_DATA):
    """idade, tri e sobr reais, indexados por seq (data.csv das vítimas; padrão: o 410v do cenário de referência)."""
    return pd.read_csv(arquivo)[["idade", "tri", "sobr"]]


def carregar(config):
    arquivo = os.path.join(SAIDA, config, "resultados.json")
    if not os.path.exists(arquivo):
        return None
    with open(arquivo, encoding="utf-8") as f:
        return json.load(f)


def por_tipo(res, prefixo):
    """{número do agente: dados} dos exploradores ("EXP") ou dos socorristas ("SOC")."""
    return {int(nome.split("_")[1]): a for nome, a in res["agentes"].items() if nome.startswith(prefixo + "_")}


def contar_estados(seqs, reais):
    tri = reais.tri.loc[list(seqs)]
    return {nome: int((tri == t).sum()) for t, nome in NOMES_TRI.items()}


def conferir(res, reais):
    """Regras do enunciado que as tabelas pressupõem; falha com AssertionError."""
    exp, soc = por_tipo(res, "EXP"), por_tipo(res, "SOC")
    estados = {nome: a["estado"] for nome, a in res["agentes"].items()}
    assert all(e == "ENDED" for e in estados.values()), f"{res['config']}: agentes fora de ENDED: {estados}"
    encontradas = set().union(*(a["encontradas"] for a in exp.values()))
    salvas = [s for a in soc.values() for s in a["salvas"]]
    assert len(salvas) == len(set(salvas)), f"{res['config']}: vítima salva mais de uma vez"
    assert set(salvas) <= encontradas, f"{res['config']}: vítima salva sem ter sido encontrada"
    for k in AGENTES_RESTRITOS:
        assert (reais.idade.loc[soc[k]["salvas"]] > IDADE_CRIANCA).all(), f"{res['config']}: socorrista {k} salvou criança"


# ---- tabelas -----------------------------------------------------------------------------------------------------
def tabela1(res, reais):
    """Item 2c: uma linha por sequência de socorro, numeradas de 1 a n (cada uma é uma viagem de um socorrista).
    Salvas = as que o simulador registrou como salvas pelo socorrista, dentro das vítimas da sequência."""
    linhas = []
    for k, a in sorted(por_tipo(res, "SOC").items()):
        salvas_agente = set(a["salvas"])
        for s in a["sequencias"]:
            salvas = [v for v in s["socorridas"] if v in salvas_agente]
            sobr = reais.sobr.loc[salvas]
            linhas.append({"Seq.": s["seq"], "Agente": k, **contar_estados(salvas, reais), "Total": len(salvas),
                           "Custo trajeto A*": s["custo_trajeto"],
                           "sobr média": sobr.mean() if len(sobr) else np.nan,
                           "sobr desvio": sobr.std(ddof=0) if len(sobr) else np.nan,
                           "Na sequência": len(s["vitimas"])})
    colunas = ["Seq.", "Agente", *NOMES_TRI.values(), "Total", "Custo trajeto A*", "sobr média", "sobr desvio",
               "Na sequência"]
    return pd.DataFrame(linhas, columns=colunas).sort_values("Seq.").reset_index(drop=True)   # vazia se não há vítimas


def tempo_por_agente(res):
    """Apoio: sequências, vítimas salvas e tempo consumido (caminhada + kits, segundo o simulador) de cada socorrista."""
    return pd.DataFrame([{"Agente": k, "Sequências": len(a["sequencias"]), "Salvas": len(a["salvas"]),
                          "Na fila": sum(len(s["vitimas"]) for s in a["sequencias"]),
                          "Tempo consumido": a["consumido"], "TLIM": a["tlim"]}
                         for k, a in sorted(por_tipo(res, "SOC").items())])


def media_desvio(t1):
    """Última linha da Tabela 1: μ ± σ (ddof = 0) do total de vítimas e do custo do trajeto entre as sequências."""
    return {"Seq.": "μ ± σ", "Total": f"{fmt(t1.Total.mean(), 2)} ± {fmt(t1.Total.std(ddof=0), 2)}",
            "Custo trajeto A*": f"{fmt(t1['Custo trajeto A*'].mean(), 2)} ± {fmt(t1['Custo trajeto A*'].std(ddof=0), 2)}"}


def linha_acumulada(res, reais):
    """Item 3: uma linha por config."""
    exp, soc = por_tipo(res, "EXP"), por_tipo(res, "SOC")
    encontradas = sorted(set().union(*(a["encontradas"] for a in exp.values())))
    salvas = sorted(s for a in soc.values() for s in a["salvas"])
    n = res["n_vitimas"]
    return {"Config.": res["config"].capitalize(),
            **{f"Ve {e}": c for e, c in contar_estados(encontradas, reais).items()},
            "Total Ve": len(encontradas), "% Ve": 100 * len(encontradas) / n,
            "Sobreposição": sobreposicao(a["encontradas"] for a in exp.values()),
            **{f"Vs {e}": c for e, c in contar_estados(salvas, reais).items()},
            "Total Vs": len(salvas), "% Vs": 100 * len(salvas) / n,
            "Vs/Ve": len(salvas) / len(encontradas) if encontradas else np.nan}


def comparacao(resultados, acumulada):
    """Apoio ao item 3a: grandezas da relaxada e da restrita e a razão entre elas (o TLIM muda 10 vezes)."""
    rel, res = resultados["relaxada"], resultados["restrita"]
    a_rel, a_res = acumulada["relaxada"], acumulada["restrita"]
    custo = lambda r: sum(a["custo_trajeto"] for a in por_tipo(r, "SOC").values())
    itens = [("TLIM exploração", rel["tlim_exploracao"], res["tlim_exploracao"]),
             ("TLIM socorro", rel["tlim_socorro"], res["tlim_socorro"]),
             ("Células no mapa explorado", rel["celulas_mapa"], res["celulas_mapa"]),
             ("Ve (encontradas)", a_rel["Total Ve"], a_res["Total Ve"]),
             ("Vs (salvas)", a_rel["Total Vs"], a_res["Total Vs"]),
             ("Vs/Ve", a_rel["Vs/Ve"], a_res["Vs/Ve"]),
             ("Custo A* somado dos 5 socorristas", custo(rel), custo(res))]
    return pd.DataFrame([{"Grandeza": g, "Relaxada": a, "Restrita": b, "Relaxada / Restrita": a / b if b else np.nan}
                         for g, a, b in itens], dtype=object)


# ---- saída -------------------------------------------------------------------------------------------------------
def fmt(v, casas):
    if isinstance(v, str):
        return v
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "—"
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    return f"{v:.{casas}f}".replace(".", ",")


def markdown(df, rodape=None):
    linhas = [df.to_dict("records")] + ([[rodape]] if rodape else [])
    corpo = [r for grupo in linhas for r in grupo]
    texto = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    texto += ["| " + " | ".join(fmt(r.get(c, ""), CASAS.get(c, 2)) for c in df.columns) + " |" for r in corpo]
    return "\n".join(texto)


def gerar():
    reais = dados_reais()
    resultados = {c: r for c in CONFIGS if (r := carregar(c)) is not None}
    partes = ["# Resultados (gerado por `codigo/resultados.py`; não editar à mão)",
              "Fonte: `saida/<config>/resultados.json` (o que o simulador registrou, gravado por `main.py`) e `data.csv` "
              "do VictimSim (tri e sobr reais). Estados e sobr são os reais; sobr média e desvio são das vítimas salvas da "
              "sequência; desvios populacionais (ddof = 0); custo do trajeto = só a caminhada pelo A\\* (a viagem da base de "
              "volta à base). Cada sequência é uma viagem de um socorrista. Coluna além das do enunciado: *Na sequência* "
              "(vítimas que a Fase 2 pôs na sequência). *Tempo consumido* = caminhada + kits, segundo o simulador."]
    acumulada = {}
    for config, res in resultados.items():
        conferir(res, reais)
        t1 = tabela1(res, reais)
        t1.to_csv(os.path.join(SAIDA, config, "tabela1.csv"), index=False)
        partes += [f"## Tabela 1: resultados de socorro, config {config} (TLIM socorro = {res['tlim_socorro']})",
                   markdown(t1, rodape=media_desvio(t1)),
                   f"Tempo por socorrista, config {config}:", markdown(tempo_por_agente(res))]
        acumulada[config] = linha_acumulada(res, reais)
    tabela_acumulada = pd.DataFrame(list(acumulada.values()))
    tabela_acumulada.to_csv(os.path.join(SAIDA, "tabela_acumulada.csv"), index=False)
    partes += ["## Resultados acumulados do sistema (item 3)",
               "Colunas *Ve*: exploração (encontradas); colunas *Vs*: socorro (salvas). Percentuais sobre as "
               f"{next(iter(resultados.values()))['n_vitimas']} vítimas do cenário.",
               markdown(tabela_acumulada)]
    if len(resultados) == len(CONFIGS):
        partes += ["## Relaxada × restrita (apoio ao item 3a)", markdown(comparacao(resultados, acumulada))]
    texto = "\n\n".join(partes) + "\n"
    with open(os.path.join(SAIDA, "tabelas.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)
    return texto


def gerar_unica(nome, arquivo_vitimas):
    """Tabela 1 e linha acumulada de uma simulação fora das duas configs do enunciado (ex.: o teste cego), em
    saida/<nome>/tabelas.md e tabela1.csv. Não mexe em saida/tabelas.md (as tabelas do relatório, cenário 410v).
    Uma regra violada (ex.: agente que não voltou à base) vira aviso, para as tabelas saírem mesmo assim."""
    reais, res = dados_reais(arquivo_vitimas), carregar(nome)
    pasta = os.path.join(SAIDA, nome)
    try:
        conferir(res, reais)
        aviso = []
    except AssertionError as e:
        aviso = [f"**ATENÇÃO:** {e}"]
        print(f"ATENÇÃO: {e}")
    t1 = tabela1(res, reais)
    t1.to_csv(os.path.join(pasta, "tabela1.csv"), index=False)
    partes = [f"# Resultados da simulação `{nome}` (TLIM exploração = {res['tlim_exploracao']:g}, "
              f"socorro = {res['tlim_socorro']:g}; {res['n_vitimas']} vítimas no ambiente)", *aviso,
              "## Tabela 1: resultados de socorro", markdown(t1, rodape=media_desvio(t1)),
              "Tempo por socorrista:", markdown(tempo_por_agente(res)),
              "## Resultados acumulados", markdown(pd.DataFrame([linha_acumulada(res, reais)]))]
    texto = "\n\n".join(partes) + "\n"
    with open(os.path.join(pasta, "tabelas.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)
    return texto


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(gerar())
