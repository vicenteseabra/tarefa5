# -*- coding: utf-8 -*-
"""Constantes e funções compartilhadas da Tarefa 1."""
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, cross_validate

SEED = 42
N_FOLDS = 3
CSV_TREINO = "datasets/vict/10000v/data.csv"
CSV_TESTE = "datasets/vict/1300v/data.csv"

# Requisito 1: gcs, avpu, tri e sobr NÃO podem ser entradas
FEATURES = ["idade", "fc", "fr", "pas", "spo2", "temp", "pr", "sg", "fx", "queim"]
ALVO = "tri"


def carregar(csv):
    df = pd.read_csv(csv)
    return df[FEATURES].copy(), df[ALVO].copy()


def validacao_cruzada(modelo, X, y):
    """k-fold estratificado (mesmos folds para todos os modelos); score = f1 macro."""
    cv = StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=SEED)
    r = cross_validate(modelo, X, y, cv=cv, scoring="f1_macro",
                       return_train_score=True, n_jobs=1)
    treino = np.asarray(r["train_score"])
    valid = np.asarray(r["test_score"])
    dif = np.abs(treino - valid)
    return {
        "treino_folds": treino, "valid_folds": valid, "dif_folds": dif,
        "treino_media": treino.mean(), "treino_dpa": treino.std(),
        "valid_media": valid.mean(), "valid_dpa": valid.std(),
        "dif_media": dif.mean(), "dif_dpa": dif.std(),
    }


def escolher_melhor(resultados, margem=0.005):
    """Critério do notebook de exemplo: candidatos com F1 de validação a até `margem` do máximo;
    desempate por 1) menor dpa de validação, 2) menor média |treino-validação|, 3) maior F1 de validação."""
    max_f1 = max(r["valid_media"] for r in resultados.values())
    cands = {k: r for k, r in resultados.items() if r["valid_media"] >= max_f1 - margem}
    return sorted(cands, key=lambda k: (cands[k]["valid_dpa"], cands[k]["dif_media"], -cands[k]["valid_media"]))[0]
