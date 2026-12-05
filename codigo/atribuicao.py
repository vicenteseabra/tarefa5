# -*- coding: utf-8 -*-
"""Atribuição dos agrupamentos aos socorristas (estratégia da Tarefa 3, agora implementada).

Origem: tarefa4/codigo/atribuicao.py (Vicente). Adaptado à Tarefa 5: não lê/escreve arquivos; recebe os dados em memória.
Entradas: clusters = {cluster: [seq de vítimas]}; vit = DataFrame indexado por seq com colunas idade e sobr.

Regras (todas derivadas da estratégia da Tarefa 3 e das restrições do enunciado):
 1. Prioridade dos clusters: sobr média crescente (menor sobr = mais grave = mais urgente).
 2. Os clusters críticos (os m de maior prioridade, m = nº de socorristas restritos, 3,4,5) vão um para cada
    restrito, na ordem de prioridade. Esses agentes só levam os maiores de 12 anos do cluster.
 3. As crianças (idade <= 12) dos clusters críticos só podem ser salvas pelos socorristas 1 e 2.
 4. Os demais clusters inteiros vão para os socorristas 1 e 2.
 5. A divisão entre 1 e 2 (clusters restantes + grupos de crianças críticas) minimiza a diferença de carga
    (nº de vítimas) e, em caso de empate, a diferença na carga de crianças críticas, por busca exaustiva
    (2^7 combinações: viável porque há poucos grupos).
 6. Fase de cada vítima na sequência: 1 = crianças dos clusters críticos (atendidas antes pelos agentes 1 e 2,
    para não inverter a prioridade); 2 = demais."""
import itertools
import pandas as pd
from comum import AGENTES_LIVRES, AGENTES_RESTRITOS, IDADE_CRIANCA


def atribuir(clusters, vit):
    info = {}
    for c, ids in clusters.items():
        d = vit.loc[ids]
        info[c] = {"ids": ids, "sobr_med": d.sobr.mean(), "criancas": [i for i in ids if vit.idade[i] <= IDADE_CRIANCA],
                   "adultos": [i for i in ids if vit.idade[i] > IDADE_CRIANCA]}
    prioridade = sorted(info, key=lambda c: info[c]["sobr_med"])
    m = len(AGENTES_RESTRITOS)
    criticos, resto = prioridade[:m], prioridade[m:]

    # grupos: (rótulo, cluster, parte, ids, fase)
    atrib = {a: [] for a in AGENTES_LIVRES + AGENTES_RESTRITOS}
    for ag, c in zip(AGENTES_RESTRITOS, criticos):
        atrib[ag].append((c, "adultos", info[c]["adultos"], 2))

    grupos = [(c, "crianças", info[c]["criancas"], 1) for c in criticos] + [(c, "inteiro", info[c]["ids"], 2) for c in resto]
    melhor, melhor_chave = None, None
    for mascara in itertools.product([0, 1], repeat=len(grupos)):      # 0 -> agente 1, 1 -> agente 2
        carga, urgente = [0, 0], [0, 0]       # carga total e carga da fase 1 (crianças críticas) de cada agente
        for g, k in zip(grupos, mascara):
            carga[k] += len(g[2])
            if g[3] == 1:
                urgente[k] += len(g[2])
        # 1º: carga total equilibrada; 2º (empate): fase urgente equilibrada (os dois começam e terminam
        # as crianças críticas em tempos parecidos); 3º: agente 1 com a maior carga; 4º: determinístico
        chave = (abs(carga[0] - carga[1]), abs(urgente[0] - urgente[1]), carga[0] < carga[1], mascara)
        if melhor_chave is None or chave < melhor_chave:
            melhor, melhor_chave = mascara, chave
    for g, k in zip(grupos, melhor):
        atrib[AGENTES_LIVRES[k]].append(g)
    return atrib, prioridade


def tabela_atribuicao(atrib):
    linhas = [{"agente": ag, "cluster": c, "parte": parte, "fase": fase, "id": i}
              for ag, grupos in atrib.items() for c, parte, ids, fase in grupos for i in ids]
    t = pd.DataFrame(linhas, columns=["agente", "cluster", "parte", "fase", "id"])   # vazio se não há vítimas
    return t.sort_values(["agente", "fase", "cluster", "id"]).reset_index(drop=True)


def verificar(atrib, vit):
    """Garante as regras do contrato C2: nenhuma vítima repetida/perdida e nenhuma criança com os agentes 3, 4 e 5."""
    t = tabela_atribuicao(atrib)
    assert t.id.is_unique, "vítima atribuída a mais de um socorrista"
    assert set(t.id) == set(vit.index), "vítima perdida na atribuição"
    assert (vit.loc[t[t.agente.isin(AGENTES_RESTRITOS)].id].idade > IDADE_CRIANCA).all(), "agente restrito com criança"
