# -*- coding: utf-8 -*-
"""Dados de teste sem rodar a simulação: o cenário 75x75_410v como se tivesse sido explorado por inteiro.

  vitimas_reais() -> contrato C1 com as 410 vítimas (para testar a Fase 2 sem a Fase 1)
  mapa_completo() -> Map com todas as células livres e suas dificuldades (para testar a Fase 3 sem a Fase 1)

Usa o próprio `Env` do simulador para ler os arquivos (mesmo parser, sem duplicar regras); o construtor só lê
arquivos, não abre janela. Coordenadas relativas à base, como nos exploradores."""
import comum   # coloca VictSim3 no sys.path
from comum import ENV_DIR, VICT_DATA
import os
from vs.constants import VS
from vs.environment import Env
from mapa import Map

# mesma ordem de direções de AbstAgent.AC_INCR / check_walls_and_lim
DIRECOES = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]


def ambiente():
    return Env(os.path.dirname(VICT_DATA), ENV_DIR)


def vitimas_reais(env=None):
    """{seq: ((x_rel, y_rel), sinais)}, sinais = o que read_vital_signals() devolve: [id, idade, ..., gcs, avpu]."""
    env = env or ambiente()
    bx, by = env.dic["BASE"]
    return {seq: ((x - bx, y - by), env.signals[seq][:-2]) for seq, (x, y) in enumerate(env.victims)}


def _vizinhanca(env, x, y):
    """Mesmo resultado de check_walls_and_lim() na posição absoluta (x, y)."""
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
    """Map com todas as células que não são parede (inclusive regiões que a exploração talvez não alcance)."""
    env = env or ambiente()
    bx, by = env.dic["BASE"]
    seq_por_pos = {pos: seq for seq, pos in enumerate(env.victims)}
    mapa = Map()
    for x in range(env.dic["GRID_WIDTH"]):
        for y in range(env.dic["GRID_HEIGHT"]):
            if env.obst[x][y] != VS.OBST_WALL:
                mapa.add((x - bx, y - by), env.obst[x][y], seq_por_pos.get((x, y), VS.NO_VICTIM), _vizinhanca(env, x, y))
    return mapa
