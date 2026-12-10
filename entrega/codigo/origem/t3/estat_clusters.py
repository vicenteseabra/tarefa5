import numpy as np, pandas as pd
from comum import *
v = carregar_vitimas().merge(pd.read_csv(os.path.join(RAIZ, "saida", "rotulos_clusters.csv")), on="id")
v["crianca"] = v.idade <= 12
g = v.groupby("cluster")
t = pd.DataFrame({
    "n": g.size(), "<=12": g.crianca.sum(), ">12": g.size() - g.crianca.sum(),
    "G": g.apply(lambda d: (d.tri == 0).sum()), "Y": g.apply(lambda d: (d.tri == 1).sum()),
    "R": g.apply(lambda d: (d.tri == 2).sum()), "B": g.apply(lambda d: (d.tri == 3).sum()),
    "sobr_med": g.sobr.mean().round(3), "x_med": g.x_rel.mean().round(1), "y_med": g.y_rel.mean().round(1),
    "x_dp": g.x_rel.std().round(1), "y_dp": g.y_rel.std().round(1),
    "dist_base_med": g.apply(lambda d: np.hypot(d.x_rel, d.y_rel).mean()).round(1),
})
print(t.to_string())
print("\ncrianças (<=12) por tri:", v[v.crianca].tri.value_counts().sort_index().to_dict(), "| total", v.crianca.sum())
print("idade max / min:", v.idade.max(), v.idade.min())
