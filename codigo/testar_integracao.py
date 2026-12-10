# -*- coding: utf-8 -*-
"""Verificação no simulador (passo 3 da Fase 3). Uso: python testar_integracao.py [relaxada|restrita]
Sem argumento roda as duas. Roda exploração + planejamento + socorro sem janela e confere, com os dados do simulador:
  (1) todos os agentes terminam ENDED (nenhum DEAD: ninguém estourou o tempo nem terminou fora da base);
  (2) cada socorrista k recebeu do mestre as suas sequências (C2) e salvou exatamente as vítimas que planejou
      (env.saved); nenhuma vítima foi salva duas vezes;
  (3) o tempo consumido no simulador (TLIM − rtime) é igual ao tempo total planejado (caminhada A* + kits);
  (4) salvas ⊆ encontradas; socorristas 3, 4 e 5 só salvaram maiores de 12 anos (idade real do simulador).
Falha com AssertionError se algo não vale."""
import sys
from main import NOMES_ESTADO, rodar   # primeiro: configura o pygame sem janela antes de importá-lo
import os
from comum import AGENTES_RESTRITOS, CONFIGS, ENV_DIR, IDADE_CRIANCA, VICT_DATA

TOL = 1e-9


def conferir(env, mestre, config):
    estados = {phy.mind.NAME: NOMES_ESTADO[phy._state] for phy in env.agents}
    assert all(e == "ENDED" for e in estados.values()), f"agentes fora de ENDED: {estados}"
    salvas_por = {}
    for seq, agentes in enumerate(env.saved):
        assert len(agentes) <= 1, f"vítima {seq} salva {len(agentes)} vezes"
        for phy in agentes:
            salvas_por.setdefault(phy.mind.NAME, []).append(seq)
    encontradas = {seq for seq, agentes in enumerate(env.found) if agentes}

    print(f"\n===== passo 3: config {config} (TLIM socorro = {CONFIGS[config][1]}) =====")
    for phy in env.agents:
        soc = phy.mind
        if not soc.NAME.startswith("SOC"):
            continue
        k = int(soc.NAME.split("_")[1])
        p, salvas = soc.plano_socorro, salvas_por.get(soc.NAME, [])
        assert soc.sequencias == mestre.plano[k], f"{soc.NAME} não recebeu as suas sequências"
        assert sorted(salvas) == sorted(p.socorridas), f"{soc.NAME}: salvou {sorted(salvas)}, planejou {sorted(p.socorridas)}"
        consumido = soc.TLIM - phy._rtime
        assert abs(consumido - p.tempo_total) < TOL, f"{soc.NAME}: consumiu {consumido}, planejou {p.tempo_total}"
        assert set(salvas) <= encontradas, f"{soc.NAME} salvou vítima não encontrada"
        if k in AGENTES_RESTRITOS:
            assert all(env.signals[s][1] > IDADE_CRIANCA for s in salvas), f"{soc.NAME} salvou criança"
        total = sum(len(ids) for _, ids in soc.sequencias)
        print(f"{soc.NAME}: ENDED, {len(soc.sequencias)} sequências, salvou {len(salvas):3d} de {total:3d} (puladas {len(p.puladas):2d}), "
              f"custo A* {p.custo_trajeto:7.2f}, consumido {consumido:7.2f} de {soc.TLIM:.0f} (sobra {phy._rtime:.2f})")
    ve, vs_ = len(encontradas), sum(len(s) for s in salvas_por.values())
    print(f"todos os {len(env.agents)} agentes ENDED; Ve = {ve}, Vs = {vs_}, Vs/Ve = {vs_ / ve:.3f}")


if __name__ == "__main__":
    for config in [a for a in sys.argv[1:] if a in CONFIGS] or ["restrita", "relaxada"]:
        env, mestre = rodar(config, CONFIGS[config], ENV_DIR, os.path.dirname(VICT_DATA))
        conferir(env, mestre, config)
    print("\nOK: nenhum DEAD; salvas == planejadas; tempo consumido == planejado; salvas ⊆ encontradas; restritos sem criança")
