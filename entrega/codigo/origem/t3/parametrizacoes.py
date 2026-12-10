# -*- coding: utf-8 -*-
"""História 5: compara 3 parametrizações do algoritmo escolhido (K-Means -> Tabela 2) e escolhe a melhor.
Como evidência para a justificativa do algoritmo (2.3), também roda 3 parametrizações de DBSCAN (Tabela 1).
Métricas: SSE = RAIZ do erro quadrático; silhueta global Sg; Cobertura; ScoreFinal = Sg x Cobertura."""
import json, numpy as np, pandas as pd
from sklearn.cluster import KMeans, DBSCAN
from comum import *
from criterio import matriz_normalizada
from avaliar import avaliar

# Parametrizações (editar aqui). K=5: nº de socorristas do enunciado; K=7: cotovelo e máx. silhueta da
# varredura K=2..12 (varredura_k.py); K=10: valor maior, referência de sobre-segmentação.
PAR_KMEANS = {1: 5, 2: 7, 3: 10}
# DBSCAN: eps = percentis 50/75/90 da distância ao (min_samples-1)-ésimo vizinho (gráfico k-distância)
PAR_DBSCAN = {1: (0.4, 4), 2: (0.5, 4), 3: (0.6, 4)}

if __name__ == "__main__":
    X, _, v = matriz_normalizada()
    N = len(X)

    lin = []
    for par, K in PAR_KMEANS.items():
        km = KMeans(K, n_init=10, random_state=SEED).fit(X)
        a = avaliar(X, km.labels_, N)
        lin.append({"PAR": par, "K": K, "raiz_SSE": float(np.sqrt(km.inertia_)), "silhueta": a["sg"],
                    "cobertura": a["cobertura"], "score_final": a["score"]})
    t2 = pd.DataFrame(lin)
    print("Tabela 2 — K-Means (SSE = raiz)\n", t2.round(4).to_string(index=False))

    lin = []
    for par, (eps, ms) in PAR_DBSCAN.items():
        lab = DBSCAN(eps=eps, min_samples=ms).fit_predict(X)
        a = avaliar(X, lab, N)
        lin.append({"PAR": par, "eps": eps, "min_samples": ms, "clusters": a["clusters"], "ruido": a["ruido"],
                    "cobertura": a["cobertura"], "silhueta_global": a["sg"], "score_final": a["score"]})
    t1 = pd.DataFrame(lin)
    print("\nTabela 1 — DBSCAN (evidência)\n", t1.round(4).to_string(index=False))

    melhor = t2.loc[t2["score_final"].idxmax()]
    print(f"\nMelhor K-Means (maior score final): PAR {int(melhor.PAR)} (K={int(melhor.K)}), score={melhor.score_final:.4f}")
    t2.to_csv(os.path.join(RAIZ, "saida", "tabela2_kmeans.csv"), index=False)
    t1.to_csv(os.path.join(RAIZ, "saida", "tabela1_dbscan.csv"), index=False)
    json.dump({"algoritmo": "kmeans", "K": int(melhor.K), "par": int(melhor.PAR)},
              open(os.path.join(RAIZ, "saida", "melhor_parametrizacao.json"), "w"))
