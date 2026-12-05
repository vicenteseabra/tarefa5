# -*- coding: utf-8 -*-
"""História 4: evidências sobre a forma do espaço (x_rel, y_rel, sobr padronizados) para escolher o algoritmo.
 - gráfico de distância ao k-ésimo vizinho ordenada (joelho => separação nítida entre regiões densas e ruído)
 - mapa 2D de densidade espacial e histograma de sobr (bandas)"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.neighbors import NearestNeighbors
from comum import *
from criterio import matriz_normalizada

if __name__ == "__main__":
    X, _, v = matriz_normalizada()
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.5))
    for k in (3, 4, 7):   # k = min_samples - 1 (o próprio ponto conta em min_samples)
        d, _ = NearestNeighbors(n_neighbors=k + 1).fit(X).kneighbors(X)
        ax[0].plot(np.sort(d[:, k]), label=f"k={k} (min_samples={k+1})")
    ax[0].set_xlabel("pontos ordenados"); ax[0].set_ylabel("distância ao k-ésimo vizinho"); ax[0].legend()
    ax[0].set_title("Gráfico k-distância (espaço padronizado)")
    h = ax[1].hist2d(v.x_rel, v.y_rel, bins=15, cmap="viridis"); plt.colorbar(h[3], ax=ax[1])
    ax[1].set_xlabel("x_rel"); ax[1].set_ylabel("y_rel"); ax[1].set_title("Densidade espacial (vítimas por célula 5x5)")
    ax[2].hist(v.sobr, bins=40, color="gray"); ax[2].set_xlabel("sobr"); ax[2].set_title("Distribuição de sobr")
    plt.tight_layout(); plt.savefig(os.path.join(RAIZ, "saida", "forma_espaco.png"), dpi=120)

    H = np.histogram2d(v.x_rel, v.y_rel, bins=15)[0].ravel()
    H = H[H > 0]
    print(f"células 2D ocupadas: {len(H)}/225 | vítimas/célula ocupada: mediana={np.median(H):.0f} máx={H.max():.0f} (média {H.mean():.1f})")
    d, _ = NearestNeighbors(n_neighbors=5).fit(X).kneighbors(X)
    print("distância ao 4º vizinho (padronizado): ", np.percentile(d[:, 4], [10, 50, 90, 100]).round(3),
          "-> sem joelho nítido: crescimento contínuo")
