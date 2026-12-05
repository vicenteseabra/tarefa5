# -*- coding: utf-8 -*-
"""Constantes e funções compartilhadas da Tarefa 3 (clustering de vítimas)."""
import os
import pandas as pd

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MAP_CSV = os.path.join(RAIZ, "dados", "map.csv")
VITIMAS_CSV = os.path.join(RAIZ, "saida", "vitimas.csv")   # gerado pela história 1
MODELO_TRI = os.path.join(RAIZ, "modelos", "tri_cart.joblib")     # classificador da Tarefa 1 (CART)
MODELO_SOBR = os.path.join(RAIZ, "modelos", "sobr_cart.joblib")   # regressor da Tarefa 2 (CART)

SEED = 42
# Mesmas entradas dos modelos das Tarefas 1 e 2 (gcs, avpu, tri e sobr NÃO são entradas)
FEATURES_MODELOS = ["idade", "fc", "fr", "pas", "spo2", "temp", "pr", "sg", "fx", "queim"]


def carregar_vitimas():
    return pd.read_csv(VITIMAS_CSV)

# História 3 — critério de agrupamento: posição (x_rel, y_rel) + sobr (gravidade/prob. de sobrevivência)
FEATURES_CLUSTER = ["x_rel", "y_rel", "sobr"]
