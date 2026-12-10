# -*- coding: utf-8 -*-
"""Verificação da troca de modelos (T1 do Thiago, T2 do Pedro). Uso: python testar_modelos.py (~2 s)
Passa as 1300 vítimas do teste cego do professor (VictSim3/datasets/vict/1300v) pelo mesmo caminho do planejamento
(planejamento.tabela_vitimas) e confere que as métricas são as que cada um relatou no teste cego da sua tarefa:
  T1 (Thiago, rede neural): F1 macro 0,9352 (thiago_si/SI-T01-Classificacao-main/resultados/tabelas6_7_8_teste_cego.json)
  T2 (Pedro, rede neural):  MSE 0,001649 (T02/codigo_fonte_T02/observacoes.md, "MSE da RN 0.001649")
Ou seja: dentro da T5 os modelos se comportam exatamente como foram entregues."""
import os
import sys
import pandas as pd
from sklearn.metrics import f1_score, mean_squared_error
from comum import FEATURES_MODELOS, VICTSIM
from planejamento import tabela_vitimas

TESTE_CEGO = os.path.join(VICTSIM, "datasets", "vict", "1300v", "data.csv")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    d = pd.read_csv(TESTE_CEGO)
    # mesmo formato do contrato C1: seq -> ((x, y), sinais), com sinais = [id, idade, ..., queim, gcs, avpu]
    vitimas = {i: ((0, 0), [i + 1, *d.loc[i, FEATURES_MODELOS], d.gcs[i], d.avpu[i]]) for i in d.index}
    v = tabela_vitimas(vitimas)
    f1 = f1_score(d.tri, v.tri.loc[d.index], average="macro")
    mse = mean_squared_error(d.sobr, v.sobr.loc[d.index])
    print(f"T1 (Thiago): F1 macro = {f1:.4f}   (relatado na T1: 0,9352)")
    print(f"T2 (Pedro):  MSE      = {mse:.6f} (relatado na T2: 0,001649)")
    assert round(f1, 4) == 0.9352, "F1 diferente do relatado na T1 do Thiago"
    assert round(mse, 6) == 0.001649, "MSE diferente do relatado na T2 do Pedro"
    print("OK: os modelos dão, dentro da T5, as métricas que foram entregues")
