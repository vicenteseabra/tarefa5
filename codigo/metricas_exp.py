# -*- coding: utf-8 -*-
"""Métricas da exploração calculadas a partir do ambiente (`env.found`), depois que a simulação termina."""
from comum import NOMES_TRI
from vs.constants import VS


def sobreposicao(achadas_por_explorador):
    """(ΣVi / V) − 1 (enunciado, item 4): Vi = nº de vítimas achadas pelo explorador i, V = nº de vítimas distintas.
    Recebe uma lista de vítimas (seq) por explorador."""
    listas = [set(v) for v in achadas_por_explorador]
    V = len(set().union(*listas))
    return sum(len(v) for v in listas) / V - 1 if V else 0.0


def metricas_exploracao(env):
    """Devolve:
      por_explorador: {nome: [seq achadas]}   achadas = vítimas lidas pelo explorador
      distintas: nº de vítimas achadas por pelo menos um explorador (V)
      sobreposicao: (ΣVi / V) − 1, com Vi = vítimas achadas pelo explorador i
      estados: {nome: estado final}  (ENDED = voltou à base; DEAD = morreu)
      por_tri: {tri: (achadas distintas, total)} com tri real do env (0..3 -> VD/AM/VM/PR)"""
    por_explorador = {}
    for seq, agentes in enumerate(env.found):
        for ag in agentes:
            por_explorador.setdefault(ag.mind.NAME, []).append(seq)
    distintas_ids = {seq for seq, ags in enumerate(env.found) if ags}
    V = len(distintas_ids)
    nomes_estado = {VS.ENDED: "ENDED", VS.ACTIVE: "ACTIVE", VS.IDLE: "IDLE", VS.DEAD: "DEAD"}
    estados = {ag.mind.NAME: nomes_estado[ag._state] for ag in env.agents if ag.mind.NAME.startswith("EXP")}
    por_tri = {t: (sum(1 for s in distintas_ids if env.tri[s] == t), sum(1 for x in env.tri if x == t)) for t in NOMES_TRI}
    return {"por_explorador": por_explorador, "distintas": V, "total": env.nb_of_victims,
            "sobreposicao": sobreposicao(por_explorador.values()), "estados": estados, "por_tri": por_tri}
