# -*- coding: utf-8 -*-
"""Mapa fundido de uma config: confere a rodada contra saida/<config>/resultados.json, recalcula os números do item 3a e
desenha a figura do relatório.
Entrada: mapa_<config>.json, gerado por uma rodada da simulação (docs/rodar_mapa.py) numa CÓPIA do projeto.
Uso:  python mapa_fundido.py <mapa_config.json> <pasta_de_saida_da_figura>
Saídas: mapa_<config>.png (figura) e mapa_<config>_conferencia.txt (o que foi conferido e os números do 3a)."""
import json
import os
import statistics
import sys
from types import SimpleNamespace

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import Normalize
from matplotlib.lines import Line2D

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "codigo"))
from comum import ENV_DIR, NOMES_TRI, SAIDA, VICT_DATA                  # noqa: E402
from astar import AEstrela                                              # noqa: E402
from exp import setor                                                   # noqa: E402
from comum import N_EXPLORADORES                                        # noqa: E402

CUSTO_LINHA, CUSTO_DIAG, CUSTO_KIT = 1.0, 1.5, 1.0
COR_TRI = {0: "#2E9E4F", 1: "#F2C200", 2: "#D32F2F", 3: "#212121"}       # verde, amarelo, vermelho, preto
GRADE = 75


def carregar(arquivo):
    d = json.load(open(arquivo, encoding="utf-8"))
    base = tuple(d["base"])
    celulas = {tuple(map(int, k.split(","))): (v[0], v[1], None) for k, v in d["mapa"].items()}
    return d, base, celulas


def conferir(d, config):
    """A rodada refeita tem de reproduzir a que está em saida/: mesmas encontradas, salvas, custos e sequências."""
    ref = json.load(open(os.path.join(SAIDA, config, "resultados.json"), encoding="utf-8"))
    linhas = []
    def ok(nome, a, b):
        linhas.append(f"{'OK ' if a == b else 'DIF'} {nome}: refeita={a} | saida/={b}")
    ok("células do mapa fundido", len(d["mapa"]), ref["celulas_mapa"])
    for ag, a in ref["agentes"].items():
        r = d["resultados"]["agentes"][ag]
        ok(f"{ag} estado", r["estado"], a["estado"])
        ok(f"{ag} encontradas" if ag.startswith("EXP") else f"{ag} salvas", sorted(r["encontradas" if ag.startswith("EXP") else "salvas"]),
           sorted(a["encontradas" if ag.startswith("EXP") else "salvas"]))
        if ag.startswith("SOC"):
            ok(f"{ag} sequência", r["sequencia"], a["sequencia"])
            ok(f"{ag} custo A* (6 casas)", round(r["custo_trajeto"], 6), round(a["custo_trajeto"], 6))
    for i in range(1, 6):
        cluster = [int(x) for x in open(os.path.join(SAIDA, config, f"cluster_{i}.txt")).read().split()]
        ok(f"cluster_{i}.txt == sequência de SOC_{i}", cluster, d["resultados"]["agentes"][f"SOC_{i}"]["sequencia"])
    return linhas


