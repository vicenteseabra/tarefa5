# -*- coding: utf-8 -*-
"""Verificação da Fase 2 sem simulador. Uso: python testar_planejamento.py (~4 min)
Roda planejar() com 0, 1, 2, 3 e 8 vítimas (casos limite) e com as 410 vítimas reais (fixture) e confere o contrato C2:
chaves 1..5; cada vítima em exatamente uma sequência; sequências numeradas 1..n; socorristas 3, 4 e 5 sem criança.
A fidelidade da T4 do Thiago (mesmas sequências que ele entregou, com as entradas dele) é conferida à parte, em
testar_t4_thiago.py. Falha com AssertionError se alguma regra for violada."""
import sys
import time
from comum import AGENTES_RESTRITOS, IDADE_CRIANCA
from fixtures import vitimas_reais
from planejamento import AGENTES, planejar, tabela_vitimas


def conferir_c2(plano, vitimas):
    """Regras do contrato C2: chaves 1..5, cada vítima em exatamente uma sequência, numeração 1..n, restritos sem criança."""
    assert sorted(plano) == AGENTES, plano.keys()
    todas = [s for seqs in plano.values() for _, ids in seqs for s in ids]
    assert len(todas) == len(set(todas)), "vítima repetida"
    assert set(todas) == set(vitimas), "vítima perdida ou inventada"
    numeros = [n for seqs in plano.values() for n, _ in seqs]
    assert numeros == list(range(1, len(numeros) + 1)), f"numeração das sequências: {numeros}"
    for ag in AGENTES_RESTRITOS:
        idades = [vitimas[s][1][1] for _, ids in plano[ag] for s in ids]
        assert all(i > IDADE_CRIANCA for i in idades), f"socorrista {ag} com criança"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    vitimas = vitimas_reais()

    conferir_c2(planejar({}), {})
    for n in (1, 2, 3, 8):
        sub = {s: vitimas[s] for s in list(vitimas)[:n]}
        conferir_c2(planejar(sub), sub)
    print("OK: 0, 1, 2, 3 e 8 vítimas")

    t0 = time.perf_counter()
    plano = planejar(vitimas)
    dt = time.perf_counter() - t0
    conferir_c2(plano, vitimas)
    vit = tabela_vitimas(vitimas)
    print(f"OK: 410 vítimas, nenhuma repetida, restritos sem criança ({dt:.0f} s)")
    for ag in AGENTES:
        seqs = ", ".join(f"{n} ({len(ids)})" for n, ids in plano[ag])
        print(f"  socorrista {ag}: {sum(len(ids) for _, ids in plano[ag]):3d} vítimas; sequências (vítimas): {seqs}")
    for ag in AGENTES:
        for n, ids in plano[ag]:
            tri = vit.tri.loc[ids]
            print(f"  seq {n:2d} (SOC_{ag}): vermelho {sum(tri == 2):3d}, amarelo {sum(tri == 1):3d}, "
                  f"verde {sum(tri == 0):3d}, preto {sum(tri == 3):3d}  (tri prevista)")
