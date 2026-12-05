# -*- coding: utf-8 -*-
"""Explorador DFS online (Fase 1).

Cada explorador faz uma busca em profundidade a partir da base, sem conhecer o ambiente: olha os 8 vizinhos
(`check_walls_and_lim`, sem custo de tempo), anda para o primeiro livre e ainda não visitado na SUA ordem de
prioridade de direções, e quando não há vizinho novo (beco) desempilha e dá o passo inverso (backtrack).
O próprio backtrack já é o caminho de volta; por isso a pilha só guarda passos da raiz até a posição atual.

Retorno à base: o simulador cobra `custo base do passo × dificuldade da célula de DESTINO`. Voltar de B para A custa a
dificuldade de A (já conhecida no Map; a da base é 1). Assim, ao empilhar o passo A->B soma-se em `custo_volta`
o custo exato de B->A, e ao desempilhar subtrai-se. Quando a folga `rtime - custo_volta` não comporta mais um passo
no pior caso (dificuldade DIF_MAX) + leitura + volta desse passo, o explorador passa a só desempilhar.

Coordenação (sem comunicação): o explorador i (0..4) começa a varrer as direções em (i*8)//5 (0, 1, 3, 4, 6) e segue
em ordem circular, de modo que cada um abre caminho para um setor diferente a partir da base."""
import comum   # coloca VictSim3 no sys.path
from comum import DIF_MAX, N_EXPLORADORES
from vs.abstract_agent import AbstAgent
from vs.constants import VS
from mapa import Map


def ordem_direcoes(indice, n_exploradores=N_EXPLORADORES):
    """Permutação circular das 8 direções começando em (indice*8)//n_exploradores. indice: 0..n-1."""
    inicio = (indice * 8) // n_exploradores
    return [(inicio + k) % 8 for k in range(8)]


class Explorer(AbstAgent):
    def __init__(self, env, config_file, resc, indice):
        """
        @param env: referência ao ambiente
        @param config_file: caminho do arquivo de configuração do explorador
        @param resc: socorrista mestre, que recebe o mapa e as vítimas ao final
        @param indice: 0..N_EXPLORADORES-1, define a prioridade de direções
        """
        super().__init__(env, config_file)
        self.set_state(VS.ACTIVE)
        self.resc = resc
        self.ordem = ordem_direcoes(indice)
        self.x = 0                  # posição relativa à base
        self.y = 0
        self.map = Map()
        self.victims = {}           # seq -> ((x, y), sinais)  (contrato C1)
        self.visitadas = {(0, 0)}
        self.pilha = []             # (dx, dy, custo_do_retorno_desse_passo), da raiz até a posição atual
        self.custo_volta = 0.0      # custo exato de voltar à base seguindo a pilha
        self.voltando = False
        # folga mínima para dar mais um passo no pior caso, ler a vítima e ainda ter como voltar desse passo
        self.folga_minima = 2 * self.COST_DIAG * DIF_MAX + self.COST_READ

        self.map.add((0, 0), 1, VS.NO_VICTIM, self.check_walls_and_lim())

    def _custo_base(self, dx, dy):
        return self.COST_DIAG if (dx != 0 and dy != 0) else self.COST_LINE

    def _proximo_passo(self, obstaculos):
        """Primeiro vizinho livre e não visitado na ordem de prioridade do explorador; None se for beco."""
        for d in self.ordem:
            dx, dy = self.AC_INCR[d]
            if obstaculos[d] == VS.CLEAR and (self.x + dx, self.y + dy) not in self.visitadas:
                return dx, dy
        return None

    def _avancar(self, dx, dy):
        dif_origem = self.map.get((self.x, self.y))[0]      # dificuldade da célula de onde sai = custo do passo de volta
        antes = self.get_rtime()
        if self.walk(dx, dy) != VS.EXECUTED:
            self.visitadas.add((self.x + dx, self.y + dy))   # não tentar de novo (não deveria ocorrer)
            return
        base = self._custo_base(dx, dy)
        dificuldade = (antes - self.get_rtime()) / base

        custo_retorno = base * dif_origem
        self.pilha.append((dx, dy, custo_retorno))
        self.custo_volta += custo_retorno
        self.x += dx
        self.y += dy
        self.visitadas.add((self.x, self.y))

        seq = self.check_for_victim()
        if seq != VS.NO_VICTIM:
            sinais = self.read_vital_signals()
            if sinais != VS.TIME_EXCEEDED:
                self.victims[seq] = ((self.x, self.y), sinais)
        self.map.add((self.x, self.y), dificuldade, seq, self.check_walls_and_lim())

    def _recuar(self):
        """Desempilha um passo e dá o passo inverso (backtrack do DFS e retorno à base são a mesma operação)."""
        dx, dy, custo_retorno = self.pilha.pop()
        if self.walk(-dx, -dy) == VS.EXECUTED:
            self.x -= dx
            self.y -= dy
            self.custo_volta -= custo_retorno
        else:
            print(f"{self.NAME}: falha ao recuar em ({self.x - dx}, {self.y - dy}), rtime: {self.get_rtime()}")

    def _entregar(self):
        print(f"{self.NAME}: rtime {self.get_rtime():.2f}, {len(self.victims)} vítimas, acionando o MESTRE")
        self.resc.merge_maps(self.NAME, self.map, self.victims)
        return False

    def deliberate(self) -> bool:
        """Chamado pelo simulador a cada ciclo; executa no máximo um walk."""
        if not self.voltando and self.get_rtime() - self.custo_volta < self.folga_minima:
            self.voltando = True

        if not self.voltando:
            passo = self._proximo_passo(self.check_walls_and_lim())
            if passo is not None:
                self._avancar(*passo)
                return True
            # beco sem saída: backtrack (se a pilha esvaziou, o DFS varreu tudo o que era alcançável)

        if not self.pilha:
            return self._entregar()
        self._recuar()
        return True