def numeros_3a(d, celulas, base):
    """Os números da seção 3a que dependem do mapa fundido (custo A* base -> vítima, alcance, ordem gulosa)."""
    base = (0, 0)                      # o mapa e as vítimas do mestre estão em coordenadas relativas à base
    astar = AEstrela(SimpleNamespace(map_data=celulas), CUSTO_LINHA, CUSTO_DIAG)
    tlim = d["resultados"]["tlim_socorro"]
    pos = {int(s): tuple(v[0]) for s, v in d["vitimas"].items()}
    ida = {s: astar.caminho(base, p)[1] for s, p in pos.items()}
    volta = {s: astar.caminho(p, base)[1] for s, p in pos.items()}
    cabe = [s for s in pos if ida[s] + CUSTO_KIT + volta[s] <= tlim]
    res = {"n_encontradas": len(pos), "mediana_ida": statistics.median(ida.values()), "min_ida": min(ida.values()),
           "max_ida": max(ida.values()), "cabem_ida_e_volta": len(cabe)}

    def guloso(seqs):
        """Mesmas vítimas do socorrista, na ordem gulosa pelo custo A*: sempre a mais barata a partir da posição atual."""
        atual, gasto, feitas, livres = base, 0.0, [], set(seqs)
        while livres:
            cand = sorted(livres, key=lambda s: astar.caminho(atual, pos[s])[1])
            for s in cand:
                c = astar.caminho(atual, pos[s])[1]
                if gasto + c + CUSTO_KIT + volta[s] <= tlim - 1e-6:
                    gasto += c + CUSTO_KIT; atual = pos[s]; feitas.append(s); livres.discard(s); break
            else:
                break
        return feitas
    por_soc = {}
    for ag, a in d["resultados"]["agentes"].items():
        if ag.startswith("SOC"):
            por_soc[ag] = {"na_sequencia": len(a["sequencia"]), "salvas_ordem_atual": len(a["salvas"]), "salvas_gulosa": len(guloso(a["sequencia"]))}
    res["por_socorrista"] = por_soc
    res["total_ordem_atual"] = sum(v["salvas_ordem_atual"] for v in por_soc.values())
    res["total_gulosa"] = sum(v["salvas_gulosa"] for v in por_soc.values())
    return res


