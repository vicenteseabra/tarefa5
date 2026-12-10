# -*- coding: utf-8 -*-
"""Sistema multiagente de socorro: 5 exploradores (DFS online) entregam o mapa e as vítimas ao socorrista mestre
(SOC_1); o mestre prevê tri e sobr, agrupa e atribui os grupos; cada socorrista ordena o seu grupo com o AG, socorre
com o A*, pula o que não cabe no tempo e volta à base.

Cenário de referência (datasets/env/75x75_410v com datasets/vict/410v):
    python main.py [relaxada|restrita] [--janela]        (sem config: roda as duas)
Outro cenário (ex.: o teste cego):
    python main.py --ambiente PASTA --vitimas PASTA --tlim EXPLORACAO SOCORRO [--nome NOME] [--janela]
  --ambiente: pasta com env_config.txt, env_obst.txt e env_victims.txt (ex.: datasets/env/94x94_408v)
  --vitimas:  pasta com o data.csv (ex.: datasets/vict/408v)
  --tlim:     TLIM da exploração e TLIM do socorro
  --nome:     pasta de saída em saida/ (padrão: teste_cego)

Sem --janela, o pygame roda sem tela e o Enter que o simulador pede no fim é respondido sozinho.
Grava cfg/ (TLIM da rodada) e, em saida/<config>/, os cluster_<socorrista>.txt e o resultados.json; depois, as tabelas
(saida/tabelas.md nas configs do enunciado, saida/<nome>/tabelas.md em outro cenário)."""
import argparse
import io
import json
import os
import re
import shutil
import sys
import tempfile

GUI = "--janela" in sys.argv
sys.stdout.reconfigure(encoding="utf-8")
if not GUI:
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"

from comum import CONFIGS, ENV_DIR, N_EXPLORADORES, N_SOCORRISTAS, NOMES_TRI, SAIDA, VICT_DIR
from vs.constants import VS
from vs.environment import Env
from exp import Explorer
from soc import Rescuer
from gerar_cfg import escrever_cfg
from metricas_exp import metricas_exploracao
from planejamento import gravar_sequencias
from resultados import gerar as gerar_tabelas, gerar_unica

NOMES_ESTADO = {VS.ENDED: "ENDED", VS.ACTIVE: "ACTIVE", VS.IDLE: "IDLE", VS.DEAD: "DEAD"}


