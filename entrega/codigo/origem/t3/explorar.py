import numpy as np, pandas as pd
from comum import *
v = carregar_vitimas()
print(v.groupby("tri")["sobr"].agg(["count","min","mean","max"]).round(3))
print(v.groupby("tri")["idade"].agg(["min","mean","max"]).round(1))
print("menores/iguais a 12 anos:", (v.idade<=12).sum(), "| >12:", (v.idade>12).sum())
print("x:", v.x_rel.min(), v.x_rel.max(), "y:", v.y_rel.min(), v.y_rel.max())
print(v[["x_rel","y_rel","sobr","tri","idade"]].corr().round(2))
# grade de densidade 10x10 por espaço
H,_,_ = np.histogram2d(v.x_rel, v.y_rel, bins=[8,8])
print(H.astype(int))
# distancia ao vizinho mais proximo no espaço
from sklearn.neighbors import NearestNeighbors
d,_ = NearestNeighbors(n_neighbors=2).fit(v[["x_rel","y_rel"]]).kneighbors(v[["x_rel","y_rel"]])
print("dist NN (celulas):", np.percentile(d[:,1],[10,50,90,100]).round(2))
