# -*- coding: utf-8 -*-
"""Apoio à escolha dos K da história 5: K-Means com K = 2..12 sobre (x_rel, y_rel, sobr) padronizados.
SSE reportado como RAIZ do erro quadrático (sqrt da inércia), como pedido no enunciado (item 1.1)."""
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from comum import *
from criterio import matriz_normalizada
from avaliar import avaliar

if __name__ == "__main__":
    X, _, v = matriz_normalizada()
    N = len(X)
    linhas = []
    for K in range(2, 13):
        km = KMeans(K, n_init=10, random_state=SEED).fit(X)
        a = avaliar(X, km.labels_, N)
        linhas.append({"K": K, "raiz_SSE": float(np.sqrt(km.inertia_)), "silhueta": a["sg"]})
    t = pd.DataFrame(linhas)
    t.to_csv(os.path.join(RAIZ, "saida", "varredura_k.csv"), index=False)
    print(t.round(4).to_string(index=False))
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].plot(t.K, t.raiz_SSE, "o-"); ax[0].set_xlabel("K"); ax[0].set_ylabel("raiz(SSE)"); ax[0].set_title("K x raiz(SSE)")
    ax[1].plot(t.K, t.silhueta, "o-"); ax[1].set_xlabel("K"); ax[1].set_ylabel("silhueta"); ax[1].set_title("K x silhueta")
    plt.tight_layout(); plt.savefig(os.path.join(RAIZ, "saida", "varredura_k.png"), dpi=120)
