# -*- coding: utf-8 -*-
"""Sequenciamento do socorro: atribui os clusters aos socorristas (atribuicao.py), roda o AG para cada socorrista
(melhor de 5 execuções independentes) e regrava as ordens de socorro em saida/sequencias/cluster_agN.txt
(um id por linha, na ordem de socorro)."""
import json, shutil
import numpy as np, pandas as pd
from comum import *
from atribuicao import atribuir, tabela_atribuicao
from ag import executar_ag, avaliar_rota

if __name__ == "__main__":
    cl, vit = carregar_clusters(), carregar_vitimas()
    atrib, prio = atribuir(cl, vit)
    t = tabela_atribuicao(atrib)
    pasta = os.path.join(SAIDA, "sequencias")
    shutil.rmtree(pasta, ignore_errors=True); os.makedirs(pasta)
    linhas, hists = [], {}
    for ag in sorted(atrib):
        a = t[t.agente == ag].reset_index(drop=True)
        C = vit.loc[a.id, ["x_rel", "y_rel"]].values.astype(float)
        s, f = vit.loc[a.id, "sobr"].values, a.fase.values
        runs = [executar_ag(C, s, f, lam=LAMBDA, seed=sd, **AG_PARAMS) for sd in SEEDS]
        melhor = min(runs, key=lambda r: r["custo"])
        perm = melhor["perm"]
        hists[ag] = melhor["hist"].tolist()
        ordem = a.iloc[perm].reset_index(drop=True)
        with open(os.path.join(pasta, f"cluster_ag{ag}.txt"), "w") as fh:
            fh.write("\n".join(str(i) for i in ordem.id) + "\n")
        P = C[perm]; seg = np.hypot(*np.diff(np.vstack([[0, 0], P, [0, 0]]), axis=0).T)
        ordem["pos"] = range(1, len(ordem) + 1)
        ordem["x_rel"], ordem["y_rel"] = P[:, 0], P[:, 1]
        ordem["tri"], ordem["sobr"] = vit.loc[ordem.id, "tri"].values, vit.loc[ordem.id, "sobr"].values
        ordem["dist_acum"] = np.cumsum(seg)[:-1]
        linhas.append(ordem)
        custos = [round(r["custo"], 2) for r in runs]
        print(f"socorrista {ag}: n={len(a)} custo por execução {custos} | melhor D={melhor['D']:.2f} L={melhor['L']:.2f} "
              f"({melhor['geracoes']} gerações)", flush=True)
    pd.concat(linhas).to_csv(os.path.join(SAIDA, "sequencias.csv"), index=False)
    json.dump(hists, open(os.path.join(SAIDA, "convergencia.json"), "w"))
    print("sequências gravadas em", pasta)
