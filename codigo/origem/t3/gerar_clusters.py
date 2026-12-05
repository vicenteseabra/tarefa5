# -*- coding: utf-8 -*-
"""História 6: roda o K-Means com a melhor parametrização (melhor_parametrizacao.json, história 5)
e salva cada cluster em saida/clusters/cluster_i.txt (i = 1..K), um id de vítima por linha."""
import json, shutil
import numpy as np
from sklearn.cluster import KMeans
from comum import *
from criterio import matriz_normalizada

if __name__ == "__main__":
    cfg = json.load(open(os.path.join(RAIZ, "saida", "melhor_parametrizacao.json")))
    X, _, v = matriz_normalizada()
    K = cfg["K"]
    rot = KMeans(K, n_init=10, random_state=SEED).fit_predict(X)   # mesmos parâmetros da história 5

    pasta = os.path.join(RAIZ, "saida", "clusters")
    shutil.rmtree(pasta, ignore_errors=True)
    os.makedirs(pasta)
    v = v.assign(cluster=rot + 1)
    v[["id", "cluster"]].to_csv(os.path.join(RAIZ, "saida", "rotulos_clusters.csv"), index=False)  # usado na história 7
    for i in range(1, K + 1):
        ids = v.loc[v["cluster"] == i, "id"].tolist()
        with open(os.path.join(pasta, f"cluster_{i}.txt"), "w") as f:
            f.write("\n".join(str(x) for x in ids) + "\n")
        print(f"cluster_{i}.txt: {len(ids)} vítimas")

    # validação: todo id aparece exatamente uma vez
    todos = [int(l) for i in range(1, K + 1) for l in open(os.path.join(pasta, f"cluster_{i}.txt")).read().split()]
    assert sorted(todos) == sorted(v["id"].tolist()) and len(todos) == len(set(todos)) == 410
    print("OK: 410 ids, sem repetição, nenhum faltando")
