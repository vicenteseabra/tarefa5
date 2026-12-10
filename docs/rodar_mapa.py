# -*- coding: utf-8 -*-
"""Roda a simulação de UMA config (padrão: restrita) e grava o mapa fundido do mestre, as vítimas lidas e o resultado
(quem encontrou e quem salvou cada vítima). Uso: python rodar_mapa.py [config] <pasta_de_saida>"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "codigo"))
config = sys.argv[1] if len(sys.argv) > 1 else "restrita"
saida = sys.argv[2] if len(sys.argv) > 2 else AQUI
sys.argv = [sys.argv[0]]                      # main.py lê sys.argv (--janela); sem argumentos = sem tela

import main                                    # noqa: E402  (coloca VictSim3 no sys.path e define SDL dummy)

tlims = main.CONFIGS[config]
env, mestre = main.rodar(config, tlims, main.ENV_DIR, os.path.dirname(main.VICT_DATA))   # só regrava cfg/<config>
dados = main.coletar(env, mestre, config, tlims)

mapa = {f"{x},{y}": [dif, seq] for (x, y), (dif, seq, _) in mestre.map.map_data.items()}
vitimas = {int(s): [list(pos), sinais] for s, (pos, sinais) in mestre.victims.items()}
achou = {ag.mind.NAME: [s for s, fs in enumerate(env.found) if ag in fs] for ag in env.agents if ag.mind.NAME.startswith("EXP")}
salvou = {ag.mind.NAME: [s for s, ss in enumerate(env.saved) if ag in ss] for ag in env.agents if ag.mind.NAME.startswith("SOC")}
estados = {ag.mind.NAME: main.NOMES_ESTADO[ag._state] for ag in env.agents}
with open(os.path.join(saida, f"mapa_{config}.json"), "w", encoding="utf-8") as f:
    json.dump({"config": config, "base": list(main.comum.BASE), "mapa": mapa, "vitimas": vitimas, "achou": achou,
               "salvou": salvou, "estados": estados, "resultados": dados}, f, ensure_ascii=False)
print("MAPA GRAVADO", len(mapa), "células,", len(vitimas), "vítimas")