def desenhar(d, celulas, base, destino):
    config = d["config"]
    tri = pd.read_csv(VICT_DATA).tri
    vit_abs = [tuple(map(int, l.split(","))) for l in open(os.path.join(ENV_DIR, "env_victims.txt")).read().split()]
    obst = [tuple(map(float, l.split(","))) for l in open(os.path.join(ENV_DIR, "env_obst.txt")).read().split()]
    paredes = [(int(x), int(y)) for x, y, dif in obst if dif >= 100]

    encontradas = {int(s) for s in d["vitimas"]}
    salvas = {s for lst in d["salvou"].values() for s in lst}
    bx, by = base
    dif = np.full((GRADE, GRADE), np.nan)
    for (x, y), (v, _, _) in celulas.items():
        dif[by + y, bx + x] = v

    fig, ax = plt.subplots(figsize=(7.0, 7.4), dpi=200)
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(-0.5, GRADE - 0.5); ax.set_ylim(GRADE - 0.5, -0.5)
    ax.set_aspect("equal")
    ax.scatter([p[0] for p in paredes], [p[1] for p in paredes], s=3.2, marker="s", color="#D4D4D4", linewidths=0, zorder=1)
    img = ax.imshow(dif, cmap="Blues", norm=Normalize(0.3, 2.0), interpolation="nearest", zorder=2, alpha=0.95)
    nao = [i for i in range(len(vit_abs)) if i not in encontradas]
    ax.scatter([vit_abs[i][0] for i in nao], [vit_abs[i][1] for i in nao], s=5, color="#9A9A9A", linewidths=0, zorder=3)
    for grupo, marcador, tam in ((encontradas - salvas, "s", 22), (salvas, "o", 30)):
        for t in NOMES_TRI:
            ids = [i for i in grupo if tri[i] == t]
            ax.scatter([vit_abs[i][0] for i in ids], [vit_abs[i][1] for i in ids], s=tam, marker=marcador, color=COR_TRI[t],
                       edgecolors="#FFFFFF" if t == 3 else "#1A1A1A", linewidths=0.7, zorder=5)
    for i in range(N_EXPLORADORES):                   # fronteiras dos setores dos exploradores (exp.setor) e o nome de cada um
        inicio, largura = setor(i)
        for ang, raio in ((inicio, 2 * GRADE), (inicio + largura / 2, 9)):
            dx, dy = np.sin(np.radians(ang)), -np.cos(np.radians(ang))   # 0° = cima, sentido horário; y cresce para baixo
            if raio > 9:
                ax.plot([bx, bx + raio * dx], [by, by + raio * dy], ls=(0, (4, 3)), color="#6E6E6E", lw=0.8, zorder=4)
            else:
                ax.text(bx + raio * dx, by + raio * dy, f"EXP_{i + 1}", fontsize=6.5, color="#303030", ha="center", va="center",
                        zorder=7, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    ax.scatter([bx], [by], s=170, marker="*", color="#FFFFFF", edgecolors="#000000", linewidths=1.2, zorder=6)
    ax.annotate("Base (30, 40)", (bx, by), xytext=(bx - 17, by + 4.5), fontsize=8, color="#000000", zorder=7,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    ax.set_xticks(range(0, GRADE, 10)); ax.set_yticks(range(0, GRADE, 10))
    ax.tick_params(labelsize=8, colors="#404040", length=2)
    ax.grid(color="#EDEDED", linewidth=0.5, zorder=0); ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_color("#B0B0B0")
    ax.set_xlabel("x (coluna)", fontsize=9, color="#404040"); ax.set_ylabel("y (linha)", fontsize=9, color="#404040")

    leg = [Line2D([], [], marker="o", ls="", markerfacecolor=COR_TRI[t], markeredgecolor="#1A1A1A", markersize=7, label=f"{NOMES_TRI[t]} ({n})")
           for t, n in zip(NOMES_TRI, ("verde", "amarelo", "vermelho", "preto"))]
    leg += [Line2D([], [], marker="o", ls="", markerfacecolor="#FFFFFF", markeredgecolor="#1A1A1A", markersize=7, label=f"salva ({len(salvas)})"),
            Line2D([], [], marker="s", ls="", markerfacecolor="#FFFFFF", markeredgecolor="#1A1A1A", markersize=6.5, label=f"encontrada, não salva ({len(encontradas - salvas)})"),
            Line2D([], [], marker="o", ls="", markerfacecolor="#9A9A9A", markeredgecolor="#9A9A9A", markersize=3.5, label=f"não encontrada ({len(nao)})"),
            Line2D([], [], marker="s", ls="", markerfacecolor="#D4D4D4", markeredgecolor="#D4D4D4", markersize=4, label="parede do cenário"),
            Line2D([], [], ls=(0, (4, 3)), color="#6E6E6E", lw=0.8, label="fronteira dos setores")]
    ax.legend(handles=leg, loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=3, fontsize=7.5, frameon=False, handletextpad=0.3, columnspacing=1.2)
    cb = fig.colorbar(img, ax=ax, orientation="vertical", fraction=0.035, pad=0.02, shrink=0.55)
    cb.set_label("dificuldade da célula explorada", fontsize=8, color="#404040"); cb.ax.tick_params(labelsize=7.5, colors="#404040")
    fig.savefig(destino, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return {"paredes": len(paredes), "explorada": len(celulas), "encontradas": len(encontradas), "salvas": len(salvas)}


if __name__ == "__main__":
    arquivo, pasta = sys.argv[1], sys.argv[2]
    d, base, celulas = carregar(arquivo)
    config = d["config"]
    os.makedirs(pasta, exist_ok=True)
    conf = conferir(d, config)
    n3a = numeros_3a(d, celulas, base)
    info = desenhar(d, celulas, base, os.path.join(pasta, f"mapa_{config}.png"))
    texto = [f"Conferência da rodada refeita ({config}) contra saida/{config}/resultados.json:", *conf, "",
             "Números do item 3a recalculados sobre o mapa fundido:", json.dumps(n3a, ensure_ascii=False, indent=1), "",
             "Figura:", json.dumps(info)]
    open(os.path.join(pasta, f"mapa_{config}_conferencia.txt"), "w", encoding="utf-8").write("\n".join(texto) + "\n")
    print("\n".join(texto))
