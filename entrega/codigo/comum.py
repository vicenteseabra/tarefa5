# -*- coding: utf-8 -*-
"""Constantes e caminhos da Tarefa 5 (projeto final). Único lugar onde isso é definido."""
import os
import sys
import numpy as np

# ---- Caminhos -------------------------------------------------------------
CODIGO = os.path.abspath(os.path.dirname(__file__))
RAIZ = os.path.abspath(os.path.join(CODIGO, ".."))
VICTSIM = os.path.join(RAIZ, "VictSim3")             # simulador (fora da entrega; não editar)
MODELOS = os.path.join(CODIGO, "modelos")
# T1 (Thiago): rede neural (Pipeline StandardScaler + MLPClassifier), sinais -> tri; o melhor_rn.joblib entregue na T1
MODELO_TRI = os.path.join(MODELOS, "tri_rn_thiago.joblib")
# T2 (Pedro): rede neural (MLPRegressor) com MinMaxScaler à parte, sinais -> sobr; melhor_rn.joblib e scaler.joblib da T2
MODELO_SOBR = os.path.join(MODELOS, "sobr_rn_pedro.joblib")
SCALER_SOBR = os.path.join(MODELOS, "sobr_scaler_pedro.joblib")
CFG = os.path.join(RAIZ, "cfg")
SAIDA = os.path.join(RAIZ, "saida")

# Cenário 75x75_410v
# cópia do cenário com o env_config.txt corrigido ("BASE 30, 40" -> "BASE 30,40": o leitor do simulador não aceita o espaço)
ENV_DIR = os.path.join(RAIZ, "cenario", "75x75_410v")
ENV_CONFIG = os.path.join(ENV_DIR, "env_config.txt")
ENV_OBST = os.path.join(ENV_DIR, "env_obst.txt")
ENV_VICTIMS = os.path.join(ENV_DIR, "env_victims.txt")
VICT_DATA = os.path.join(VICTSIM, "datasets", "vict", "410v", "data.csv")   # sinais + tri + sobr reais

# Permite `from vs...` funcionar a partir de qualquer módulo que importe este arquivo
if VICTSIM not in sys.path:
    sys.path.insert(0, VICTSIM)

# ---- Problema -------------------------------------------------------------
SEED = 42
BASE = (30, 40)                 # base em (30, 40); x_rel e y_rel são relativos a ela => base = (0, 0)
N_EXPLORADORES = N_SOCORRISTAS = 5
IDADE_CRIANCA = 12              # socorristas 3, 4, 5 só salvam idade > 12
AGENTES_LIVRES = [1, 2]         # salvam todas as idades
AGENTES_RESTRITOS = [3, 4, 5]   # só maiores de 12 anos
DIF_MAX = 3                     # dificuldade das células em ]0, 3]
NOMES_TRI = {0: "VD", 1: "AM", 2: "VM", 3: "PR"}   # tri 0..3 = verde, amarelo, vermelho, preto

# Entradas dos modelos (sinais[1:11] de read_vital_signals): idade ... queim
# (id, gcs, avpu, tri e sobr NÃO são entradas)
FEATURES_MODELOS = ["idade", "fc", "fr", "pas", "spo2", "temp", "pr", "sg", "fx", "queim"]

# Configurações do enunciado: (TLIM exploração, TLIM socorro)
CONFIGS = {"relaxada": (4000, 2000), "restrita": (400, 200)}

# ---- Planejamento (T3 / T4) ----------------------------------------------
K_CLUSTERS = 7                  # decisão da T3 (melhor score); com poucas vítimas: min(K_CLUSTERS, n)
FEATURES_CLUSTER = ["x_rel", "y_rel", "sobr"]      # padronizadas antes do K-Means

# Parâmetros finais do AG (T4, experimentos.py: config C = menor custo médio) e peso distância x prioridade
AG_PARAMS = dict(pop=200, pc=0.9, pm=0.3, geracoes=500)
LAMBDA = 1.0
SEEDS = [42, 43, 44, 45, 46]    # 5 execuções independentes por socorrista; vale a de menor custo


def dist_euclidiana(a, b):
    return float(np.hypot(a[0] - b[0], a[1] - b[1]))
