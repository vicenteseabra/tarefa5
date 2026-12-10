# -*- coding: utf-8 -*-
"""Verificação do plano de socorro (Fase 3), sem simulador. Uso: python testar_socorro.py (~20 s)
Entradas: fixtures.mapa_completo(), fixtures.vitimas_reais() e as 14 sequências entregues na T4 do Thiago, agrupadas por
socorrista na ordem da fila (t4_thiago/conferencia). Cada sequência é uma viagem (base -> vítimas -> base). Para cada
socorrista e cada TLIM de uma varredura (inclui 200 e 2000, os das duas configs), confere:
  (1) retorno no tempo: as ações, executadas sobre o mapa com o custo do simulador, terminam na base e gastam
      no máximo TLIM − FOLGA; o gasto bate com tempo_total e a caminhada com custo_trajeto (e com a soma das viagens);
  (2) socorro: os passos marcados com kit caem exatamente nas posições das vítimas socorridas, na ordem;
  (3) viagens: o socorrista passa pela base entre a última vítima de uma viagem e a primeira da seguinte;
  (4) ordem da estratégia: em cada viagem, as socorridas são uma subsequência da sequência; socorridas + puladas = sequência;
  (5) corte: cada vítima pulada de fato não cabia (ida + kit + volta) no momento em que foi recusada;
  (6) casos limite: nenhuma sequência; TLIM 0.
Falha com AssertionError se algo não vale."""
import json
import os
import sys
import time
from comum import CODIGO, CONFIGS
from fixtures import custos_cfg, mapa_completo, vitimas_reais
from astar import AEstrela
from soc import BASE, FOLGA, montar_plano

TOL = 1e-9
TLIMS = [0, 10, 50, 100, CONFIGS["restrita"][1], 400, 1000, CONFIGS["relaxada"][1]]
CONFERENCIA = os.path.join(CODIGO, "t4_thiago", "conferencia")


def sequencias_entregues():
    """{socorrista: [(número, [seq, ...]), ...]}: as sequências entregues na T4 do Thiago, na ordem da fila."""
    with open(os.path.join(CONFERENCIA, "socorrista_da_sequencia.json")) as f:
        dono = {int(k): v for k, v in json.load(f).items()}
    plano = {ag: [] for ag in sorted(set(dono.values()))}
    for n in sorted(dono):
        with open(os.path.join(CONFERENCIA, "clusters_entregues", f"cluster_{n}.txt")) as f:
            plano[dono[n]].append((n, [int(l) for l in f.read().split()]))
    return plano


def conferir(plano, astar, vitimas, sequencias, tlim, kit):
    # (1), (2) e (3): executa as ações como o simulador
    pos, tempo, caminhada, kits, passou_base = BASE, 0.0, 0.0, [], []
    for dx, dy, tem_vitima in plano.acoes:
        pos = (pos[0] + dx, pos[1] + dy)
        custo = astar.custo_passo(dx, dy, pos)
        tempo, caminhada = tempo + custo, caminhada + custo
        if pos == BASE and kits:
            passou_base[-1] = True
        if tem_vitima:
            tempo += kit
            kits.append(pos)
            passou_base.append(False)       # passou pela base depois deste kit?
    assert pos == BASE, f"plano termina em {pos}, fora da base"
    assert not plano.acoes or tempo <= tlim - FOLGA + TOL, f"gasta {tempo} com TLIM {tlim}"
    assert abs(tempo - plano.tempo_total) < TOL and abs(caminhada - plano.custo_trajeto) < TOL
    assert abs(sum(v.custo_trajeto for v in plano.viagens) - plano.custo_trajeto) < TOL
    assert kits == [vitimas[s][0] for s in plano.socorridas], "kit fora da posição das vítimas socorridas"
    ultima_da_viagem = [v.socorridas[-1] for v in plano.viagens if v.socorridas]
    for s, voltou in zip(plano.socorridas, passou_base):
        if s in ultima_da_viagem:
            assert voltou, f"não voltou à base depois da vítima {s}, a última da viagem"
    # (4)
    assert [v.numero for v in plano.viagens] == [n for n, _ in sequencias]
    assert plano.socorridas == [s for v in plano.viagens for s in v.socorridas]
    for v, (_, seq) in zip(plano.viagens, sequencias):
        escolhidas = set(v.socorridas)
        assert v.socorridas == [s for s in seq if s in escolhidas], "ordem da sequência não foi mantida"
        assert sorted(v.socorridas + v.puladas) == sorted(seq)
    # (5): refaz o percurso e confere que cada recusa era necessária
    gasto = 0.0
    for v, (_, seq) in zip(plano.viagens, sequencias):
        pos = BASE
        for s in seq:
            alvo = vitimas[s][0]
            custo_ida = astar.caminho(pos, alvo)[1]
            if s in v.socorridas:
                gasto, pos = gasto + custo_ida + kit, alvo
            else:
                assert gasto + custo_ida + kit + astar.caminho(alvo, BASE)[1] > tlim - FOLGA, f"vítima {s} cabia"
        gasto += astar.caminho(pos, BASE)[1]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    custos = custos_cfg()
    kit = custos["COST_FIRST_AID"]
    astar = AEstrela(mapa_completo(), custos["COST_LINE"], custos["COST_DIAG"])
    vitimas, plano_t4 = vitimas_reais(), sequencias_entregues()

    # (6) casos limite
    assert montar_plano(astar, vitimas, [], CONFIGS["relaxada"][1], kit) == ([], [], [], 0.0, 0.0, [])
    vazio = montar_plano(astar, vitimas, plano_t4[1], 0, kit)
    assert vazio.acoes == [] and vazio.socorridas == [] and vazio.puladas == [s for _, ids in plano_t4[1] for s in ids]
    print("OK (6): nenhuma sequência e TLIM 0 -> plano vazio (o socorrista termina na base sem andar)")

    t0 = time.perf_counter()
    resumo = {}
    for tlim in TLIMS:
        for ag, seqs in plano_t4.items():
            plano = montar_plano(astar, vitimas, seqs, tlim, kit)
            conferir(plano, astar, vitimas, seqs, tlim, kit)
            resumo[tlim, ag] = plano
    print(f"OK (1-5): {len(resumo)} planos (5 socorristas x {len(TLIMS)} TLIMs) em {time.perf_counter() - t0:.1f} s")

    for tlim in (CONFIGS["restrita"][1], CONFIGS["relaxada"][1]):
        print(f"TLIM {tlim}:")
        for ag, seqs in plano_t4.items():
            p = resumo[tlim, ag]
            viagens = "; ".join(f"seq {v.numero}: {len(v.socorridas)}/{len(v.vitimas)}" for v in p.viagens)
            print(f"  socorrista {ag}: socorre {len(p.socorridas):3d}, custo A* {p.custo_trajeto:7.1f}, "
                  f"tempo {p.tempo_total:7.1f}  ({viagens})")
