# -*- coding: utf-8 -*-
"""Constantes e caminhos do sistema. A pasta deste arquivo segue a estrutura do fluxograma do professor:
cfg/ (agentes), datasets/env/<cenário>/, datasets/vict/<n>v/, vs/ (simulador) e os códigos dos agentes."""
import os

PRJ = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(PRJ, "cfg")
SAIDA = os.path.join(PRJ, "saida")
MODELOS = os.path.join(PRJ, "modelos")
MODELO_TRI = os.path.join(MODELOS, "tri_rn_thiago.joblib")        # T1 (Thiago): StandardScaler + MLPClassifier
MODELO_SOBR = os.path.join(MODELOS, "sobr_rn_pedro.joblib")       # T2 (Pedro): MLPRegressor...
SCALER_SOBR = os.path.join(MODELOS, "sobr_scaler_pedro.joblib")   # ...com o MinMaxScaler da T2 à parte

# Cenário de referência. O env_config.txt traz "BASE 30,40" sem o espaço do original, que o simulador não aceita.
ENV_DIR = os.path.join(PRJ, "datasets", "env", "75x75_410v")
VICT_DIR = os.path.join(PRJ, "datasets", "vict", "410v")
VICT_DATA = os.path.join(VICT_DIR, "data.csv")        # sinais vitais, tri e sobr reais; a linha i é a vítima i

SEED = 42
N_EXPLORADORES = N_SOCORRISTAS = 5
IDADE_CRIANCA = 12              # os socorristas 3, 4 e 5 só salvam idade > 12
AGENTES_LIVRES = [1, 2]
AGENTES_RESTRITOS = [3, 4, 5]
DIF_MAX = 3                     # dificuldade das células em ]0, 3]
NOMES_TRI = {0: "VD", 1: "AM", 2: "VM", 3: "PR"}

# Entradas dos modelos: sinais[1:11] de read_vital_signals (id, gcs e avpu não entram)
FEATURES_MODELOS = ["idade", "fc", "fr", "pas", "spo2", "temp", "pr", "sg", "fx", "queim"]

CONFIGS = {"relaxada": (4000, 2000), "restrita": (400, 200)}      # (TLIM exploração, TLIM socorro)

K_CLUSTERS = 7                  # T3; com menos vítimas, K = nº de vítimas
FEATURES_CLUSTER = ["x_rel", "y_rel", "sobr"]
AG_PARAMS = dict(pop=200, pc=0.9, pm=0.3, geracoes=500)            # T4
LAMBDA = 1.0                    # peso da latência ponderada na aptidão do AG
SEEDS = [42, 43, 44, 45, 46]    # 5 execuções do AG por socorrista; vale a de menor custo
