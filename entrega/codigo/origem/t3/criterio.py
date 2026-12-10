# -*- coding: utf-8 -*-
"""História 3: monta a matriz de entrada do clustering (x_rel, y_rel, sobr) PADRONIZADA
(StandardScaler: média 0, desvio 1) e plota a nuvem de pontos (3 características)."""
import numpy as np, joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from comum import *

CORES_TRI = {0: "green", 1: "gold", 2: "red", 3: "black"}
NOMES_TRI = {0: "G", 1: "Y", 2: "R", 3: "B"}


def matriz_normalizada(v=None):
    """Devolve (X padronizada, scaler, dataframe de vítimas). Mesma função é usada nas histórias seguintes."""
    v = carregar_vitimas() if v is None else v
    sc = StandardScaler().fit(v[FEATURES_CLUSTER])
    return sc.transform(v[FEATURES_CLUSTER]), sc, v


if __name__ == "__main__":
    X, sc, v = matriz_normalizada()
    print("antes   :", v[FEATURES_CLUSTER].agg(["min", "max", "mean", "std"]).round(3).to_string())
    print("depois  : média", X.mean(axis=0).round(6), "dp", X.std(axis=0).round(6))
    joblib.dump(sc, os.path.join(RAIZ, "saida", "scaler_cluster.joblib"))

    fig = plt.figure(figsize=(14, 6))
    ax = fig.add_subplot(1, 2, 1, projection="3d")
    for t, c in CORES_TRI.items():
        m = v["tri"] == t
        ax.scatter(v.x_rel[m], v.y_rel[m], v.sobr[m], c=c, s=14, label=f"tri {NOMES_TRI[t]}")
    ax.set_xlabel("x_rel"); ax.set_ylabel("y_rel"); ax.set_zlabel("sobr"); ax.legend()
    ax.set_title("Nuvem de pontos (dados originais)")
    ax = fig.add_subplot(1, 2, 2, projection="3d")
    for t, c in CORES_TRI.items():
        m = (v["tri"] == t).values
        ax.scatter(X[m, 0], X[m, 1], X[m, 2], c=c, s=14)
    ax.set_xlabel("x_rel (padr.)"); ax.set_ylabel("y_rel (padr.)"); ax.set_zlabel("sobr (padr.)")
    ax.set_title("Nuvem de pontos (padronizada)")
    plt.tight_layout()
    plt.savefig(os.path.join(RAIZ, "saida", "nuvem_pontos_3d.png"), dpi=130)

    fig, axs = plt.subplots(1, 3, figsize=(16, 5))
    pares = [(0, 1), (0, 2), (1, 2)]
    for ax, (i, j) in zip(axs, pares):
        for t, c in CORES_TRI.items():
            m = (v["tri"] == t).values
            ax.scatter(X[m, i], X[m, j], c=c, s=12)
        ax.set_xlabel(FEATURES_CLUSTER[i] + " (padr.)"); ax.set_ylabel(FEATURES_CLUSTER[j] + " (padr.)")
    plt.tight_layout()
    plt.savefig(os.path.join(RAIZ, "saida", "nuvem_pontos_projecoes.png"), dpi=110)
    print("figuras salvas")
