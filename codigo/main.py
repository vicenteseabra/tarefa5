# -*- coding: utf-8 -*-
"""Roda a exploração (Fase 1) e o planejamento (Fase 2), imprime as métricas da exploração e grava as sequências
de socorro em saida/<config>/cluster_<agente>.txt. Os socorristas ainda são provisórios (Fase 3).
Uso:  python rodar_exploracao.py [relaxada|restrita] [--janela]
Sem --janela, o pygame roda sem tela (SDL dummy) e o input final do simulador é respondido sozinho."""
import os
import sys
import io

GUI = "--janela" in sys.argv
sys.stdout.reconfigure(encoding="utf-8")
if not GUI:
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"

import comum
from comum import CFG, CONFIGS, ENV_DIR, N_EXPLORADORES, N_SOCORRISTAS, NOMES_TRI, SAIDA, VICTSIM
from vs.environment import Env
from exp import Explorer
from soc import Rescuer
from metricas_exp import metricas_exploracao
from planejamento import gravar_sequencias

CORES = [(205, 51, 51), (0, 191, 255), (50, 205, 50), (255, 165, 0), (186, 85, 211)]


def escrever_cfg(pasta, config):
    """Cria exp_1..5.txt e soc_1..5.txt (TLIM de exploração e de socorro da config)."""
    tlim_exp, tlim_soc = CONFIGS[config]
    os.makedirs(pasta, exist_ok=True)
    for i in range(N_EXPLORADORES):
        for pref, tlim in (("exp", tlim_exp), ("soc", tlim_soc)):
            with open(os.path.join(pasta, f"{pref}_{i + 1}.txt"), "w") as f:
                f.write(f"NAME {pref.upper()}_{i + 1}\nCOLOR {CORES[i]}\nTRACE_COLOR {CORES[i]}\nTLIM {tlim}\n"
                        "COST_LINE 1.0\nCOST_DIAG 1.5\nCOST_READ 2.0\nCOST_FIRST_AID 1.0\n")


def rodar(config):
    pasta = os.path.join(CFG, config)
    escrever_cfg(pasta, config)
    env = Env(os.path.join(VICTSIM, "datasets", "vict", "410v"), ENV_DIR)
    soc = [Rescuer(env, os.path.join(pasta, f"soc_{i + 1}.txt")) for i in range(N_SOCORRISTAS)]
    exp = [Explorer(env, os.path.join(pasta, f"exp_{i + 1}.txt"), soc[0], i) for i in range(N_EXPLORADORES)]
    for s in soc:
        s.set_rescuers(soc)
    if not GUI:
        sys.stdin = io.StringIO("\n")      # o env.run() pede um Enter ao terminar
    env.run()
    return env, soc[0]


if __name__ == "__main__":
    config = next((a for a in sys.argv[1:] if a in CONFIGS), "relaxada")
    env, mestre = rodar(config)
    m = metricas_exploracao(env)
    print(f"\n===== FASE 1 — config {config} (TLIM exploração = {CONFIGS[config][0]}) =====")
    for nome in sorted(m["estados"]):
        print(f"{nome}: estado {m['estados'][nome]}, achou {len(m['por_explorador'].get(nome, []))} vítimas")
    print(f"vítimas distintas V = {m['distintas']} de {m['total']}")
    print(f"sobreposição (ΣVi/V − 1) = {m['sobreposicao']:.3f}")
    for t, (ach, tot) in m["por_tri"].items():
        print(f"  {NOMES_TRI[t]}: {ach}/{tot}")
    pasta = os.path.join(SAIDA, config)
    gravar_sequencias(mestre.plano, pasta)
    print(f"sequências de socorro (Fase 2): {[len(s) for s in mestre.plano.values()]} vítimas -> {pasta}")
