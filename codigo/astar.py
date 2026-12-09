# -*- coding: utf-8 -*-
"""A* sobre o mapa explorado (Fase 3): o caminho do socorrista entre a base e as vítimas (enunciado, §2.6).

    AEstrela(mapa, custo_linha, custo_diag).caminho(origem, destino) -> (ações [(dx, dy)], custo)

Grafo: as células do `Map` fundido pelo mestre (só as visitadas pelos exploradores, logo livres e com dificuldade
conhecida), com os 8 vizinhos de `AbstAgent.AC_INCR`. Como no simulador, um passo diagonal só depende da célula de
destino (as quinas não são testadas).

Custo g(n): soma dos custos dos passos desde a origem, com o mesmo custo que o simulador desconta em `walk`
(`physical_agent._walk`):
    c(n -> n') = custo_base(n -> n') × dificuldade(n'),   custo_base = custo_linha (reto) ou custo_diag (diagonal).
A dificuldade é a da célula de DESTINO, então c(a -> b) != c(b -> a) em geral: a volta à base precisa de uma busca
própria (vítima -> base), não serve inverter o caminho de ida.

Heurística h(n): distância octil até o destino, escalada pela menor dificuldade do mapa (d_min):
    h(n) = d_min × [custo_linha × (Δx + Δy) + (custo_diag − 2 × custo_linha) × min(Δx, Δy)]
A octil é o menor custo base entre duas células num grid de 8 vizinhos sem obstáculos (min(Δx, Δy) diagonais e o
resto em linha reta), desde que custo_linha <= custo_diag <= 2 × custo_linha (aqui 1,0 e 1,5).
 - Consistente: para vizinhos n e n', octil(n) <= custo_base(n -> n') + octil(n') (desigualdade triangular, pois
   custo_base(n -> n') = octil(n, n')). Multiplicando por d_min e usando d_min × custo_base(n -> n') <= c(n -> n'),
   obtém-se h(n) <= c(n -> n') + h(n').
 - Admissível: consequência da consistência com h(destino) = 0 (somando a desigualdade ao longo de qualquer caminho).
 - d_min é LIDO do mapa: há células com dificuldade 0,5 < 1, e com d_min = 1 a heurística superestimaria o custo.
Com h consistente, um nó retirado da fila já tem g ótimo, então nunca é reaberto."""
import heapq
from itertools import count
import comum   # coloca VictSim3 no sys.path
from vs.abstract_agent import AbstAgent

DIRECOES = list(AbstAgent.AC_INCR.values())   # mesma ordem de walk / check_walls_and_lim


class AEstrela:
    def __init__(self, mapa, custo_linha, custo_diag):
        assert custo_linha <= custo_diag <= 2 * custo_linha, "a octil só é admissível com linha <= diag <= 2*linha"
        self.celulas = mapa.map_data                     # (x, y) -> (dificuldade, seq, ações)
        self.custo_linha = custo_linha
        self.custo_diag = custo_diag
        self.d_min = min(dif for dif, _, _ in self.celulas.values())
        self._cache = {}                                 # (origem, destino) -> (ações, custo)

    def custo_passo(self, dx, dy, destino):
        """Custo que o simulador desconta ao andar (dx, dy) até a célula `destino`."""
        base = self.custo_diag if dx != 0 and dy != 0 else self.custo_linha
        return base * self.celulas[destino][0]

    def h(self, n, destino):
        dx, dy = abs(n[0] - destino[0]), abs(n[1] - destino[1])
        return self.d_min * (self.custo_linha * (dx + dy) + (self.custo_diag - 2 * self.custo_linha) * min(dx, dy))

    def caminho(self, origem, destino):
        """Ações (dx, dy) de menor custo de `origem` até `destino` e o custo total. Resultado guardado em cache."""
        chave = (origem, destino)
        if chave not in self._cache:
            self._cache[chave] = self._buscar(origem, destino)
        return self._cache[chave]

    def _buscar(self, origem, destino):
        if origem not in self.celulas or destino not in self.celulas:
            raise ValueError(f"A*: {origem} ou {destino} fora do mapa")
        g = {origem: 0.0}
        veio_de = {}                                     # célula -> (célula anterior, (dx, dy))
        desempate = count()                              # f igual: ordem de inserção (determinístico)
        aberta = [(self.h(origem, destino), next(desempate), origem)]
        fechada = set()
        while aberta:
            _, _, n = heapq.heappop(aberta)
            if n == destino:
                return self._acoes(veio_de, destino), g[destino]
            if n in fechada:
                continue
            fechada.add(n)
            for dx, dy in DIRECOES:
                viz = (n[0] + dx, n[1] + dy)
                if viz not in self.celulas or viz in fechada:
                    continue
                g_viz = g[n] + self.custo_passo(dx, dy, viz)
                if g_viz < g.get(viz, float("inf")):
                    g[viz] = g_viz
                    veio_de[viz] = (n, (dx, dy))
                    heapq.heappush(aberta, (g_viz + self.h(viz, destino), next(desempate), viz))
        raise ValueError(f"A*: sem caminho de {origem} a {destino} no mapa")

    @staticmethod
    def _acoes(veio_de, destino):
        acoes, n = [], destino
        while n in veio_de:
            n, passo = veio_de[n]
            acoes.append(passo)
        return acoes[::-1]
