# -*- coding: utf-8 -*-
"""Verificação do plano de socorro (passo 2 da Fase 3), sem simulador. Uso: python testar_socorro.py
Entradas: fixtures.mapa_completo(), fixtures.vitimas_reais() e as sequências da T4 (as mesmas que a Fase 2 gera com as
410 vítimas). Para cada socorrista e cada TLIM de uma varredura (inclui 200 e 2000, os das duas configs), confere:
  (1) retorno no tempo: as ações, executadas sobre o mapa com o custo do simulador, terminam na base e gastam
      no máximo TLIM − FOLGA; o gasto bate com tempo_total e a caminhada com custo_trajeto;
  (2) socorro: os passos marcados com kit caem exatamente nas posições das vítimas socorridas, na ordem;
  (3) ordem da estratégia: as socorridas são uma subsequência da sequência recebida; socorridas + puladas = sequência;
  (4) corte: cada vítima pulada de fato não cabia (ida + kit + volta) no momento em que foi recusada;
  (5) casos limite: sequência vazia; TLIM 0.
Falha com AssertionError se algo não vale."""
import sys
import time
from comum import CONFIGS
from fixtures import custos_cfg, mapa_completo, vitimas_reais
from testar_planejamento import sequencias_t4
from astar import AEstrela
from soc import BASE, FOLGA, montar_plano

TOL = 1e-9
TLIMS = [0, 10, 50, 100, CONFIGS["restrita"][1], 400, 1000, CONFIGS["relaxada"][1]]


def conferir(plano, astar, vitimas, sequencia, tlim, kit):
    # (1) e (2): executa as ações como o simulador
    pos, tempo, caminhada, kits = BASE, 0.0, 0.0, []
    for dx, dy, tem_vitima in plano.acoes:
        pos = (pos[0] + dx, pos[1] + dy)
        custo = astar.custo_passo(dx, dy, pos)
        tempo, caminhada = tempo + custo, caminhada + custo
        if tem_vitima:
            tempo += kit
            kits.append(pos)
    assert pos == BASE, f"plano termina em {pos}, fora da base"
    assert not plano.acoes or tempo <= tlim - FOLGA + TOL, f"gasta {tempo} com TLIM {tlim}"
    assert abs(tempo - plano.tempo_total) < TOL and abs(caminhada - plano.custo_trajeto) < TOL
    assert kits == [vitimas[s][0] for s in plano.socorridas], "kit fora da posição das vítimas socorridas"
    # (3)
    escolhidas = set(plano.socorridas)
    assert plano.socorridas == [s for s in sequencia if s in escolhidas], "ordem da sequência não foi mantida"
    assert sorted(plano.socorridas + plano.puladas) == sorted(sequencia)
    # (4): refaz o percurso e confere que cada recusa era necessária
    pos, gasto = BASE, 0.0
    for s in sequencia:
        alvo = vitimas[s][0]
        custo_ida = astar.caminho(pos, alvo)[1]
        if s in escolhidas:
            gasto, pos = gasto + custo_ida + kit, alvo
        else:
            assert gasto + custo_ida + kit + astar.caminho(alvo, BASE)[1] > tlim - FOLGA, f"vítima {s} cabia"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    custos = custos_cfg()
    kit = custos["COST_FIRST_AID"]
    astar = AEstrela(mapa_completo(), custos["COST_LINE"], custos["COST_DIAG"])
    vitimas, seqs = vitimas_reais(), sequencias_t4()

    # (5) casos limite
    assert montar_plano(astar, vitimas, [], CONFIGS["relaxada"][1], kit) == ([], [], [], 0.0, 0.0)
    vazio = montar_plano(astar, vitimas, seqs[1], 0, kit)
    assert vazio.acoes == [] and vazio.socorridas == [] and vazio.puladas == seqs[1]
    print("OK (5): sequência vazia e TLIM 0 -> plano vazio (o socorrista termina na base sem andar)")

    t0 = time.perf_counter()
    resumo = {}
    for tlim in TLIMS:
        for ag, seq in seqs.items():
            plano = montar_plano(astar, vitimas, seq, tlim, kit)
            conferir(plano, astar, vitimas, seq, tlim, kit)
            resumo[tlim, ag] = plano
    print(f"OK (1-4): {len(resumo)} planos (5 socorristas x {len(TLIMS)} TLIMs) em {time.perf_counter() - t0:.1f} s")

    for tlim in (CONFIGS["restrita"][1], CONFIGS["relaxada"][1]):
        print(f"TLIM {tlim}:")
        for ag, seq in seqs.items():
            p = resumo[tlim, ag]
            print(f"  socorrista {ag}: socorre {len(p.socorridas):3d} de {len(seq):3d}  custo trajeto A* {p.custo_trajeto:7.1f}"
                  f"  tempo total {p.tempo_total:7.1f}  {len(p.acoes)} ações")
