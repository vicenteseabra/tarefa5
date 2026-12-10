# -*- coding: utf-8 -*-
"""Planejamento do socorro, das vítimas encontradas às sequências de socorro. Não usa o simulador.

  agrupar_e_atribuir(vitimas) -> {1..5: grupo}   no mestre: T1 e T2 (tri e sobr), T3 (K-Means) e atribuição dos grupos
  sequenciar(grupo) -> [seq, ...]                 em cada socorrista: T4 (AG), o grupo em ordem de socorro

vitimas = {seq: ((x_rel, y_rel), sinais)}, como os exploradores leem. Posição e idade são lidas; tri e sobr são as
previsões dos modelos, porque o planejamento não conhece os valores reais."""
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
COLUNAS_GRUPO = ["id", "fase", "x_rel", "y_rel", "sobr"]


@functools.cache
def _modelos():
    """Classificador da T1 (Pipeline, recebe os sinais crus), regressor da T2 e o MinMaxScaler da T2."""
    return joblib.load(MODELO_TRI), joblib.load(MODELO_SOBR), joblib.load(SCALER_SOBR)


def tabela_vitimas(vitimas):
    """DataFrame indexado por seq: x_rel, y_rel, idade e as previsões tri (T1) e sobr (T2)."""
    if not vitimas:
        return pd.DataFrame(columns=COLUNAS, index=pd.Index([], name="seq"))
    seqs = sorted(vitimas)
    X = pd.DataFrame([vitimas[s][1][1:11] for s in seqs], columns=FEATURES_MODELOS, index=pd.Index(seqs, name="seq"))
    tri, sobr, scaler = _modelos()
    v = pd.DataFrame({"x_rel": [vitimas[s][0][0] for s in seqs], "y_rel": [vitimas[s][0][1] for s in seqs],
                      "idade": X.idade}, index=X.index)
    v["tri"] = tri.predict(X).astype(int)
    v["sobr"] = np.clip(sobr.predict(scaler.transform(X)), 0.0, 1.0)     # a rede não limita a saída a [0, 1]
    return v


def agrupar(vit, k=K_CLUSTERS):
    """K-Means da T3 sobre (x_rel, y_rel, sobr) padronizados. Devolve {cluster: [seq]}."""
    k = min(k, len(vit))
    if k == 0:
        return {}
    X = StandardScaler().fit_transform(vit[FEATURES_CLUSTER])
    rotulos = KMeans(k, n_init=10, random_state=SEED).fit_predict(X) + 1
    return {c: vit.index[rotulos == c].tolist() for c in range(1, k + 1) if (rotulos == c).any()}


def agrupar_e_atribuir(vitimas):
    """No mestre: previsões, K-Means e atribuição dos grupos aos socorristas (atribuicao.py; os restritos 3, 4 e 5 só
    recebem maiores de 12 anos). Devolve {socorrista: DataFrame com id, fase, x_rel, y_rel e sobr do seu grupo}."""
    vit = tabela_vitimas(vitimas)
    if vit.empty:
        return {ag: pd.DataFrame(columns=COLUNAS_GRUPO) for ag in AGENTES}
    atrib, _ = atribuir(agrupar(vit), vit)
    verificar(atrib, vit)
    t = tabela_atribuicao(atrib)
    grupos = {}
    for ag in AGENTES:
        a = t[t.agente == ag].reset_index(drop=True)
        grupos[ag] = pd.DataFrame({"id": a.id, "fase": a.fase, "x_rel": vit.loc[a.id, "x_rel"].to_numpy(),
                                   "y_rel": vit.loc[a.id, "y_rel"].to_numpy(), "sobr": vit.loc[a.id, "sobr"].to_numpy()})
    return grupos


def sequenciar(grupo, sementes=SEEDS):
    """Em cada socorrista: o AG da T4 ordena o grupo; vale a melhor de `sementes` execuções."""
    if len(grupo) <= 1:                     # nada a ordenar (a mutação do AG precisa de 2 vítimas)
        return grupo.id.tolist()
    C = grupo[["x_rel", "y_rel"]].to_numpy(float)
    s, f = grupo.sobr.to_numpy(float), grupo.fase.to_numpy()
    melhor = min((executar_ag(C, s, f, lam=LAMBDA, seed=sd, **AG_PARAMS) for sd in sementes),
                 key=lambda r: r["custo"])
    return grupo.id.iloc[melhor["perm"]].tolist()


def gravar_sequencias(plano, pasta):
    """cluster_<socorrista>.txt: as vítimas na ordem de socorro, um id por linha (o id é a linha do data.csv).
    É o formato que o data_vis_and_stats/plot_clusters_and_sequencing.py do VictSim3 lê."""
    os.makedirs(pasta, exist_ok=True)
    for ag, seqs in plano.items():
        with open(os.path.join(pasta, f"cluster_{ag}.txt"), "w") as f:
            f.write("".join(f"{s}\n" for s in seqs))
