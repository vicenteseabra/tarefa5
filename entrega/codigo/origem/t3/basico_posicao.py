# -*- coding: utf-8 -*-
"""História 2 (item 1 do relatório): K-Means usando APENAS a posição espacial (x_rel, y_rel), K = 2..12.
Tabela: K, SSE (raiz do erro quadrático = sqrt(inércia)) e coeficiente de silhueta; gráficos K x SSE e K x silhueta;
cotovelo pelo método da maior distância à reta que liga o primeiro e o último ponto da curva.
Coordenadas em células (mesma unidade nos dois eixos), por isso usadas sem padronização; a versão
padronizada é calculada só para conferir se o K escolhido muda."""
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
from comum import *


def varrer(X):
    lin = []
    for K in range(2, 13):
        km = KMeans(K, n_init=10, random_state=SEED).fit(X)
        lin.append({"K": K, "raiz_SSE": float(np.sqrt(km.inertia_)), "silhueta": float(silhouette_score(X, km.labels_))})
    return pd.DataFrame(lin)


def cotovelo(t):
    """K com maior distância à reta entre (K=2, SSE) e (K=12, SSE), eixos normalizados em [0,1]."""
    x = (t.K - t.K.min()) / (t.K.max() - t.K.min()); y = (t.raiz_SSE - t.raiz_SSE.min()) / (t.raiz_SSE.max() - t.raiz_SSE.min())
    p0 = np.array([x.iloc[0], y.iloc[0]]); u = np.array([x.iloc[-1], y.iloc[-1]]) - p0; u /= np.linalg.norm(u)
    d = [abs(u[0] * (b - p0[1]) - u[1] * (a - p0[0])) for a, b in zip(x, y)]
    return int(t.K.iloc[int(np.argmax(d))]), d


if __name__ == "__main__":
    v = carregar_vitimas()
    X = v[["x_rel", "y_rel"]].values
    t = varrer(X)
    k_cot, d = cotovelo(t)
    t["dist_reta"] = d
    t.to_csv(os.path.join(RAIZ, "saida", "basico_posicao.csv"), index=False)
    print(t.round(4).to_string(index=False))
    print(f"\nCotovelo (K com maior distância à reta): K={k_cot} | maior silhueta: K={int(t.K[t.silhueta.idxmax()])}")
    ts = varrer(StandardScaler().fit_transform(X))
    print(f"Conferência com coordenadas padronizadas: cotovelo K={cotovelo(ts)[0]} | maior silhueta K={int(ts.K[ts.silhueta.idxmax()])}")

    for col, nome, arq in (("raiz_SSE", "raiz(SSE)", "basico_k_sse.png"), ("silhueta", "coeficiente de silhueta", "basico_k_silhueta.png")):
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        ax.plot(t.K, t[col], "o-")
        if col == "raiz_SSE":
            ax.axvline(k_cot, ls="--", c="gray"); ax.annotate(f"cotovelo K={k_cot}", (k_cot, t.loc[t.K == k_cot, col].iloc[0]), xytext=(8, 8), textcoords="offset points")
        ax.set_xlabel("K"); ax.set_ylabel(nome); ax.set_title(f"K x {nome} (apenas posição)"); ax.set_xticks(range(2, 13)); ax.grid(alpha=.3)
        plt.tight_layout(); plt.savefig(os.path.join(RAIZ, "saida", arq), dpi=130); plt.close()
