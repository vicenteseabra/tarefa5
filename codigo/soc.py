# -*- coding: utf-8 -*-
"""Socorrista. O mestre (SOC_1) recebe os mapas e as vítimas dos 5 exploradores (`merge_maps`) e, quando o último
chega, roda o planejamento da Fase 2 (`planejar`) e entrega a cada socorrista a sua sequência (contrato C2).
`do_rescue` e `deliberate` são provisórios (o socorrista fica na base e termina) e serão
substituídos pela Fase 3 (A*, corte por tempo, retorno à base)."""
import comum   # coloca VictSim3 no sys.path
from comum import N_EXPLORADORES, N_SOCORRISTAS
from vs.abstract_agent import AbstAgent
from vs.constants import VS
from mapa import Map
from planejamento import planejar


class Rescuer(AbstAgent):
    def __init__(self, env, config_file):
        super().__init__(env, config_file)
        self.map = Map()            # só o SOC_1 (mestre) recebe os mapas
        self.victims = {}           # seq -> ((x, y), sinais), fundido de todos os exploradores (contrato C1)
        self.plan = []              # ações (dx, dy, tem_vitima)
        self.plano = None           # só no mestre: {1..5: [seq, ...]} (contrato C2), após o último merge_maps
        self.explorers_remaining = {f"EXP_{i + 1}" for i in range(N_EXPLORADORES)}
        self.rescuers = []
        self.set_state(VS.IDLE)     # vira ACTIVE quando o plano chega

    def set_rescuers(self, rescuers_lst):
        self.rescuers = rescuers_lst

    def merge_maps(self, exp_name, map, victims):
        """Chamado por cada explorador ao terminar. Funde o mapa (células ainda ausentes) e as vítimas."""
        for coord, (difficulty, victim_seq, actions_res) in map.map_data.items():
            if not self.map.in_map(coord):
                self.map.add(coord, difficulty, victim_seq, actions_res)
        self.victims.update(victims)
        self.explorers_remaining.discard(exp_name)
        print(f"{self.NAME}: mapa recebido de {exp_name}; faltam {sorted(self.explorers_remaining)}")
        if self.explorers_remaining:
            return

        print(f"{self.NAME}: exploração concluída, {len(self.map.map_data)} células, {len(self.victims)} vítimas distintas")
        self.plano = planejar(self.victims)      # contrato C2: {1..5: [seq, ...]}
        print(f"{self.NAME}: plano pronto, vítimas por socorrista {[len(s) for s in self.plano.values()]}")
        for k in range(N_SOCORRISTAS):
            self.rescuers[k].do_rescue(self.map, self.victims, self.plano[k + 1])

    def do_rescue(self, map, victims, sequencia):
        """TODO Fase 3: montar o plano de ações com A*, cortar o que não cabe no tempo e voltar à base."""
        self.set_state(VS.ACTIVE)
        self.plan = []

    def deliberate(self) -> bool:
        if not self.plan:
            return False
        dx, dy, tem_vitima = self.plan.pop(0)
        self.walk(dx, dy)
        if tem_vitima:
            self.first_aid()
        return True
