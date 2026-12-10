# -*- coding: utf-8 -*-
"""Explorador: DFS online em setores.

Cada explorador parte da base sem conhecer o ambiente. A cada ciclo olha os 8 vizinhos (check_walls_and_lim, sem custo
de tempo) e anda para o primeiro livre, não visitado e do seu setor; num beco, desempilha e dá o passo inverso
(backtrack). A pilha guarda os passos da base até a posição atual, então o backtrack também é o caminho de volta.

Setores: a área em volta da base é dividida em N_EXPLORADORES fatias iguais (72°), com o ângulo medido no sentido
horário a partir de "cima". O explorador i só avança dentro da fatia centrada em 72°·i (as 8 vizinhas da base valem para
todos) e testa as direções a partir da mais próxima do centro da fatia. Os exploradores não se comunicam.

Volta à base: o simulador cobra custo_base × dificuldade da célula de destino, então voltar de B para A custa a
dificuldade de A, que já é conhecida. Esse custo é somado a cada passo (custo_volta), e o explorador passa a só
desempilhar quando o tempo restante menos custo_volta não cobre mais um passo no pior caso, ida e volta, e uma leitura."""
import math
from comum import DIF_MAX, N_EXPLORADORES
from vs.abstract_agent import AbstAgent
from vs.constants import VS
from map import Map

RAIO_LIVRE = 1      # as 8 vizinhas da base pertencem a todos os setores


def setor(indice, n_exploradores=N_EXPLORADORES):
    """(ângulo inicial, largura) da fatia do explorador `indice`, em graus."""
    largura = 360 / n_exploradores
    return (largura * indice - largura / 2) % 360, largura


def angulo(x, y):
    """Ângulo de (x, y), relativo à base, no sentido horário a partir de "cima" (y cresce para baixo)."""
    return math.degrees(math.atan2(x, -y)) % 360


def ordem_direcoes(indice, n_exploradores=N_EXPLORADORES):
    """Índices de AC_INCR (0 = cima, 45° cada, sentido horário), a partir do mais próximo do centro da fatia."""
    inicio = round(360 / n_exploradores * indice / 45) % 8
    return [(inicio + k) % 8 for k in range(8)]


class Explorer(AbstAgent):
    def __init__(self, env, config_file, resc, indice):
        """resc: socorrista mestre, que recebe o mapa e as vítimas; indice: 0..N_EXPLORADORES-1, define o setor."""
        super().__init__(env, config_file)
        self.set_state(VS.ACTIVE)
        self.resc = resc
        self.ordem = ordem_direcoes(indice)
        self.setor_inicio, self.setor_largura = setor(indice)
        self.x = 0                  # posição relativa à base
        self.y = 0
        self.map = Map()
        self.victims = {}           # seq -> ((x, y), sinais)
        self.visitadas = {(0, 0)}
        self.pilha = []             # (dx, dy, custo de voltar desse passo), da base até a posição atual
        self.custo_volta = 0.0
        self.voltando = False
        self.folga_minima = 2 * self.COST_DIAG * DIF_MAX + self.COST_READ

        self.map.add((0, 0), 1, VS.NO_VICTIM, self.check_walls_and_lim())

    def _custo_base(self, dx, dy):
        return self.COST_DIAG if (dx != 0 and dy != 0) else self.COST_LINE

    def _no_setor(self, x, y):
        if max(abs(x), abs(y)) <= RAIO_LIVRE:
            return True
        return (angulo(x, y) - self.setor_inicio) % 360 < self.setor_largura

    def _proximo_passo(self, obstaculos):
        """Primeiro vizinho livre, não visitado e do setor; None num beco."""
        for d in self.ordem:
            dx, dy = self.AC_INCR[d]
            nx, ny = self.x + dx, self.y + dy
            if obstaculos[d] == VS.CLEAR and (nx, ny) not in self.visitadas and self._no_setor(nx, ny):
                return dx, dy
        return None

    def _avancar(self, dx, dy):
        dif_origem = self.map.get((self.x, self.y))[0]
        antes = self.get_rtime()
        if self.walk(dx, dy) != VS.EXECUTED:
            self.visitadas.add((self.x + dx, self.y + dy))
            return
        base = self._custo_base(dx, dy)
        dificuldade = (antes - self.get_rtime()) / base     # tempo gasto = custo base × dificuldade do destino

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
        """Chamado pelo simulador a cada ciclo; no máximo um walk."""
        if not self.voltando and self.get_rtime() - self.custo_volta < self.folga_minima:
            self.voltando = True

        if not self.voltando:
            passo = self._proximo_passo(self.check_walls_and_lim())
            if passo is not None:
                self._avancar(*passo)
                return True

        if not self.pilha:          # de volta à base: setor todo varrido ou fim do tempo
            return self._entregar()
        self._recuar()
        return True
