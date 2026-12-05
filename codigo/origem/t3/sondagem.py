import numpy as np, warnings
from sklearn.cluster import DBSCAN, KMeans
from sklearn.metrics import silhouette_score
from sklearn.neighbors import NearestNeighbors
from criterio import matriz_normalizada
warnings.filterwarnings("ignore")
X, sc, v = matriz_normalizada()
N = len(X)
for k in (3, 4, 5, 6, 8):
    d, _ = NearestNeighbors(n_neighbors=k+1).fit(X).kneighbors(X)
    print(f"k={k} dist k-esimo vizinho percentis 10/50/75/90/95/100:", np.percentile(d[:, k], [10, 50, 75, 90, 95, 100]).round(3))
print("\nDBSCAN sondagem (eps x min_samples): [clusters, ruido, silh sem ruido]")
for ms in (4, 5, 8):
    for eps in (0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5):
        lab = DBSCAN(eps=eps, min_samples=ms).fit_predict(X)
        nc = len(set(lab)) - (1 if -1 in lab else 0); nr = int((lab == -1).sum())
        s = silhouette_score(X[lab != -1], lab[lab != -1]) if nc >= 2 else float("nan")
        print(f"  ms={ms} eps={eps}: clusters={nc} ruido={nr} silh={s:.3f}")
print("\nK-Means (3 features):")
for K in (2,3,4,5,6,8,10,12):
    km = KMeans(K, n_init=10, random_state=42).fit(X)
    print(f"  K={K} inercia={km.inertia_:.1f} silh={silhouette_score(X, km.labels_):.3f}")
