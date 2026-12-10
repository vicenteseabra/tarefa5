# -*- coding: utf-8 -*-
"""Planejamento do socorro (Fase 2): das vítimas encontradas (contrato C1) às 5 sequências de socorro (contrato C2).

    planejar(vitimas) -> {1..5: [seq, ...]}       função pura, sem simulador

Etapas, cada uma vinda de uma tarefa anterior:
  1. T1 (rede neural do Thiago) e T2 (rede neural do Pedro): preveem tri e sobr a partir dos sinais vitais (idade ... queim).
  2. T3 (K-Means): agrupa por (x_rel, y_rel, sobr) padronizados, K = min(K_CLUSTERS, nº de vítimas).
  3. T3/T4 (atribuicao.py): clusters -> socorristas; os restritos (3, 4, 5) só recebem maiores de 12 anos.
  4. T4 (ag.py): um AG por socorrista ordena as suas vítimas; vale a melhor de SEEDS execuções.

A posição e a idade vêm do que o explorador leu (não são previstas). tri e sobr usados aqui são as PREVISÕES dos
modelos: o planejamento não pode ver os valores reais, que só o simulador conhece."""
import functools
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from comum import (AGENTES_LIVRES, AGENTES_RESTRITOS, AG_PARAMS, FEATURES_CLUSTER, FEATURES_MODELOS, K_CLUSTERS,
                   LAMBDA, MODELO_SOBR, MODELO_TRI, SCALER_SOBR, SEED, SEEDS)
from atribuicao import atribuir, tabela_atribuicao, verificar
from ag import executar_ag

AGENTES = AGENTES_LIVRES + AGENTES_RESTRITOS
COLUNAS = ["x_rel", "y_rel", "idade", "tri", "sobr"]


@functools.cache
def _modelos():
    """Classificador da T1 (Thiago: Pipeline, recebe os sinais crus) e regressor da T2 (Pedro: MLPRegressor, recebe os
    sinais já normalizados pelo MinMaxScaler da própria T2)."""
    return joblib.load(MODELO_TRI), joblib.load(MODELO_SOBR), joblib.load(SCALER_SOBR)


def tabela_vitimas(vitimas):
    """C1 -> DataFrame indexado por seq com x_rel, y_rel, idade e as previsões tri (T1) e sobr (T2)."""
    if not vitimas:
        return pd.DataFrame(columns=COLUNAS, index=pd.Index([], name="seq"))
    seqs = sorted(vitimas)
    X = pd.DataFrame([vitimas[s][1][1:11] for s in seqs], columns=FEATURES_MODELOS, index=pd.Index(seqs, name="seq"))
    tri, sobr, scaler = _modelos()
    v = pd.DataFrame({"x_rel": [vitimas[s][0][0] for s in seqs], "y_rel": [vitimas[s][0][1] for s in seqs],
                      "idade": X.idade}, index=X.index)
    v["tri"] = tri.predict(X).astype(int)
    # sobr é probabilidade e a rede não limita a saída: limitada a [0, 1], como o Pedro fez ao usar o modelo na T3 e na T4
    v["sobr"] = np.clip(sobr.predict(scaler.transform(X)), 0.0, 1.0)
    return v


def agrupar(vit, k=K_CLUSTERS):
    """K-Means da T3 sobre (x_rel, y_rel, sobr) padronizados. Devolve {cluster (1..K): [seq]}."""
    k = min(k, len(vit))
    if k == 0:
        return {}
    X = StandardScaler().fit_transform(vit[FEATURES_CLUSTER])
    rotulos = KMeans(k, n_init=10, random_state=SEED).fit_predict(X) + 1
    return {c: vit.index[rotulos == c].tolist() for c in range(1, k + 1) if (rotulos == c).any()}


def sequenciar(t, vit, sementes=SEEDS):
    """Ordena as vítimas de cada socorrista com o AG da T4 (melhor de `sementes` execuções).
    t = tabela_atribuicao(...): uma linha por vítima com agente e fase. Devolve {agente: [seq em ordem de socorro]}."""
    plano = {}
    for ag in AGENTES:
        a = t[t.agente == ag].reset_index(drop=True)
        if len(a) <= 1:                     # nada a ordenar (e a mutação do AG exige 2 vítimas)
            plano[ag] = a.id.tolist()
            continue
        C = vit.loc[a.id, ["x_rel", "y_rel"]].to_numpy(float)
        s, f = vit.loc[a.id, "sobr"].to_numpy(float), a.fase.to_numpy()
        melhor = min((executar_ag(C, s, f, lam=LAMBDA, seed=sd, **AG_PARAMS) for sd in sementes),
                     key=lambda r: r["custo"])
        plano[ag] = a.id.iloc[melhor["perm"]].tolist()
    return plano


def planejar(vitimas, sementes=SEEDS):
    """Contrato C1 -> contrato C2: {1..5: [seq, ...]}. Toda vítima aparece em exatamente uma lista."""
    vit = tabela_vitimas(vitimas)
    if vit.empty:
        return {ag: [] for ag in AGENTES}
    atrib, _ = atribuir(agrupar(vit), vit)
    verificar(atrib, vit)
    return sequenciar(tabela_atribuicao(atrib), vit, sementes)


def gravar_sequencias(plano, pasta):
    """Arquivos de saída da entrega: cluster_<agente>.txt, um seq por linha na ordem de socorro
    (mesmo id do map.csv e do plot do professor, data_vis_and_stats/plot_clusters_and_sequencing.py)."""
    os.makedirs(pasta, exist_ok=True)
    for ag, seqs in plano.items():
        with open(os.path.join(pasta, f"cluster_{ag}.txt"), "w") as f:
            f.write("".join(f"{s}\n" for s in seqs))
