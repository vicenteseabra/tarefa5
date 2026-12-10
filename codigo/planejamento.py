# -*- coding: utf-8 -*-
"""Planejamento do socorro (Fase 2): das vítimas encontradas (contrato C1) às sequências de socorro de cada socorrista
(contrato C2).

    planejar(vitimas) -> {1..5: [(número da sequência, [seq, ...]), ...]}       função pura, sem simulador

Etapas, cada uma vinda de uma tarefa anterior, sem mudança na estratégia:
  1. T1 (rede neural do Thiago) e T2 (rede neural do Pedro): preveem tri e sobr a partir dos sinais vitais (idade ... queim).
  2. T3 (K-Means do Vicente): agrupa por (x_rel, y_rel, sobr) padronizados, K = min(K_CLUSTERS, nº de vítimas).
  3. T4 (Thiago, pasta t4_thiago/), como o mestre da T4 dele (sma/socorrista.py, planejar_socorro):
     - cada grupo vira duas parcelas: adultos (> 12 anos) e geral (crianças; na T4 também as vítimas-ruído do DBSCAN,
       que o K-Means não produz);
     - parcelas de adultos vão para os socorristas 3, 4 e 5 e as gerais para 1 e 2, na divisão (testada por enumeração)
       que minimiza o tempo do socorrista que termina por último, com o custo de cada parcela estimado pela rota do
       vizinho mais próximo;
     - a fila de cada socorrista segue a regra de Smith (maior peso de urgência / custo primeiro);
     - cada parcela é ordenada por um AG (custo = distância + latência ponderada pela urgência: faixa da tri, com o preto
       por último, mais um ajuste pela sobr).
     Cada parcela é uma sequência de socorro, numerada de 1 a n por socorrista e pela ordem da fila (como na T4).

A posição e a idade vêm do que o explorador leu (não são previstas). tri e sobr usados aqui são as PREVISÕES dos
modelos: o planejamento não pode ver os valores reais, que só o simulador conhece."""
import functools
import glob
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from comum import (AGENTES_LIVRES, AGENTES_RESTRITOS, FEATURES_CLUSTER, FEATURES_MODELOS, IDADE_CRIANCA, K_CLUSTERS,
                   MODELO_SOBR, MODELO_TRI, SCALER_SOBR, SEED)
from t4_thiago.ag import ParametrosAG
from t4_thiago.atribuicao import atribuir, estimar
from t4_thiago.comum import BASE as BASE_T4
from t4_thiago.parcelas import montar_parcelas, problema_da_parcela
from t4_thiago.sequenciamento import sequenciar_parcela

AGENTES = AGENTES_LIVRES + AGENTES_RESTRITOS
COLUNAS = ["x_rel", "y_rel", "idade", "tri", "sobr"]


@functools.cache
def _modelos():
    """Classificador da T1 (Thiago: Pipeline, recebe os sinais crus) e regressor da T2 (Pedro: MLPRegressor, recebe os
    sinais já normalizados pelo MinMaxScaler da própria T2)."""
    return joblib.load(MODELO_TRI), joblib.load(MODELO_SOBR), joblib.load(SCALER_SOBR)


def tabela_vitimas(vitimas):
    """C1 -> DataFrame indexado por seq com x_rel, y_rel, idade e as previsões tri (T1) e sobr (T2)."""
    if not vitimas:
        return pd.DataFrame(columns=COLUNAS, index=pd.Index([], name="seq"))
    seqs = sorted(vitimas)
    X = pd.DataFrame([vitimas[s][1][1:11] for s in seqs], columns=FEATURES_MODELOS, index=pd.Index(seqs, name="seq"))
    tri, sobr, scaler = _modelos()
    v = pd.DataFrame({"x_rel": [vitimas[s][0][0] for s in seqs], "y_rel": [vitimas[s][0][1] for s in seqs],
                      "idade": X.idade}, index=X.index)
    v["tri"] = tri.predict(X).astype(int)
    # sobr é probabilidade e a rede não limita a saída: limitada a [0, 1], como o Pedro fez ao usar o modelo na T3 e na T4
    v["sobr"] = np.clip(sobr.predict(scaler.transform(X)), 0.0, 1.0)
    return v


