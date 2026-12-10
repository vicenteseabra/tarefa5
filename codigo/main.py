# -*- coding: utf-8 -*-
"""Sistema multiagente de socorro (Tarefa 5): ponto de entrada das três fases.
  Fase 1: 5 exploradores (DFS online) entregam o mapa e as vítimas ao socorrista mestre (SOC_1);
  Fase 2: o mestre planeja (classificação, regressão, K-Means, atribuição, AG) e entrega as sequências a cada socorrista;
  Fase 3: os 5 socorristas socorrem com A*, cortam o que não cabe no tempo e voltam à base.

Uso no cenário de referência (75x75_410v, o do relatório):
    python main.py [relaxada|restrita] [--janela]      (sem config: roda as duas, uma depois da outra)
Uso em outro cenário (ex.: o teste cego):
    python main.py --ambiente PASTA --vitimas PASTA --tlim EXPLORACAO SOCORRO [--nome NOME] [--janela]
  --ambiente: pasta com env_config.txt, env_obst.txt e env_victims.txt
  --vitimas:  pasta com o data.csv dos sinais vitais (ou o próprio data.csv)
  --tlim:     TLIM da exploração e TLIM do socorro
  --nome:     nome da rodada (padrão: teste_cego); grava em cfg/<nome>/ e saida/<nome>/

Sem --janela, o pygame roda sem tela (SDL dummy) e o input final do simulador é respondido sozinho.
Grava em saida/<config>/: cluster_<número da sequência>.txt (sequências de socorro, arquivos da entrega) e resultados.json (o que
aconteceu na simulação, segundo o próprio simulador). Nas configs do enunciado, resultados.py monta as tabelas em
saida/tabelas.md (com uma config só, a outra entra com o resultados.json que já estiver em saida/); em outro cenário,
em saida/<nome>/tabelas.md."""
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

import comum
from comum import CONFIGS, ENV_DIR, N_EXPLORADORES, N_SOCORRISTAS, NOMES_TRI, SAIDA, VICT_DATA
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
    """Pasta do ambiente pronta para o Env do simulador. O leitor do simulador quebra com "BASE 30, 40" (espaço depois
    da vírgula, como no 75x75_410v original) e com linhas em branco no env_config.txt; nesses casos usa uma cópia
    temporária com o env_config.txt corrigido. Os arquivos originais não são alterados."""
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


def rodar(config, tlims, pasta_ambiente, pasta_vitimas):
    """Roda a simulação completa. Devolve o ambiente e o socorrista mestre."""
    pasta = escrever_cfg(config, tlims)
    env = Env(pasta_vitimas, preparar_ambiente(pasta_ambiente))
    soc = [Rescuer(env, os.path.join(pasta, f"soc_{i + 1}.txt")) for i in range(N_SOCORRISTAS)]
    exp = [Explorer(env, os.path.join(pasta, f"exp_{i + 1}.txt"), soc[0], i) for i in range(N_EXPLORADORES)]
    for s in soc:
        s.set_rescuers(soc)
    if not GUI:
        sys.stdin = io.StringIO("\n")      # o env.run() pede um Enter ao terminar
    env.run()
    return env, soc[0]


def coletar(env, mestre, config, tlims):
    """O que aconteceu na simulação, por agente (valores do simulador: estado, tempo consumido, vítimas encontradas e
    salvas) e, nos socorristas, o que eles planejaram (sequência recebida, socorridas, puladas, custo do trajeto A*)."""
    agentes = {}
    for phy in env.agents:
        ag = phy.mind
        dados = {"estado": NOMES_ESTADO[phy._state], "tlim": ag.TLIM, "consumido": ag.TLIM - phy._rtime,
                 "encontradas": phy._get_found_victims(), "salvas": phy._get_saved_victims()}
        if isinstance(ag, Rescuer) and ag.plano_socorro is not None:
            p = ag.plano_socorro
            dados.update(sequencias=[{"seq": v.numero, "vitimas": v.vitimas, "socorridas": v.socorridas,
                                      "puladas": v.puladas, "custo_trajeto": v.custo_trajeto} for v in p.viagens],
                         socorridas=p.socorridas, puladas=p.puladas,
                         custo_trajeto=p.custo_trajeto, tempo_planejado=p.tempo_total)
        agentes[ag.NAME] = dados
    return {"config": config, "tlim_exploracao": tlims[0], "tlim_socorro": tlims[1],
            "n_vitimas": env.nb_of_victims, "celulas_mapa": len(mestre.map.map_data), "agentes": agentes}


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
        if "sequencias" in a:
            total = sum(len(s["vitimas"]) for s in a["sequencias"])
            print(f"{nome}: estado {a['estado']}, {len(a['sequencias'])} sequências, salvou {len(a['salvas'])} de {total}, "
                  f"custo A* {a['custo_trajeto']:.2f}, consumido {a['consumido']:.2f} de {a['tlim']:.0f}")


def simular(config, tlims, pasta_ambiente, pasta_vitimas):
    """Roda uma simulação e grava as sequências e o resultados.json em saida/<config>/."""
    env, mestre = rodar(config, tlims, pasta_ambiente, pasta_vitimas)
    pasta = os.path.join(SAIDA, config)
    gravar_sequencias(mestre.plano, pasta)
    dados = coletar(env, mestre, config, tlims)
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
            simular(config, CONFIGS[config], ENV_DIR, os.path.dirname(VICT_DATA))
        gerar_tabelas()
        print(f"tabelas (Tabela 1 e acumulada) -> {os.path.join(SAIDA, 'tabelas.md')}")
