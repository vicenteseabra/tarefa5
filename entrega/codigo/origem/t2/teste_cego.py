# -*- coding: utf-8 -*-
"""Etapas 5 e 6: escolhe o melhor CART e a melhor RN (menor MSE médio de validação), retreina com TODAS as
10.000 amostras (sem validação cruzada/split) e avalia no teste cego (1300v). O teste só é lido aqui."""
import json, warnings
import joblib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error
from comum import *
from treinar_validar import HP_CART, HP_RN, RN_FIXOS, criar_cart

warnings.filterwarnings("ignore")


def melhor_por_validacao(res):
    """Critério: menor MSE médio de validação."""
    return min(res, key=lambda k: res[k]["valid_media"])


if __name__ == "__main__":
    with open("resultados.json") as f:
        res = json.load(f)
    mc, mr = melhor_por_validacao(res["cart"]), melhor_por_validacao(res["rn"])
    res["melhor_cart"], res["melhor_rn"] = mc, mr
    print(f"Melhor CART: {mc} | Melhor RN: {mr}", flush=True)

    # Retreino com as 10.000 amostras
    X, y = carregar(CSV_TREINO)
    cart = criar_cart(HP_CART[mc]).fit(X, y)
    scaler = StandardScaler().fit(X)
    rn = MLPRegressor(**HP_RN[mr], **RN_FIXOS).fit(scaler.transform(X), y)
    joblib.dump(cart, "melhor_cart.joblib")
    joblib.dump(rn, "melhor_rn.joblib")
    joblib.dump(scaler, "scaler.joblib")

    # Teste cego (somente aqui)
    Xt, yt = carregar(CSV_TESTE)
    pred = {"cart": cart.predict(Xt), "rn": rn.predict(scaler.transform(Xt))}
    T = {"n_teste": int(len(yt))}
    for k in pred:
        mse = float(mean_squared_error(yt, pred[k]))
        T[k] = {"mse": mse, "rmse": float(np.sqrt(mse))}
    # Ganho % somente para o melhor entre CART e RN
    for m in ("mse", "rmse"):
        c, r = T["cart"][m], T["rn"][m]
        if c < r:
            T["cart"]["ganho_" + m], T["rn"]["ganho_" + m] = (1 - c / r) * 100, None
        else:
            T["rn"]["ganho_" + m], T["cart"]["ganho_" + m] = (1 - r / c) * 100, None
    res["teste_cego"] = T
    print(json.dumps(T, indent=2))

    # Gráficos de dispersão real x predito (um por modelo)
    for k, nome in (("cart", f"CART ({mc})"), ("rn", f"RN ({mr})")):
        plt.figure(figsize=(5, 5))
        plt.scatter(yt, pred[k], s=8, alpha=0.4, color="tab:blue")
        plt.plot([0, 1], [0, 1], "r--", label="Predição perfeita")
        plt.xlabel("Valor real (sobr)"); plt.ylabel("Valor predito (sobr)")
        plt.title(f"Teste cego: {nome}  MSE={T[k]['mse']:.5f}")
        plt.xlim(0, 1); plt.ylim(0, 1); plt.grid(True); plt.legend(loc="upper left")
        plt.tight_layout(); plt.savefig(f"dispersao_{k}.png", dpi=150); plt.close()

    with open("resultados.json", "w") as f:
        json.dump(res, f, indent=2)
