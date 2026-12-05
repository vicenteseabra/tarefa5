# -*- coding: utf-8 -*-
"""Complemento do estudo de lam: socorristas 3, 4 e 5 (clusters críticos, onde a diferença de sobr entre vítimas é maior)."""
import numpy as np, pandas as pd
from comum import *
from atribuicao import atribuir, tabela_atribuicao
from ag import executar_ag
from experimentos import dados_agente, pos_critica, CONFIGS, LAMBDAS, SEEDS

if __name__ == "__main__":
    cl, vit = carregar_clusters(), carregar_vitimas()
    t = tabela_atribuicao(atribuir(cl, vit)[0])
    linhas = []
    for lam in LAMBDAS:
        for ag in (3, 4, 5):
            ids, C, s, f, tri = dados_agente(ag, t, vit)
            for sd in SEEDS:
                r = executar_ag(C, s, f, lam=lam, seed=sd, **CONFIGS["C"])
                linhas.append({"lam": lam, "agente": ag, "seed": sd, "D": r["D"], "L": r["L"], "pos_critica": pos_critica(r["perm"], tri)})
    b = pd.DataFrame(linhas)
    res = b.groupby(["lam", "agente"]).agg(D=("D", "mean"), L=("L", "mean"), pos_critica=("pos_critica", "mean")).reset_index()
    res.to_csv(os.path.join(SAIDA, "param_lambda_restritos.csv"), index=False)
    print(res.round(3).to_string(index=False))
