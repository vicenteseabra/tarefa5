# -*- coding: utf-8 -*-
"""Resultados do sequenciamento: validação independente das sequências, Tabela 1 (itens 3 e 4 do relatório),
comparação com baselines e figuras (rotas no mapa e convergência do AG)."""
import json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from comum import *
from atribuicao import atribuir, tabela_atribuicao
from ag import vizinho_mais_proximo, _reparar, avaliar_rota

COR_TRI = {0: "#1F8F55", 1: "#F0B429", 2: "#D8352A", 3: "#101B26"}


def distancia_trajeto(pontos):
    """soma das distâncias euclidianas base -> p1 -> ... -> pn -> base (sem considerar obstáculos)"""
    rota = [(0.0, 0.0)] + [tuple(p) for p in pontos] + [(0.0, 0.0)]
    return sum(dist_euclidiana(a, b) for a, b in zip(rota[:-1], rota[1:]))


if __name__ == "__main__":
    cl, vit = carregar_clusters(), carregar_vitimas()
    atrib, _ = atribuir(cl, vit)
    t = tabela_atribuicao(atrib)
    fase = dict(zip(t.id, t.fase))
    rng = np.random.default_rng(SEED)

    linhas, rotas = [], {}
    for ag in sorted(atrib):
        ids = [int(l) for l in open(os.path.join(SAIDA, "sequencias", f"cluster_ag{ag}.txt")).read().split()]
        d = vit.loc[ids]
        # ---- validações independentes ----
        assert sorted(ids) == sorted(t[t.agente == ag].id.tolist()), "sequência não contém exatamente as vítimas do agente"
        assert len(set(ids)) == len(ids)
        if ag in AGENTES_RESTRITOS:
            assert (d.idade > IDADE_CRIANCA).all(), "criança com agente restrito"
        assert [fase[i] for i in ids] == sorted(fase[i] for i in ids), "fase 1 deve vir antes da fase 2"
        pts = d[["x_rel", "y_rel"]].values
        D = distancia_trajeto(pts)
        rotas[ag] = (ids, pts)
        # ---- baselines (mesmas vítimas, mesma restrição de fase) ----
        C, s, f = pts.astype(float), d.sobr.values, np.array([fase[i] for i in ids])
        aleat = np.mean([distancia_trajeto(C[_reparar(rng.permutation(len(C)), f)]) for _ in range(500)])
        nn = distancia_trajeto(C[vizinho_mais_proximo(C, f)])
        linhas.append({"Seq.": ag, "Agente": ag, "VD": int((d.tri == 0).sum()), "AM": int((d.tri == 1).sum()),
                       "VM": int((d.tri == 2).sum()), "PR": int((d.tri == 3).sum()), "Total": len(d), "Distancia": D,
                       "sobr_media": d.sobr.mean(), "sobr_dp": d.sobr.std(ddof=1), "aleatoria": aleat, "vizinho_proximo": nn})
    T = pd.DataFrame(linhas)
    assert T.Total.sum() == 410
    T.to_csv(os.path.join(SAIDA, "tabela1_resultados.csv"), index=False)
    pd.set_option("display.width", 200)
    print(T.round(4).to_string(index=False))
    print(f"\nTotal de vítimas: média {T.Total.mean():.2f} ± {T.Total.std(ddof=1):.2f} | Distância: média {T.Distancia.mean():.2f} ± {T.Distancia.std(ddof=1):.2f}"
          f" | soma das distâncias {T.Distancia.sum():.2f}")
    print("redução vs aleatória:", ((1 - T.Distancia / T.aleatoria) * 100).round(1).tolist(), "% | vs vizinho mais próximo:",
          ((1 - T.Distancia / T.vizinho_proximo) * 100).round(1).tolist(), "%")

    # ---- figura: rotas + convergência ----
    mapa = pd.read_csv(os.path.join(DADOS, "map.csv"))
    par = mapa[mapa.obst == 100]
    hist = json.load(open(os.path.join(SAIDA, "convergencia.json")))
    fig, axs = plt.subplots(2, 3, figsize=(13, 8.4))
    for ax, ag in zip(axs.ravel()[:5], sorted(rotas)):
        ids, pts = rotas[ag]
        ax.scatter(par.x_rel, par.y_rel, marker="s", s=7, c="#BFC6CE", linewidths=0)
        xs, ys = [0] + list(pts[:, 0]) + [0], [0] + list(pts[:, 1]) + [0]
        ax.plot(xs, ys, "-", c="#1D4E89", lw=0.9, alpha=.8, zorder=2)
        tri = vit.loc[ids, "tri"].values
        ax.scatter(pts[:, 0], pts[:, 1], c=[COR_TRI[k] for k in tri], s=22, edgecolors="white", linewidths=.5, zorder=3)
        ax.scatter([0], [0], marker="*", s=220, c="#F0B429", edgecolors="#101B26", zorder=4)
        ax.set_title(f"Socorrista {ag}: {len(ids)} vítimas, distância {T.Distancia[T.Agente == ag].iloc[0]:.1f}", fontsize=11)
        ax.set_xlim(-32, 46); ax.set_ylim(-40, 36); ax.set_aspect("equal"); ax.tick_params(labelsize=8)
    ax = axs.ravel()[5]
    for ag, h in hist.items():
        h = np.array(h); ax.plot(h / h[-1], label=f"socorrista {ag}")
    ax.set_title("Convergência do AG (custo / custo final)", fontsize=11); ax.set_xlabel("geração"); ax.legend(fontsize=8); ax.grid(alpha=.3); ax.set_ylim(0.98, 1.25)
    plt.tight_layout(); plt.savefig(os.path.join(SAIDA, "rotas_convergencia.png"), dpi=130)
    print("figura salva")
