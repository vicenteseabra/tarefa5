# -*- coding: utf-8 -*-
"""Verificação do A* (passo 1 da Fase 3), sem simulador, sobre fixtures.mapa_completo(). Uso: python testar_astar.py
  (a) custo ótimo: igual ao de um Dijkstra independente (escrito aqui, sem reusar o A*) em 200 pares, nos dois sentidos;
  (b) ações coerentes: seguidas a partir da origem, só passam por células do mapa, chegam ao destino e somam o custo;
  (c) heurística consistente (h(n) <= c(n, n') + h(n') em toda aresta) e admissível (h(n) <= h*(n) em toda célula);
  (d) casos limite: origem == destino; célula fora do mapa.
Falha com AssertionError se algo não vale."""
import heapq
import os
import random
import time
from comum import CFG, SEED
from fixtures import mapa_completo
from astar import AEstrela, DIRECOES

TOL = 1e-9
BASE = (0, 0)


def custos_cfg(arquivo=os.path.join(CFG, "relaxada", "soc_1.txt")):
    """COST_LINE e COST_DIAG do mesmo arquivo de configuração que o socorrista lê."""
    valores = dict(l.split() for l in open(arquivo) if l.startswith("COST_"))
    return float(valores["COST_LINE"]), float(valores["COST_DIAG"])


def dijkstra(celulas, fonte, custo_linha, custo_diag, reverso=False):
    """Custo mínimo de `fonte` até cada célula (reverso=False) ou de cada célula até `fonte` (reverso=True).
    Passo u -> v custa custo_base × dificuldade(v)."""
    dist, fila = {fonte: 0.0}, [(0.0, fonte)]
    while fila:
        d, u = heapq.heappop(fila)
        if d > dist[u]:
            continue
        for dx, dy in DIRECOES:
            base = custo_diag if dx and dy else custo_linha
            if reverso:                       # aresta v -> u, com v = u - (dx, dy): custa base × dificuldade(u)
                v, c = (u[0] - dx, u[1] - dy), base * celulas[u][0]
            else:                             # aresta u -> v: custa base × dificuldade(v)
                v = (u[0] + dx, u[1] + dy)
                c = base * celulas[v][0] if v in celulas else None
            if v in celulas and d + c < dist.get(v, float("inf")):
                dist[v] = d + c
                heapq.heappush(fila, (dist[v], v))
    return dist


def seguir(astar, origem, acoes):
    """Executa as ações sobre o mapa como o simulador faria; devolve (posição final, custo)."""
    pos, custo = origem, 0.0
    for dx, dy in acoes:
        pos = (pos[0] + dx, pos[1] + dy)
        assert pos in astar.celulas, f"ação leva para fora do mapa: {pos}"
        custo += astar.custo_passo(dx, dy, pos)
    return pos, custo


if __name__ == "__main__":
    mapa = mapa_completo()
    linha, diag = custos_cfg()
    astar = AEstrela(mapa, linha, diag)
    celulas = astar.celulas
    print(f"mapa completo: {len(celulas)} células livres, d_min = {astar.d_min}, custos linha/diag = {linha}/{diag}")
    rng = random.Random(SEED)
    # o mapa completo tem bolsões cercados por paredes; o mapa explorado não (só tem células alcançadas a partir da base).
    # Vizinhança de 8 sem restrição de quina é simétrica, então "alcançável a partir da base" = "alcança a base".
    todas = sorted(dijkstra(celulas, BASE, linha, diag))
    isoladas = sorted(set(celulas) - set(todas))
    print(f"   {len(todas)} alcançáveis a partir da base; {len(isoladas)} em bolsões isolados (ficam fora dos sorteios)")

    # (a) + (b): 20 origens (a base e 19 sorteadas) x 10 destinos sorteados = 200 pares, nos dois sentidos
    origens = [BASE] + rng.sample(todas, 19)
    t_astar = t_dij = 0.0
    assimetria = 0.0
    for o in origens:
        t0 = time.perf_counter()
        ida, volta = dijkstra(celulas, o, linha, diag), dijkstra(celulas, o, linha, diag, reverso=True)
        t_dij += time.perf_counter() - t0
        for d in rng.sample(todas, 10):
            for a, b, esperado in ((o, d, ida[d]), (d, o, volta[d])):
                t0 = time.perf_counter()
                acoes, custo = astar.caminho(a, b)
                t_astar += time.perf_counter() - t0
                assert abs(custo - esperado) < TOL, f"{a}->{b}: A* {custo} != Dijkstra {esperado}"
                fim, soma = seguir(astar, a, acoes)
                assert fim == b and abs(soma - custo) < TOL, f"{a}->{b}: ações chegam em {fim} somando {soma}, custo {custo}"
            assimetria = max(assimetria, abs(ida[d] - volta[d]))
    print(f"OK (a, b): 400 buscas (200 pares x 2 sentidos) com o custo do Dijkstra; ações chegam ao destino somando o custo")
    print(f"   maior diferença ida x volta num par: {assimetria:.2f} (custo assimétrico tratado)")

    # (c): consistência em toda aresta e admissibilidade em toda célula, para a base e 5 destinos sorteados
    destinos = [BASE] + rng.sample(todas, 5)
    for dest in destinos:
        h_real = dijkstra(celulas, dest, linha, diag, reverso=True)    # h*(n) = custo mínimo de n até dest
        for n in todas:
            assert astar.h(n, dest) <= h_real[n] + TOL, f"h inadmissível em {n} -> {dest}"
            for dx, dy in DIRECOES:
                viz = (n[0] + dx, n[1] + dy)
                if viz in celulas:
                    assert astar.h(n, dest) <= astar.custo_passo(dx, dy, viz) + astar.h(viz, dest) + TOL, \
                        f"h inconsistente na aresta {n} -> {viz} (destino {dest})"
        assert astar.h(dest, dest) == 0
    print(f"OK (c): h consistente em todas as arestas e admissível em todas as células, para {len(destinos)} destinos")

    # (d): casos limite
    assert astar.caminho(BASE, BASE) == ([], 0.0)
    for impossivel in [(10 ** 6, 0)] + isoladas[:1]:
        try:
            astar.caminho(BASE, impossivel)
            raise AssertionError(f"destino {impossivel} deveria falhar")
        except ValueError:
            pass
    print("OK (d): origem == destino -> ([], 0); destino fora do mapa ou isolado -> ValueError")
    print(f"tempo: A* {t_astar:.2f} s nas 400 buscas; Dijkstra {t_dij:.2f} s (40 buscas completas)")
