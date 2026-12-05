# -*- coding: utf-8 -*-
"""Etapas 2, 3 e 4 da Tarefa 1: CART e MLP com validação cruzada (k=3, f1 macro) no dataset de 10.000 vítimas.
Salva resultados.json (usado no teste cego e no relatório). NÃO usa o dataset de teste cego."""
import json, warnings
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from comum import *

warnings.filterwarnings("ignore")

HP_CART = {
    "U": dict(criterion="entropy", max_depth=2,    min_samples_leaf=50),
    "E": dict(criterion="entropy", max_depth=8,    min_samples_leaf=5),
    "O": dict(criterion="entropy", max_depth=None, min_samples_leaf=1),
}
HP_RN = {
    "U": dict(hidden_layer_sizes=(2,)),
    "E": dict(hidden_layer_sizes=(10,) * 7),
    "O": dict(hidden_layer_sizes=(128, 128, 128)),
}
RN_FIXOS = dict(activation="tanh", solver="sgd", learning_rate_init=0.03, max_iter=1000, random_state=SEED)


def criar_cart(hp):
    return DecisionTreeClassifier(random_state=SEED, **hp)
3

def criar_rn(hp):
    # StandardScaler dentro do pipeline: é ajustado só com os dados de treino de cada fold
    return make_pipeline(StandardScaler(), MLPClassifier(**hp, **RN_FIXOS))


def rodar(nome, hps, criar, X, y):
    res = {}
    for k, hp in hps.items():
        res[k] = validacao_cruzada(criar(hp), X, y)
        r = res[k]
        print(f"\n[{nome} {k}] {hp}")
        print("  Treino    :", [f"{v:.5f}" for v in r["treino_folds"]], f"média={r['treino_media']:.5f} dpa={r['treino_dpa']:.5f}")
        print("  Validação :", [f"{v:.5f}" for v in r["valid_folds"]], f"média={r['valid_media']:.5f} dpa={r['valid_dpa']:.5f}")
        print("  |Dif|     :", [f"{v:.5f}" for v in r["dif_folds"]], f"média={r['dif_media']:.5f} dpa={r['dif_dpa']:.5f}")
    return res


if __name__ == "__main__":
    X, y = carregar(CSV_TREINO)
    print(f"Dataset treino/validação: {X.shape}, folds={N_FOLDS}, features={FEATURES}")
    cart = rodar("CART", HP_CART, criar_cart, X, y)
    rn = rodar("RN", HP_RN, criar_rn, X, y)
    melhor_cart, melhor_rn = escolher_melhor(cart), escolher_melhor(rn)
    print(f"\nMelhor CART: {melhor_cart} | Melhor RN: {melhor_rn}")

    def conv(d):
        return {k: (v.tolist() if isinstance(v, np.ndarray) else float(v)) for k, v in d.items()}

    saida = {
        "cart": {k: conv(v) for k, v in cart.items()}, "rn": {k: conv(v) for k, v in rn.items()},
        "melhor_cart": melhor_cart, "melhor_rn": melhor_rn,
        "n_por_classe": {int(k): int(v) for k, v in y.value_counts().sort_index().items()},
        "idade_media": float(X["idade"].mean()), "idade_dpa": float(X["idade"].std(ddof=1)),
    }
    with open("resultados.json", "w") as f:
        json.dump(saida, f, indent=2)
