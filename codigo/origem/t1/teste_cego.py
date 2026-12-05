# -*- coding: utf-8 -*-
"""Etapa 5: retreina o melhor CART e a melhor RN com TODAS as 10.000 amostras (sem validação cruzada/split)
e avalia no teste cego (1300v). O dataset de teste só é lido aqui."""
import json, warnings
import joblib
from sklearn.metrics import (precision_score, recall_score, f1_score, accuracy_score,
                             confusion_matrix, classification_report)
from comum import *
from treinar_validar import HP_CART, HP_RN, criar_cart, criar_rn

warnings.filterwarnings("ignore")

if __name__ == "__main__":
    with open("resultados.json") as f:
        res = json.load(f)
    mc, mr = res["melhor_cart"], res["melhor_rn"]

    X, y = carregar(CSV_TREINO)
    cart = criar_cart(HP_CART[mc]).fit(X, y)   # fit com as 10.000 amostras
    rn = criar_rn(HP_RN[mr]).fit(X, y)
    joblib.dump(cart, "melhor_cart.joblib")
    joblib.dump(rn, "melhor_rn.joblib")

    Xt, yt = carregar(CSV_TESTE)               # teste cego: usado somente aqui
    saida = {"n_teste": int(len(yt)), "n_teste_por_classe": {int(k): int(v) for k, v in yt.value_counts().sort_index().items()}}
    for nome, m in (("cart", cart), ("rn", rn)):
        p = m.predict(Xt)
        saida[nome] = {
            "precisao_macro": float(precision_score(yt, p, average="macro")),
            "recall_macro": float(recall_score(yt, p, average="macro")),
            "f1_macro": float(f1_score(yt, p, average="macro")),
            "acuracia": float(accuracy_score(yt, p)),
            "matriz_confusao": confusion_matrix(yt, p, labels=[0, 1, 2, 3]).tolist(),
        }
        print(f"\n=== {nome.upper()} (modelo {mc if nome == 'cart' else mr}) ===")
        print(classification_report(yt, p, target_names=["G", "Y", "R", "B"], digits=4))
        print(confusion_matrix(yt, p, labels=[0, 1, 2, 3]))
    res["teste_cego"] = saida
    with open("resultados.json", "w") as f:
        json.dump(res, f, indent=2)
