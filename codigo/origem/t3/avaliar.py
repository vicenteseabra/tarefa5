# -*- coding: utf-8 -*-
"""Métricas de avaliação de um agrupamento (história 5)."""
import numpy as np
from sklearn.metrics import silhouette_samples


def avaliar(X, rotulos, N):
    """X: matriz normalizada; rotulos: -1 = ruído (DBSCAN); N: total de pontos originais de entrada.
    Silhueta de cada ponto -> silhueta global Sg (média). Pontos de ruído ficam fora do cálculo.
    Cobertura = (pontos não ruidosos) / N ; ScoreFinal = Sg x Cobertura.
    Se a silhueta é indefinida (< 2 clusters), Sg e score ficam NaN."""
    rotulos = np.asarray(rotulos)
    ok = rotulos != -1
    n_clusters = len(set(rotulos[ok].tolist()))
    cobertura = ok.sum() / N
    if n_clusters >= 2 and ok.sum() > n_clusters:
        sg = float(np.mean(silhouette_samples(X[ok], rotulos[ok])))
    else:
        sg = float("nan")
    return {"clusters": n_clusters, "ruido": int((~ok).sum()), "cobertura": float(cobertura),
            "sg": sg, "score": sg * cobertura}
