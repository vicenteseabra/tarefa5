# -*- coding: utf-8 -*-
"""Arquivos de configuração dos agentes em cfg/ (exp_1..5.txt e soc_1..5.txt), com os custos das ações do esqueleto do
professor e os TLIM da rodada. main.py os regrava antes de cada simulação.
Uso avulso: python gerar_cfg.py [relaxada|restrita]   (padrão: relaxada)"""
import os
import sys
from comum import CFG, CONFIGS, N_EXPLORADORES, N_SOCORRISTAS

CORES = [(205, 51, 51), (0, 191, 255), (50, 205, 50), (255, 165, 0), (186, 85, 211)]   # agente i usa CORES[i]
CUSTOS = "COST_LINE 1.0\nCOST_DIAG 1.5\nCOST_READ 2.0\nCOST_FIRST_AID 1.0\n"


def escrever_cfg(tlims):
    """tlims = (TLIM exploração, TLIM socorro). Devolve a pasta cfg/."""
    tlim_exp, tlim_soc = tlims
    os.makedirs(CFG, exist_ok=True)
    agentes = [("exp", i, tlim_exp) for i in range(N_EXPLORADORES)] + [("soc", i, tlim_soc) for i in range(N_SOCORRISTAS)]
    for pref, i, tlim in agentes:
        with open(os.path.join(CFG, f"{pref}_{i + 1}.txt"), "w") as f:
            f.write(f"NAME {pref.upper()}_{i + 1}\nCOLOR {CORES[i]}\nTRACE_COLOR {CORES[i]}\nTLIM {tlim:g}\n{CUSTOS}")
    return CFG


if __name__ == "__main__":
    config = sys.argv[1] if len(sys.argv) > 1 else "relaxada"
    print(f"{config}: {escrever_cfg(CONFIGS[config])}")
