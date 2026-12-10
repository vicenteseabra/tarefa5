# -*- coding: utf-8 -*-
"""Dados para os testes sem simulação: o cenário 75x75_410v como se tivesse sido explorado por inteiro.

  vitimas_reais() -> as 410 vítimas no formato que os exploradores entregam
  mapa_completo() -> Map com todas as células livres e suas dificuldades
  custos_cfg()    -> COST_LINE, COST_DIAG, COST_READ e COST_FIRST_AID do cfg que os agentes leem

Os arquivos são lidos pelo próprio Env do simulador (o construtor não abre janela). Coordenadas relativas à base."""
import os
from comum import CFG, ENV_DIR, VICT_DIR
from vs.constants import VS
from vs.environment import Env
from map import Map

DIRECOES = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]   # ordem de AbstAgent.AC_INCR


def ambiente():
    return Env(VICT_DIR, ENV_DIR)


def vitimas_reais(env=None):
    """{seq: ((x_rel, y_rel), sinais)}, com sinais = o que read_vital_signals() devolve: [id, idade, ..., gcs, avpu]."""
    env = env or ambiente()
    bx, by = env.dic["BASE"]
    return {seq: ((x - bx, y - by), env.signals[seq][:-2]) for seq, (x, y) in enumerate(env.victims)}


def custos_cfg(arquivo=os.path.join(CFG, "soc_1.txt")):
    return {chave: float(valor) for chave, valor in (l.split() for l in open(arquivo) if l.startswith("COST_"))}


def _vizinhanca(env, x, y):
    """O que check_walls_and_lim() devolveria na posição absoluta (x, y)."""
    w, h = env.dic["GRID_WIDTH"], env.dic["GRID_HEIGHT"]
    res = []
    for dx, dy in DIRECOES:
        nx, ny = x + dx, y + dy
        if not (0 <= nx < w and 0 <= ny < h):
            res.append(VS.END)
        elif env.obst[nx][ny] == VS.OBST_WALL:
            res.append(VS.WALL)
        else:
            res.append(VS.CLEAR)
    return res


def mapa_completo(env=None):
    """Map com todas as células que não são parede, inclusive bolsões que a exploração não alcançaria."""
    env = env or ambiente()
    bx, by = env.dic["BASE"]
    seq_por_pos = {pos: seq for seq, pos in enumerate(env.victims)}
    mapa = Map()
    for x in range(env.dic["GRID_WIDTH"]):
        for y in range(env.dic["GRID_HEIGHT"]):
            if env.obst[x][y] != VS.OBST_WALL:
                mapa.add((x - bx, y - by), env.obst[x][y], seq_por_pos.get((x, y), VS.NO_VICTIM), _vizinhanca(env, x, y))
    return mapa
