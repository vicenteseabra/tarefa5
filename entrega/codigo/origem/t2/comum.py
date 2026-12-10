# -*- coding: utf-8 -*-
"""Constantes e funções compartilhadas da Tarefa 2 (regressão de sobr)."""
import numpy as np
import pandas as pd
from sklearn.model_selection import KFold, cross_validate

SEED = 42
N_FOLDS = 3
CSV_TREINO = "datasets/vict/10000v/data.csv"
CSV_TESTE = "datasets/vict/1300v/data.csv"

# Requisito 2: gcs, avpu, tri e sobr NÃO podem ser entradas
FEATURES = ["idade", "fc", "fr", "pas", "spo2", "temp", "pr", "sg", "fx", "queim"]
ALVO = "sobr"


def carregar(csv):
    df = pd.read_csv(csv)
    return df[FEATURES].copy(), df[ALVO].copy()


def validacao_cruzada(modelo, X, y):
    """k-fold (mesmos folds para todos os modelos); MSE de treino e de validação por fold.
    O sklearn devolve -MSE; aqui já convertemos para MSE positivo. DPA = desvio padrão amostral (ddof=1)."""
    cv = KFold(n_splits=N_FOLDS, shuffle=True, random_state=SEED)
    r = cross_validate(modelo, X, y, cv=cv, scoring="neg_mean_squared_error",
                       return_train_score=True, n_jobs=1)
    treino = -np.asarray(r["train_score"])
    valid = -np.asarray(r["test_score"])
    dif = np.abs(treino - valid)
    return {
        "treino_folds": treino, "valid_folds": valid, "dif_folds": dif,
        "treino_media": treino.mean(), "treino_dpa": treino.std(ddof=1),
        "valid_media": valid.mean(), "valid_dpa": valid.std(ddof=1),
        "dif_media": dif.mean(), "dif_dpa": dif.std(ddof=1),
    }
