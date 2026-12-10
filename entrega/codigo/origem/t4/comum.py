# -*- coding: utf-8 -*-
"""Constantes e funções compartilhadas da Tarefa 4 (sequenciamento do socorro)."""
import os, glob
import numpy as np
import pandas as pd

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DADOS = os.path.join(RAIZ, "dados")
SAIDA = os.path.join(RAIZ, "saida")
SEED = 42

BASE = (30, 40)          # enunciado: base em (30,40); x_rel e y_rel são relativos a ela => base = (0,0)
IDADE_CRIANCA = 12       # socorristas 3,4,5 só salvam idade > 12
AGENTES_LIVRES = [1, 2]       # salvam todas as idades
AGENTES_RESTRITOS = [3, 4, 5]  # só maiores de 12 anos
NOMES_TRI = {0: "VD", 1: "AM", 2: "VM", 3: "PR"}   # tri 0..3 = G, Y, R, B (verde, amarelo, vermelho, preto)


def carregar_clusters():
    """Lê os cluster_i.txt da Tarefa 3 (um id por linha). Devolve {i: [ids]}."""
    cl = {}
    for arq in glob.glob(os.path.join(DADOS, "clusters", "cluster_*.txt")):
        i = int(os.path.basename(arq)[8:-4])
        cl[i] = [int(l) for l in open(arq).read().split()]
    return dict(sorted(cl.items()))


def carregar_vitimas():
    """Vítimas indexadas por id: x_rel, y_rel, idade, tri, sobr (da Tarefa 3)."""
    v = pd.read_csv(os.path.join(DADOS, "vitimas.csv")).set_index("id")
    return v[["x_rel", "y_rel", "idade", "tri", "sobr"]]


def dist_euclidiana(a, b):
    return float(np.hypot(a[0] - b[0], a[1] - b[1]))

# Parâmetros finais do AG (escolhidos em experimentos.py: config C = menor custo médio) e peso entre distância e prioridade
AG_PARAMS = dict(pop=200, pc=0.9, pm=0.3, geracoes=500)
LAMBDA = 1.0
SEEDS = [42, 43, 44, 45, 46]     # 5 execuções independentes por socorrista; vale a de menor custo
