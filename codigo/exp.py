# -*- coding: utf-8 -*-
"""Explorador DFS online (Fase 1).

Cada explorador faz uma busca em profundidade a partir da base, sem conhecer o ambiente: olha os 8 vizinhos
(`check_walls_and_lim`, sem custo de tempo), anda para o primeiro livre, ainda não visitado e dentro do SEU setor, na
sua ordem de direções, e quando não há vizinho novo (beco) desempilha e dá o passo inverso (backtrack).
O próprio backtrack já é o caminho de volta; por isso a pilha só guarda passos da raiz até a posição atual.

Retorno à base: o simulador cobra `custo base do passo × dificuldade da célula de DESTINO`. Voltar de B para A custa a
dificuldade de A (já conhecida no Map; a da base é 1). Assim, ao empilhar o passo A->B soma-se em `custo_volta`
o custo exato de B->A, e ao desempilhar subtrai-se. Quando a folga `rtime - custo_volta` não comporta mais um passo
no pior caso (dificuldade DIF_MAX) + leitura + volta desse passo, o explorador passa a só desempilhar.

Coordenação (sem comunicação), modo setor: a área em volta da base é dividida em N_EXPLORADORES fatias de ângulo
igual (72° com 5 exploradores), como uma pizza. A fatia do explorador i é centrada na direção 72°·i, com o ângulo medido
a partir da base, no sentido horário, a partir de "cima" (0° = cima, 90° = direita). O explorador só AVANÇA para células
da sua fatia; as 8 vizinhas da base valem para todos, para ele conseguir sair da base. As direções são testadas a partir
da mais próxima do centro da fatia, no sentido horário. O backtrack é sempre o passo inverso de um passo já dado e
nunca é bloqueado pela fatia (as ações continuam reversíveis, como a DFS online exige)."""
import math
import comum   # coloca VictSim3 no sys.path
from comum import DIF_MAX, N_EXPLORADORES
from vs.abstract_agent import AbstAgent
from vs.constants import VS
from mapa import Map

RAIO_LIVRE = 1      # células a até 1 passo da base (as 8 vizinhas) pertencem a todos os setores


def setor(indice, n_exploradores=N_EXPLORADORES):
    """Fatia do explorador `indice` (0..n-1): (ângulo onde começa, largura), em graus. Centrada em largura·indice."""
    largura = 360 / n_exploradores
    return (largura * indice - largura / 2) % 360, largura


def angulo(x, y):
    """Ângulo da posição (x, y), relativa à base, em graus no sentido horário a partir de "cima" (y cresce para baixo)."""
    return math.degrees(math.atan2(x, -y)) % 360


def ordem_direcoes(indice, n_exploradores=N_EXPLORADORES):
    """As 8 direções (índices de AC_INCR: 0 = cima, sentido horário, 45° cada) a partir da mais próxima do centro da
    fatia do explorador, no sentido horário."""
    inicio = round(360 / n_exploradores * indice / 45) % 8
    return [(inicio + k) % 8 for k in range(8)]


class Explorer(AbstAgent):
    def __init__(self, env, config_file, resc, indice):
        """
        @param env: referência ao ambiente
        @param config_file: caminho do arquivo de configuração do explorador
        @param resc: socorrista mestre, que recebe o mapa e as vítimas ao final
        @param indice: 0..N_EXPLORADORES-1, define o setor e a ordem de direções
        """
        super().__init__(env, config_file)
        self.set_state(VS.ACTIVE)
        self.resc = resc
        self.ordem = ordem_direcoes(indice)
        self.setor_inicio, self.setor_largura = setor(indice)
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

    def _no_setor(self, x, y):
        """A célula (x, y), relativa à base, é do setor deste explorador (ou vizinha da base, que é de todos)?"""
        if max(abs(x), abs(y)) <= RAIO_LIVRE:
            return True
        return (angulo(x, y) - self.setor_inicio) % 360 < self.setor_largura

    def _proximo_passo(self, obstaculos):
        """Primeiro vizinho livre, não visitado e do setor, na ordem de direções do explorador; None se for beco."""
        for d in self.ordem:
            dx, dy = self.AC_INCR[d]
            nx, ny = self.x + dx, self.y + dy
            if obstaculos[d] == VS.CLEAR and (nx, ny) not in self.visitadas and self._no_setor(nx, ny):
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
