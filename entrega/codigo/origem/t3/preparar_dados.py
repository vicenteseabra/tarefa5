# -*- coding: utf-8 -*-
"""História 1: lê o map.csv, extrai as vítimas (id != -1) e preenche tri e sobr
com os modelos treinados nas Tarefas 1 (classificador) e 2 (regressor)."""
import joblib
import pandas as pd
from comum import *

if __name__ == "__main__":
    mapa = pd.read_csv(MAP_CSV)
    v = mapa[mapa["id"] != -1].copy().reset_index(drop=True)
    print(f"Células: {len(mapa)} | vítimas: {len(v)} | ids únicos: {v['id'].nunique()}")

    X = v[FEATURES_MODELOS]
    v["tri"] = joblib.load(MODELO_TRI).predict(X).astype(int)
    v["sobr"] = joblib.load(MODELO_SOBR).predict(X)

    cols = ["id", "x_rel", "y_rel", "obst"] + FEATURES_MODELOS + ["gcs", "avpu", "tri", "sobr"]
    v[cols].to_csv(VITIMAS_CSV, index=False)
    print("tri (contagem):", v["tri"].value_counts().sort_index().to_dict())
    print(v["sobr"].describe().round(3).to_string())
    print("salvo em", VITIMAS_CSV)
