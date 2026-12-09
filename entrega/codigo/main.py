# -*- coding: utf-8 -*-
"""Sistema multiagente de socorro (Tarefa 5): ponto de entrada das três fases no cenário 75x75_410v.
  Fase 1: 5 exploradores (DFS online) entregam o mapa e as vítimas ao socorrista mestre (SOC_1);
  Fase 2: o mestre planeja (CART da T1 e da T2, K-Means, atribuição, AG) e entrega uma sequência a cada socorrista;
  Fase 3: os 5 socorristas socorrem com A*, cortam o que não cabe no tempo e voltam à base.
Uso:  python main.py [relaxada|restrita] [--janela]      (sem config: roda as duas, uma depois da outra)
Sem --janela, o pygame roda sem tela (SDL dummy) e o input final do simulador é respondido sozinho.
Grava em saida/<config>/: cluster_<agente>.txt (sequências de socorro, arquivos da entrega) e resultados.json (o que
aconteceu na simulação, segundo o próprio simulador). Ao final, resultados.py monta as tabelas em saida/tabelas.md
(com uma config só, a outra entra com o resultados.json que já estiver em saida/)."""
import io
import json
import os
import sys

GUI = "--janela" in sys.argv
sys.stdout.reconfigure(encoding="utf-8")
if not GUI:
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"

import comum
from comum import CONFIGS, ENV_DIR, N_EXPLORADORES, N_SOCORRISTAS, NOMES_TRI, SAIDA, VICT_DATA
from vs.constants import VS
from vs.environment import Env
from exp import Explorer
from soc import Rescuer
from gerar_cfg import escrever_cfg
from metricas_exp import metricas_exploracao
from planejamento import gravar_sequencias
from resultados import gerar as gerar_tabelas

NOMES_ESTADO = {VS.ENDED: "ENDED", VS.ACTIVE: "ACTIVE", VS.IDLE: "IDLE", VS.DEAD: "DEAD"}


def rodar(config):
    """Roda a simulação completa de uma config. Devolve o ambiente e o socorrista mestre."""
    pasta = escrever_cfg(config)
    env = Env(os.path.dirname(VICT_DATA), ENV_DIR)
    soc = [Rescuer(env, os.path.join(pasta, f"soc_{i + 1}.txt")) for i in range(N_SOCORRISTAS)]
    exp = [Explorer(env, os.path.join(pasta, f"exp_{i + 1}.txt"), soc[0], i) for i in range(N_EXPLORADORES)]
    for s in soc:
        s.set_rescuers(soc)
    if not GUI:
        sys.stdin = io.StringIO("\n")      # o env.run() pede um Enter ao terminar
    env.run()
    return env, soc[0]


def coletar(env, mestre, config):
    """O que aconteceu na simulação, por agente (valores do simulador: estado, tempo consumido, vítimas encontradas e
    salvas) e, nos socorristas, o que eles planejaram (sequência recebida, socorridas, puladas, custo do trajeto A*)."""
    agentes = {}
    for phy in env.agents:
        ag = phy.mind
        dados = {"estado": NOMES_ESTADO[phy._state], "tlim": ag.TLIM, "consumido": ag.TLIM - phy._rtime,
                 "encontradas": phy._get_found_victims(), "salvas": phy._get_saved_victims()}
        if isinstance(ag, Rescuer) and ag.plano_socorro is not None:
            p = ag.plano_socorro
            dados.update(sequencia=ag.sequencia, socorridas=p.socorridas, puladas=p.puladas,
                         custo_trajeto=p.custo_trajeto, tempo_planejado=p.tempo_total)
        agentes[ag.NAME] = dados
    return {"config": config, "tlim_exploracao": CONFIGS[config][0], "tlim_socorro": CONFIGS[config][1],
            "n_vitimas": env.nb_of_victims, "celulas_mapa": len(mestre.map.map_data), "agentes": agentes}


def imprimir_resumo(env, dados):
    m = metricas_exploracao(env)
    print(f"\n===== config {dados['config']} (TLIM exploração = {dados['tlim_exploracao']}, "
          f"socorro = {dados['tlim_socorro']}) =====")
    for nome in sorted(m["estados"]):
        print(f"{nome}: estado {m['estados'][nome]}, achou {len(m['por_explorador'].get(nome, []))} vítimas")
    print(f"vítimas distintas V = {m['distintas']} de {m['total']}")
    print(f"sobreposição (ΣVi/V − 1) = {m['sobreposicao']:.3f}")
    for t, (ach, tot) in m["por_tri"].items():
        print(f"  {NOMES_TRI[t]}: {ach}/{tot}")
    for nome, a in dados["agentes"].items():
        if "sequencia" in a:
            print(f"{nome}: estado {a['estado']}, salvou {len(a['salvas'])} de {len(a['sequencia'])}, custo A* "
                  f"{a['custo_trajeto']:.2f}, consumido {a['consumido']:.2f} de {a['tlim']:.0f}")


if __name__ == "__main__":
    for config in [a for a in sys.argv[1:] if a in CONFIGS] or list(CONFIGS):
        env, mestre = rodar(config)
        pasta = os.path.join(SAIDA, config)
        gravar_sequencias(mestre.plano, pasta)
        dados = coletar(env, mestre, config)
        with open(os.path.join(pasta, "resultados.json"), "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=1)
        imprimir_resumo(env, dados)
        print(f"sequências (cluster_*.txt) e resultados.json -> {pasta}")
    gerar_tabelas()
    print(f"tabelas (Tabela 1 e acumulada) -> {os.path.join(SAIDA, 'tabelas.md')}")
