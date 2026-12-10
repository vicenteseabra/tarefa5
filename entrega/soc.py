# -*- coding: utf-8 -*-
"""Socorristas. O mestre (SOC_1) recebe os mapas e as vítimas dos exploradores (merge_maps). Quando chega o último,
prevê tri e sobr, agrupa as vítimas e atribui os grupos (planejamento.agrupar_e_atribuir), e entrega a cada socorrista
o mapa fundido e o seu grupo (do_rescue). Cada socorrista ordena o seu grupo com o AG, monta o plano de ações com o A*
(montar_plano) e executa uma ação por ciclo (deliberate), deixando o kit (first_aid) em cada vítima."""
from typing import NamedTuple
from comum import N_EXPLORADORES, N_SOCORRISTAS
from vs.abstract_agent import AbstAgent
from vs.constants import VS
from map import Map
from planejamento import agrupar_e_atribuir, sequenciar
from astar import AEstrela

BASE = (0, 0)           # coordenadas relativas à base
FOLGA = 1e-6            # margem de ponto flutuante no orçamento de tempo


class PlanoSocorro(NamedTuple):
    acoes: list             # [(dx, dy, tem_vitima)]: um walk por ciclo, e first_aid quando tem_vitima
    socorridas: list        # vítimas socorridas, na ordem
    puladas: list           # vítimas que não couberam no tempo
    custo_trajeto: float    # só a caminhada (custos do A*)
    tempo_total: float      # caminhada + kits


def montar_plano(astar, vitimas, sequencia, tlim, custo_kit):
    """Plano de ações: sai da base, socorre as vítimas na ordem da `sequencia` e volta à base dentro do `tlim`, sempre
    por caminhos do A*. Uma vítima só entra se ainda couber ir até ela, deixar o kit e voltar dela à base:
        gasto + custo(pos -> vítima) + custo_kit + custo(vítima -> base) <= tlim − FOLGA;
    senão é pulada e testa-se a seguinte. Assim o tempo que sobra sempre cobre a volta, e o retorno final (A* da última
    vítima socorrida até a base) cabe. A volta é uma busca própria, porque o custo depende da célula de destino."""
    pos, caminhada, acoes, socorridas, puladas = BASE, 0.0, [], [], []
    for seq in sequencia:
        alvo = vitimas[seq][0]
        ida, custo_ida = astar.caminho(pos, alvo)
        _, custo_volta = astar.caminho(alvo, BASE)
        gasto = caminhada + custo_kit * len(socorridas)
        if gasto + custo_ida + custo_kit + custo_volta > tlim - FOLGA:
            puladas.append(seq)
            continue
        assert ida, f"vítima {seq} em {alvo}: já estou nela, não há passo onde marcar o kit"
        acoes += [(dx, dy, False) for dx, dy in ida[:-1]] + [(*ida[-1], True)]
        caminhada += custo_ida
        socorridas.append(seq)
        pos = alvo
    volta, custo_volta = astar.caminho(pos, BASE)
    acoes += [(dx, dy, False) for dx, dy in volta]
    caminhada += custo_volta
    return PlanoSocorro(acoes, socorridas, puladas, caminhada, caminhada + custo_kit * len(socorridas))


class Rescuer(AbstAgent):
    def __init__(self, env, config_file):
        super().__init__(env, config_file)
        self.map = Map()
        self.victims = {}           # seq -> ((x, y), sinais), de todos os exploradores (só no mestre)
        self.grupos = None          # só no mestre: {1..5: grupo de cada socorrista}
        self.sequencia = []         # o grupo deste socorrista, na ordem dada pelo AG
        self.plano_socorro = None
        self.plan = []              # ações ainda por executar
        self.explorers_remaining = {f"EXP_{i + 1}" for i in range(N_EXPLORADORES)}
        self.rescuers = []
        self.set_state(VS.IDLE)     # vira ACTIVE quando recebe o seu grupo

    def set_rescuers(self, rescuers_lst):
        self.rescuers = rescuers_lst

    def merge_maps(self, exp_name, map, victims):
        """Chamado por cada explorador ao terminar: funde o mapa e as vítimas. Depois do último, atribui os grupos."""
        for coord, (difficulty, victim_seq, actions_res) in map.map_data.items():
            if not self.map.in_map(coord):
                self.map.add(coord, difficulty, victim_seq, actions_res)
        self.victims.update(victims)
        self.explorers_remaining.discard(exp_name)
        print(f"{self.NAME}: mapa recebido de {exp_name}; faltam {sorted(self.explorers_remaining)}")
        if self.explorers_remaining:
            return

        print(f"{self.NAME}: exploração concluída, {len(self.map.map_data)} células, {len(self.victims)} vítimas distintas")
        self.grupos = agrupar_e_atribuir(self.victims)
        print(f"{self.NAME}: vítimas atribuídas por socorrista {[len(g) for g in self.grupos.values()]}")
        for k in range(N_SOCORRISTAS):
            self.rescuers[k].do_rescue(self.map, self.victims, self.grupos[k + 1])

    def do_rescue(self, map, victims, grupo):
        """Recebe do mestre o mapa fundido, as vítimas e o seu grupo; ordena o grupo com o AG e monta o plano com o
        tempo que lhe resta. Planejar não consome tempo do simulador, só as ações."""
        self.sequencia = sequenciar(grupo)
        astar = AEstrela(map, self.COST_LINE, self.COST_DIAG)
        self.plano_socorro = montar_plano(astar, victims, self.sequencia, self.get_rtime(), self.COST_FIRST_AID)
        self.plan = list(self.plano_socorro.acoes)
        p = self.plano_socorro
        print(f"{self.NAME}: socorre {len(p.socorridas)} de {len(self.sequencia)} vítimas, {len(self.plan)} ações, "
              f"custo A* {p.custo_trajeto:.2f}, tempo {p.tempo_total:.2f} de {self.get_rtime():.2f}")
        self.set_state(VS.ACTIVE)

    def deliberate(self) -> bool:
        """Uma ação do plano por ciclo. Com o plano vazio, o socorrista está na base e termina."""
        if not self.plan:
            return False
        dx, dy, tem_vitima = self.plan.pop(0)
        if self.walk(dx, dy) != VS.EXECUTED:
            print(f"{self.NAME}: falha ao andar ({dx}, {dy}), rtime {self.get_rtime():.2f}")
        elif tem_vitima and self.first_aid() is not True:
            print(f"{self.NAME}: falha ao deixar o kit, rtime {self.get_rtime():.2f}")
        return True
