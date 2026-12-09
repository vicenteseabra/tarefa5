# -*- coding: utf-8 -*-
"""Arquivos de configuração dos agentes (enunciado §2.7), gerados a partir de um modelo único em vez de escritos à mão:
cfg/<config>/exp_1..5.txt e soc_1..5.txt, com o TLIM de exploração e o de socorro de cada config (comum.CONFIGS) e os
custos das ações do esqueleto do professor. Uso: python gerar_cfg.py   (gera as duas configs; main.py também gera)."""
import os
from comum import CFG, CONFIGS, N_EXPLORADORES, N_SOCORRISTAS

CORES = [(205, 51, 51), (0, 191, 255), (50, 205, 50), (255, 165, 0), (186, 85, 211)]   # agente i (exp e soc) usa CORES[i]
CUSTOS = "COST_LINE 1.0\nCOST_DIAG 1.5\nCOST_READ 2.0\nCOST_FIRST_AID 1.0\n"             # iguais aos do esqueleto


def escrever_cfg(config):
    """Escreve os cfg dos 5 exploradores e dos 5 socorristas da `config` e devolve a pasta."""
    tlim_exp, tlim_soc = CONFIGS[config]
    pasta = os.path.join(CFG, config)
    os.makedirs(pasta, exist_ok=True)
    agentes = [("exp", i, tlim_exp) for i in range(N_EXPLORADORES)] + [("soc", i, tlim_soc) for i in range(N_SOCORRISTAS)]
    for pref, i, tlim in agentes:
        with open(os.path.join(pasta, f"{pref}_{i + 1}.txt"), "w") as f:
            f.write(f"NAME {pref.upper()}_{i + 1}\nCOLOR {CORES[i]}\nTRACE_COLOR {CORES[i]}\nTLIM {tlim}\n{CUSTOS}")
    return pasta


if __name__ == "__main__":
    for config in CONFIGS:
        print(f"{config}: {escrever_cfg(config)}")