def agrupar(vit, k=K_CLUSTERS):
    """K-Means da T3 (Vicente) sobre (x_rel, y_rel, sobr) padronizados. Devolve {cluster (1..K): [seq]}."""
    k = min(k, len(vit))
    if k == 0:
        return {}
    X = StandardScaler().fit_transform(vit[FEATURES_CLUSTER])
    rotulos = KMeans(k, n_init=10, random_state=SEED).fit_predict(X) + 1
    return {c: vit.index[rotulos == c].tolist() for c in range(1, k + 1) if (rotulos == c).any()}


def vitimas_t4(vit):
    """As vítimas no formato da T4 do Thiago (o de parcelas.carregar_vitimas): índice = seq; colunas x, y, idade, tri,
    sobr. A T4 usa coordenadas absolutas do 75x75_410v, com a base em t4_thiago.comum.BASE = (30, 40). Os custos dela só
    dependem das diferenças de posição (distâncias entre vítimas e até a base), então somar essa base às posições
    relativas da T5 dá exatamente os mesmos custos, seja qual for a base do cenário."""
    return pd.DataFrame({"x": vit.x_rel + BASE_T4[0], "y": vit.y_rel + BASE_T4[1], "idade": vit.idade,
                         "tri": vit.tri, "sobr": vit.sobr}, index=vit.index)


def sequenciar(clusters, vit):
    """T4 do Thiago: parcelas, atribuição, fila (regra de Smith) e AG em cada parcela, na mesma ordem de chamadas do
    mestre da T4. Devolve {socorrista: [(número da sequência, [seq em ordem de socorro]), ...]} na ordem da fila."""
    v = vitimas_t4(vit)
    parcelas = {p.nome: p for p in montar_parcelas(v, clusters, [])}      # K-Means: nenhuma vítima-ruído
    filas = atribuir([estimar(p.nome, p.tipo, problema_da_parcela(v, p)) for p in parcelas.values()])
    plano, numero = {ag: [] for ag in AGENTES}, 0
    for ag in AGENTES:
        for estimativa in filas.get(ag, []):
            numero += 1
            p = parcelas[estimativa.nome]
            # uma vítima só tem uma ordem possível (e o custo normalizado do AG dividiria por zero se ela estivesse na base)
            ids = p.ids if len(p.ids) == 1 else sequenciar_parcela(v, p, ParametrosAG())["ids"]
            plano[ag].append((numero, [int(i) for i in ids]))
    return plano


def verificar(plano, vit):
    """Regras do contrato C2: toda vítima em exatamente uma sequência; nenhuma criança com os socorristas 3, 4 e 5;
    sequências numeradas 1..n sem repetição."""
    todas = [s for seqs in plano.values() for _, ids in seqs for s in ids]
    assert len(todas) == len(set(todas)), "vítima em mais de uma sequência"
    assert set(todas) == set(vit.index), "vítima perdida ou inventada"
    numeros = [n for seqs in plano.values() for n, _ in seqs]
    assert sorted(numeros) == list(range(1, len(numeros) + 1)), f"sequências mal numeradas: {numeros}"
    for ag in AGENTES_RESTRITOS:
        idades = vit.idade.loc[[s for _, ids in plano[ag] for s in ids]]
        assert (idades > IDADE_CRIANCA).all(), f"socorrista {ag} com criança"


def planejar(vitimas):
    """Contrato C1 -> contrato C2: {1..5: [(número, [seq, ...]), ...]}. Toda vítima aparece em exatamente uma sequência."""
    vit = tabela_vitimas(vitimas)
    if vit.empty:
        return {ag: [] for ag in AGENTES}
    plano = sequenciar(agrupar(vit), vit)
    verificar(plano, vit)
    return plano


def gravar_sequencias(plano, pasta):
    """Arquivos de saída da entrega: cluster_<número da sequência>.txt, um seq por linha na ordem de socorro (mesmo id do
    map.csv e do plot do professor, data_vis_and_stats/plot_clusters_and_sequencing.py). Apaga os cluster_*.txt antigos
    da pasta, porque o número de sequências muda de uma simulação para outra."""
    os.makedirs(pasta, exist_ok=True)
    for antigo in glob.glob(os.path.join(pasta, "cluster_*.txt")):
        os.remove(antigo)
    for seqs in plano.values():
        for numero, ids in seqs:
            with open(os.path.join(pasta, f"cluster_{numero}.txt"), "w") as f:
                f.write("".join(f"{s}\n" for s in ids))
