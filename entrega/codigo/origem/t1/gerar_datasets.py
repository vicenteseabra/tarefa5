# -*- coding: utf-8 -*-
"""Gera os datasets da Tarefa 1 usando o gerador original (gerar_dados_vitimas.py, sem alterações).

Uso:
    python gerar_datasets.py treino   -> ./datasets/vict/10000v/data.csv  (treino/validação)
    python gerar_datasets.py teste    -> ./datasets/vict/1300v/data.csv   (teste cego)
"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")  # sem janelas: apenas gera os dados

import gerar_dados_vitimas as gdv

# Treino/validação: 10.000 vítimas, 2.500 por classe antes do ruído de rótulo
PARAMS_TREINO = dict(
    distrib_tri={0: 2500, 1: 2500, 2: 2500, 3: 2500},
    media_idade=40, desvio_idade=25, nivel_ruido=0.05, seed=42,
)
CSV_TREINO = Path("./datasets/vict/10000v/data.csv")

# Teste cego: mesma configuração do __main__ do gerador (1300 vítimas), semente diferente da de treino
PARAMS_TESTE = dict(
    distrib_tri={0: 100, 1: 390, 2: 405, 3: 405},
    media_idade=40, desvio_idade=25, nivel_ruido=0.05, seed=2026,
)
CSV_TESTE = Path("./datasets/vict/1300v/data.csv")

if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "treino":
        csv, params = CSV_TREINO, PARAMS_TREINO
    elif modo == "teste":
        csv, params = CSV_TESTE, PARAMS_TESTE
    else:
        sys.exit("Uso: python gerar_datasets.py [treino|teste]")
    csv.parent.mkdir(parents=True, exist_ok=True)
    gdv.OUTPUT_CSV = csv          # redireciona a saída do gerador original
    gdv.gerar_dataset_vitimas(**params)
