# -*- coding: utf-8 -*-
"""Etapas 2, 3 e 4 da Tarefa 2: CART e MLP regressores com validação cruzada (k=3, MSE)
no dataset de 10.000 vítimas. Salva resultados.json. NÃO usa o dataset de teste cego."""
import json, warnings
import numpy as np
from sklearn.tree import DecisionTreeRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from comum import *

warnings.filterwarnings("ignore")

HP_CART = {
    "U": dict(max_depth=1,    min_samples_leaf=1),
    "E": dict(max_depth=10,   min_samples_leaf=20),
    "O": dict(max_depth=None, min_samples_leaf=1),
}
# Fixos nas três redes: tanh, sgd, taxa de aprendizado 0.03, max_iter 1500
RN_FIXOS = dict(activation="tanh", solver="sgd", learning_rate_init=0.03, max_iter=1500, random_state=SEED)
HP_RN = {
    "U": dict(hidden_layer_sizes=(2,),         alpha=0.0001, tol=1e-7, n_iter_no_change=30),
    "E": dict(hidden_layer_sizes=(64, 64),     alpha=0.0001, tol=1e-7, n_iter_no_change=30),
    "O": dict(hidden_layer_sizes=(128, 128, 128), alpha=0.0, tol=0.0,  n_iter_no_change=100),
}


def criar_cart(hp):
    return DecisionTreeRegressor(random_state=SEED, **hp)


def criar_rn(hp):
    # StandardScaler dentro do pipeline: ajustado só com os dados de treino de cada fold
    return make_pipeline(StandardScaler(), MLPRegressor(**hp, **RN_FIXOS))


def rodar(nome, hps, criar, X, y):
    res = {}
    for k, hp in hps.items():
        res[k] = validacao_cruzada(criar(hp), X, y)
        r = res[k]
        print(f"\n[{nome} {k}] {hp}")
        print("  Treino    :", [f"{v:.6f}" for v in r["treino_folds"]], f"média={r['treino_media']:.6f} dpa={r['treino_dpa']:.6f}", flush=True)
        print("  Validação :", [f"{v:.6f}" for v in r["valid_folds"]], f"média={r['valid_media']:.6f} dpa={r['valid_dpa']:.6f}")
        print("  |Dif|     :", [f"{v:.6f}" for v in r["dif_folds"]], f"média={r['dif_media']:.6f} dpa={r['dif_dpa']:.6f}", flush=True)
    return res


def conv(d):
    return {k: (v.tolist() if isinstance(v, np.ndarray) else float(v)) for k, v in d.items()}


if __name__ == "__main__":
    X, y = carregar(CSV_TREINO)
    print(f"Dataset treino/validação: {X.shape}, folds={N_FOLDS}, features={FEATURES}")
    cart = rodar("CART", HP_CART, criar_cart, X, y)
    rn = rodar("RN", HP_RN, criar_rn, X, y)
    saida = {
        "cart": {k: conv(v) for k, v in cart.items()}, "rn": {k: conv(v) for k, v in rn.items()},
        "idade_media": float(X["idade"].mean()), "idade_dpa": float(X["idade"].std(ddof=1)),
    }
    tri = pd.read_csv(CSV_TREINO)["tri"].value_counts().sort_index()
    saida["n_por_classe"] = {int(k): int(v) for k, v in tri.items()}   # só contagem de rótulos para o relatório
    with open("resultados.json", "w") as f:
        json.dump(saida, f, indent=2)
    print("\nresultados.json salvo")
