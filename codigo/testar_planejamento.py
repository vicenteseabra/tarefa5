# -*- coding: utf-8 -*-
"""Verificação da Fase 2 sem simulador (seção 7 do plano). Uso: python testar_planejamento.py
Falha com AssertionError se alguma regra do contrato C2 for violada."""
import os
import time
import numpy as np
from comum import AGENTES_RESTRITOS, CODIGO, IDADE_CRIANCA, LAMBDA
from fixtures import vitimas_reais
from planejamento import AGENTES, planejar, tabela_vitimas
from ag import avaliar_rota


def conferir_c2(plano, vitimas):
    """Regras do contrato C2: chaves 1..5, cada vítima em exatamente uma lista, restritos sem criança."""
    assert sorted(plano) == AGENTES, plano.keys()
    todas = [s for seqs in plano.values() for s in seqs]
    assert len(todas) == len(set(todas)), "vítima repetida"
    assert set(todas) == set(vitimas), "vítima perdida ou inventada"
    for ag in AGENTES_RESTRITOS:
        idades = [vitimas[s][1][1] for s in plano[ag]]
        assert all(i > IDADE_CRIANCA for i in idades), f"socorrista {ag} com criança"


def sequencias_t4():
    """Sequências gravadas pela T4 (mesmas 410 vítimas, mesmos modelos, mesmo K-Means, mesmo AG)."""
    return {ag: [int(l) for l in open(os.path.join(CODIGO, "origem", "t4", f"cluster_ag{ag}.txt")).read().split()]
            for ag in AGENTES}


if __name__ == "__main__":
    vitimas = vitimas_reais()

    # casos limite
    conferir_c2(planejar({}), {})
    for n in (1, 2, 3, 8):
        sub = {s: vitimas[s] for s in list(vitimas)[:n]}
        conferir_c2(planejar(sub), sub)
    print("OK: 0, 1, 2, 3 e 8 vítimas")

    # cenário completo (410 vítimas): o pior caso de tempo do AG
    t0 = time.perf_counter()
    plano = planejar(vitimas)
    dt = time.perf_counter() - t0
    conferir_c2(plano, vitimas)
    vit = tabela_vitimas(vitimas)
    print(f"OK: 410 vítimas, nenhuma repetida, restritos sem criança ({dt:.1f} s)")
    for ag in AGENTES:
        C = vit.loc[plano[ag], ["x_rel", "y_rel"]].to_numpy(float)
        custo, D, L = avaliar_rota(C, vit.loc[plano[ag], "sobr"].to_numpy(float), np.arange(len(C)), LAMBDA)
        print(f"  socorrista {ag}: {len(plano[ag]):3d} vítimas, custo AG {custo:.0f} (D={D:.0f}, L={L:.0f})")

    # regressão: com as mesmas entradas, a Fase 2 tem de reproduzir a T4 exatamente
    assert plano == sequencias_t4(), "sequências diferentes das da T4"
    print("OK: sequências idênticas às da T4 (origem/t4/cluster_ag*.txt)")
