# -*- coding: utf-8 -*-
"""Verificação do planejamento, sem simulador. Uso: python testar_planejamento.py (~3 min)
(1) Com 0, 1, 2, 3 e 8 vítimas e com as 410 vítimas reais (modelos da T1 do Thiago e da T2 do Pedro): cada vítima em
    exatamente uma sequência e nenhuma criança com os socorristas 3, 4 e 5.
(2) Fidelidade da T3 e da T4 do Vicente: com as entradas que ele usou (os modelos CART dele, em origem/t1 e origem/t2),
    o planejamento tem de reproduzir exatamente as sequências que ele entregou na T4 (origem/t4/cluster_ag*.txt).
Falha com AssertionError se alguma regra for violada."""
import os
import sys
import time
import joblib
import numpy as np
from sklearn.preprocessing import FunctionTransformer
import planejamento
from comum import AGENTES_RESTRITOS, IDADE_CRIANCA, LAMBDA, PRJ
from fixtures import vitimas_reais
from planejamento import AGENTES, agrupar_e_atribuir, sequenciar, tabela_vitimas
from ag import avaliar_rota


def planejar(vitimas):
    """O que o mestre e os socorristas fazem juntos: {1..5: [seq em ordem de socorro]}."""
    return {ag: sequenciar(g) for ag, g in agrupar_e_atribuir(vitimas).items()}


def conferir_plano(plano, vitimas):
    """Chaves 1..5, cada vítima em exatamente uma lista, restritos sem criança."""
    assert sorted(plano) == AGENTES, plano.keys()
    todas = [s for seqs in plano.values() for s in seqs]
    assert len(todas) == len(set(todas)), "vítima repetida"
    assert set(todas) == set(vitimas), "vítima perdida ou inventada"
    for ag in AGENTES_RESTRITOS:
        idades = [vitimas[s][1][1] for s in plano[ag]]
        assert all(i > IDADE_CRIANCA for i in idades), f"socorrista {ag} com criança"


def sequencias_t4():
    """Sequências gravadas pela T4 (mesmas 410 vítimas, mesmos modelos, mesmo K-Means, mesmo AG)."""
    return {ag: [int(l) for l in open(os.path.join(PRJ, "origem", "t4", f"cluster_ag{ag}.txt")).read().split()]
            for ag in AGENTES}


def modelos_da_t4():
    """Os modelos com que o Vicente gerou as sequências da T4: CART da T1 e CART da T2 (sem normalização)."""
    return (joblib.load(os.path.join(PRJ, "origem", "t1", "melhor_cart.joblib")),
            joblib.load(os.path.join(PRJ, "origem", "t2", "melhor_cart.joblib")), FunctionTransformer())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    vitimas = vitimas_reais()

    # casos limite
    conferir_plano(planejar({}), {})
    for n in (1, 2, 3, 8):
        sub = {s: vitimas[s] for s in list(vitimas)[:n]}
        conferir_plano(planejar(sub), sub)
    print("OK: 0, 1, 2, 3 e 8 vítimas")

    # cenário completo (410 vítimas): o pior caso de tempo do AG
    t0 = time.perf_counter()
    plano = planejar(vitimas)
    dt = time.perf_counter() - t0
    conferir_plano(plano, vitimas)
    vit = tabela_vitimas(vitimas)
    print(f"OK: 410 vítimas, nenhuma repetida, restritos sem criança ({dt:.1f} s)")
    for ag in AGENTES:
        C = vit.loc[plano[ag], ["x_rel", "y_rel"]].to_numpy(float)
        custo, D, L = avaliar_rota(C, vit.loc[plano[ag], "sobr"].to_numpy(float), np.arange(len(C)), LAMBDA)
        print(f"  socorrista {ag}: {len(plano[ag]):3d} vítimas, custo AG {custo:.0f} (D={D:.0f}, L={L:.0f})")

    # com as mesmas entradas da T4 do Vicente (os modelos CART dele), o planejamento tem de reproduzi-la exatamente
    planejamento._modelos = modelos_da_t4
    assert planejar(vitimas) == sequencias_t4(), "sequências diferentes das da T4"
    print("OK: com os modelos CART do Vicente, sequências idênticas às da T4 dele (origem/t4/cluster_ag*.txt)")
