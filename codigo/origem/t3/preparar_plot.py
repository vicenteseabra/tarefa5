# -*- coding: utf-8 -*-
"""História 7 (preparação): gera, no formato esperado pelo programa de plot do VictimSim
(tools/plot_2d_grid_with_clusters.py), os arquivos do ambiente e os clusters.
 - saida/plot/env/env_size.txt, env_walls.txt, env_victims.txt  (coordenadas absolutas = relativas + base)
 - saida/plot/clusters/cluster_i.txt  com linhas "id,x_rel,y_rel,sobr,rotulo"  (rotulo = 4 - tri; 1=crítico ... 4=estável)
Os cluster_i.txt de entrega (só ids) continuam em saida/clusters."""
import shutil
import pandas as pd
from comum import *

BASE = (30, 40)          # enunciado: Base 30,40
LARGURA, ALTURA = 75, 75  # enunciado: ambiente 75x75_410v
JANELA = 750             # tamanho da janela em pixels (escolha de exibição: 10 px por célula)

if __name__ == "__main__":
    mapa = pd.read_csv(MAP_CSV)
    v = carregar_vitimas()
    rot = pd.read_csv(os.path.join(RAIZ, "saida", "rotulos_clusters.csv"))
    v = v.merge(rot, on="id")

    pasta = os.path.join(RAIZ, "saida", "plot")
    shutil.rmtree(pasta, ignore_errors=True)
    os.makedirs(os.path.join(pasta, "env")); os.makedirs(os.path.join(pasta, "clusters"))

    with open(os.path.join(pasta, "env", "env_size.txt"), "w") as f:
        f.write(f"BASE {BASE[0]},{BASE[1]}\nGRID_WIDTH {LARGURA}\nGRID_HEIGHT {ALTURA}\n"
                f"WINDOW_WIDTH {JANELA}\nWINDOW_HEIGHT {JANELA}\nDELAY 0.0\n")
    paredes = mapa[mapa["obst"] == 100]
    with open(os.path.join(pasta, "env", "env_walls.txt"), "w") as f:
        for x, y in zip(paredes.x_rel, paredes.y_rel):
            f.write(f"{x + BASE[0]},{y + BASE[1]}\n")
    with open(os.path.join(pasta, "env", "env_victims.txt"), "w") as f:
        for x, y in zip(v.x_rel, v.y_rel):
            f.write(f"{x + BASE[0]},{y + BASE[1]}\n")

    v["rotulo"] = 4 - v["tri"]
    for i, g in v.groupby("cluster"):
        with open(os.path.join(pasta, "clusters", f"cluster_{i}.txt"), "w") as f:
            for _, r in g.sort_values("id").iterrows():
                f.write(f"{int(r.id)},{int(r.x_rel)},{int(r.y_rel)},{r.sobr:.4f},{int(r.rotulo)}\n")
    print(f"paredes={len(paredes)} vítimas={len(v)} clusters={v.cluster.nunique()} -> {pasta}")
    print("limites absolutos: x", (v.x_rel + BASE[0]).min(), (v.x_rel + BASE[0]).max(), "y", (v.y_rel + BASE[1]).min(), (v.y_rel + BASE[1]).max())
