# -*- coding: utf-8 -*-
"""Parametrização do AG: (a) compara 3 configurações do AG; (b) estuda o peso lam entre distância e prioridade;
(c) baselines (permutação aleatória e vizinho mais próximo). Tudo nos dois maiores sequenciamentos (socorristas 1 e 2)."""
import time
import numpy as np, pandas as pd
from comum import *
from atribuicao import atribuir, tabela_atribuicao
from ag import executar_ag, avaliar_rota, vizinho_mais_proximo, _reparar

SEEDS = [42, 43, 44, 45, 46]
CONFIGS = {"A": dict(pop=50, pc=0.8, pm=0.1, geracoes=300),
           "B": dict(pop=100, pc=0.9, pm=0.2, geracoes=500),
           "C": dict(pop=200, pc=0.9, pm=0.3, geracoes=500)}
LAMBDAS = [0.0, 0.5, 1.0, 2.0, 5.0]


def dados_agente(ag, t, vit):
    a = t[t.agente == ag]
    C = vit.loc[a.id, ["x_rel", "y_rel"]].values.astype(float)
    return a.id.values, C, vit.loc[a.id, "sobr"].values, a.fase.values, vit.loc[a.id, "tri"].values


def pos_critica(perm, tri):
    """posição relativa média (0 = início, 1 = fim) das vítimas R e B (tri 2 e 3) na sequência."""
    pos = np.empty(len(perm)); pos[perm] = np.arange(len(perm)) / max(len(perm) - 1, 1)
    return float(pos[tri >= 2].mean())


if __name__ == "__main__":
    cl, vit = carregar_clusters(), carregar_vitimas()
    t = tabela_atribuicao(atribuir(cl, vit)[0])
    rng = np.random.default_rng(SEED)

    linhas = []
    for ag in (1, 2):
        ids, C, s, f, tri = dados_agente(ag, t, vit)
        rand = [avaliar_rota(C, s, _reparar(rng.permutation(len(C)), f), 1.0) for _ in range(500)]
        nn = vizinho_mais_proximo(C, f)
        c, D, L = avaliar_rota(C, s, nn, 1.0)
        linhas.append({"agente": ag, "n": len(ids), "base": "aleatória (média de 500)", "D": np.mean([r[1] for r in rand]), "L": np.mean([r[2] for r in rand]), "pos_critica": 0.5})
        linhas.append({"agente": ag, "n": len(ids), "base": "vizinho mais próximo", "D": D, "L": L, "pos_critica": pos_critica(nn, tri)})
    pd.DataFrame(linhas).to_csv(os.path.join(SAIDA, "baselines.csv"), index=False)
    print(pd.DataFrame(linhas).round(2).to_string(index=False), flush=True)

    # (a) configurações (lam = 1)
    linhas = []
    for nome, cfg in CONFIGS.items():
        for ag in (1, 2):
            ids, C, s, f, tri = dados_agente(ag, t, vit)
            for sd in SEEDS:
                t0 = time.time(); r = executar_ag(C, s, f, lam=1.0, seed=sd, **cfg)
                linhas.append({"config": nome, **cfg, "agente": ag, "seed": sd, "custo": r["custo"], "D": r["D"], "L": r["L"],
                               "geracoes_usadas": r["geracoes"], "tempo_s": time.time() - t0})
        print("config", nome, "ok", flush=True)
    a = pd.DataFrame(linhas); a.to_csv(os.path.join(SAIDA, "param_ag_runs.csv"), index=False)
    resumo = a.groupby(["config", "agente"]).agg(custo_med=("custo", "mean"), custo_dp=("custo", "std"), melhor=("custo", "min"),
                                                 tempo_med=("tempo_s", "mean")).reset_index()
    resumo.to_csv(os.path.join(SAIDA, "param_ag.csv"), index=False)
    print(resumo.round(3).to_string(index=False), flush=True)
    melhor_cfg = a.groupby("config").custo.mean().idxmin()
    print("melhor configuração (menor custo médio):", melhor_cfg, flush=True)

    # (b) peso lam com a melhor configuração
    linhas = []
    for lam in LAMBDAS:
        for ag in (1, 2):
            ids, C, s, f, tri = dados_agente(ag, t, vit)
            for sd in SEEDS:
                r = executar_ag(C, s, f, lam=lam, seed=sd, **CONFIGS[melhor_cfg])
                linhas.append({"lam": lam, "agente": ag, "seed": sd, "D": r["D"], "L": r["L"], "pos_critica": pos_critica(r["perm"], tri)})
        print("lam", lam, "ok", flush=True)
    b = pd.DataFrame(linhas); b.to_csv(os.path.join(SAIDA, "param_lambda_runs.csv"), index=False)
    res = b.groupby(["lam", "agente"]).agg(D=("D", "mean"), L=("L", "mean"), pos_critica=("pos_critica", "mean")).reset_index()
    res.to_csv(os.path.join(SAIDA, "param_lambda.csv"), index=False)
    print(res.round(3).to_string(index=False))