def preparar_ambiente(pasta):
    """O leitor do simulador quebra com "BASE x, y" (espaço depois da vírgula) e com linhas em branco no
    env_config.txt; nesses casos devolve uma cópia temporária corrigida. Os arquivos originais não mudam."""
    with open(os.path.join(pasta, "env_config.txt"), encoding="utf-8") as f:
        linhas = f.read().splitlines()
    corrigidas = [re.sub(r"^\s*BASE\s+(\d+)\s*,\s*(\d+)\s*$", r"BASE \1,\2", l) for l in linhas if l.strip()]
    if corrigidas == linhas:
        return pasta
    copia = tempfile.mkdtemp(prefix="ambiente_")
    for nome in ("env_obst.txt", "env_victims.txt"):
        shutil.copy(os.path.join(pasta, nome), copia)
    with open(os.path.join(copia, "env_config.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(corrigidas) + "\n")
    print(f"aviso: env_config.txt com 'BASE x, y' ou linha em branco; usando uma cópia corrigida em {copia}")
    return copia


def rodar(tlims, pasta_ambiente, pasta_vitimas):
    """Roda a simulação completa. Devolve o ambiente e os socorristas (o mestre é o primeiro)."""
    pasta = escrever_cfg(tlims)
    env = Env(pasta_vitimas, preparar_ambiente(pasta_ambiente))
    soc = [Rescuer(env, os.path.join(pasta, f"soc_{i + 1}.txt")) for i in range(N_SOCORRISTAS)]
    exp = [Explorer(env, os.path.join(pasta, f"exp_{i + 1}.txt"), soc[0], i) for i in range(N_EXPLORADORES)]
    for s in soc:
        s.set_rescuers(soc)
    if not GUI:
        sys.stdin = io.StringIO("\n")
    env.run()
    return env, soc


def coletar(env, soc, config, tlims):
    """Por agente, o que o simulador registrou (estado, tempo consumido, encontradas, salvas) e, nos socorristas, o
    que eles planejaram (sequência, socorridas, puladas, custo do trajeto A*)."""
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
    return {"config": config, "tlim_exploracao": tlims[0], "tlim_socorro": tlims[1],
            "n_vitimas": env.nb_of_victims, "celulas_mapa": len(soc[0].map.map_data), "agentes": agentes}


def imprimir_resumo(env, dados):
    m = metricas_exploracao(env)
    print(f"\n===== config {dados['config']} (TLIM exploração = {dados['tlim_exploracao']:g}, "
          f"socorro = {dados['tlim_socorro']:g}) =====")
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


def simular(config, tlims, pasta_ambiente, pasta_vitimas):
    """Roda uma simulação e grava as sequências e o resultados.json em saida/<config>/."""
    env, soc = rodar(tlims, pasta_ambiente, pasta_vitimas)
    pasta = os.path.join(SAIDA, config)
    gravar_sequencias({k + 1: s.sequencia for k, s in enumerate(soc)}, pasta)
    dados = coletar(env, soc, config, tlims)
    with open(os.path.join(pasta, "resultados.json"), "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    imprimir_resumo(env, dados)
    print(f"sequências (cluster_*.txt) e resultados.json -> {pasta}")


def ler_argumentos():
    p = argparse.ArgumentParser(description="Sistema multiagente de socorro (Tarefa 5).")
    p.add_argument("configs", nargs="*", metavar="config", help=f"configs do enunciado: {', '.join(CONFIGS)}")
    p.add_argument("--janela", action="store_true", help="mostra a janela do simulador")
    p.add_argument("--ambiente", help="pasta do ambiente (env_config.txt, env_obst.txt, env_victims.txt)")
    p.add_argument("--vitimas", help="pasta com o data.csv das vítimas (ou o próprio data.csv)")
    p.add_argument("--tlim", nargs=2, type=float, metavar=("EXPLORACAO", "SOCORRO"), help="TLIM de exploração e de socorro")
    p.add_argument("--nome", default="teste_cego", help="nome da rodada em outro cenário (padrão: teste_cego)")
    a = p.parse_args()
    if invalidas := [c for c in a.configs if c not in CONFIGS]:
        p.error(f"config desconhecida: {', '.join(invalidas)} (use {', '.join(CONFIGS)})")
    outro_cenario = a.ambiente or a.vitimas or a.tlim
    if outro_cenario:
        if a.configs:
            p.error("use as configs do enunciado OU --ambiente/--vitimas/--tlim, não os dois")
        if not (a.ambiente and a.vitimas and a.tlim):
            p.error("em outro cenário, --ambiente, --vitimas e --tlim são obrigatórios")
        if a.nome in CONFIGS:
            p.error(f"--nome não pode ser {a.nome} (é uma config do enunciado)")
        if os.path.isfile(a.vitimas):
            a.vitimas = os.path.dirname(os.path.abspath(a.vitimas))
        for arquivo in [os.path.join(a.ambiente, n) for n in ("env_config.txt", "env_obst.txt", "env_victims.txt")] + \
                       [os.path.join(a.vitimas, "data.csv")]:
            if not os.path.isfile(arquivo):
                p.error(f"arquivo não encontrado: {arquivo}")
    return a


if __name__ == "__main__":
    args = ler_argumentos()
    if args.ambiente:
        simular(args.nome, tuple(args.tlim), args.ambiente, args.vitimas)
        print(gerar_unica(args.nome, os.path.join(args.vitimas, "data.csv")))
        print(f"tabelas -> {os.path.join(SAIDA, args.nome, 'tabelas.md')}")
    else:
        for config in args.configs or list(CONFIGS):
            simular(config, CONFIGS[config], ENV_DIR, VICT_DIR)
        gerar_tabelas()
        print(f"tabelas (Tabela 1 e acumulada) -> {os.path.join(SAIDA, 'tabelas.md')}")
