# -*- coding: utf-8 -*-
"""Socorrista. O mestre (SOC_1) recebe os mapas e as vítimas dos 5 exploradores (`merge_maps`) e, quando o último
chega, roda o planejamento da Fase 2 (`planejar`) e entrega a cada socorrista as suas sequências (contrato C2).
Fase 3: em `do_rescue` cada socorrista monta o próprio plano de ações (`montar_plano`: uma viagem por sequência, A* entre
base e vítimas, corte por tempo e retorno à base) e em `deliberate` executa uma ação por ciclo, deixando o kit
(`first_aid`) nas vítimas."""
from typing import NamedTuple
import comum   # coloca VictSim3 no sys.path
from comum import N_EXPLORADORES, N_SOCORRISTAS
from vs.abstract_agent import AbstAgent
from vs.constants import VS
from mapa import Map
from planejamento import planejar
from astar import AEstrela

BASE = (0, 0)           # coordenadas relativas à base
FOLGA = 1e-6            # margem de ponto flutuante no orçamento (as dificuldades do mapa têm erro ~1e-13)


class Viagem(NamedTuple):
    numero: int             # número da sequência (Fase 2): linha "Seq." da Tabela 1
    vitimas: list           # a sequência recebida, na ordem de socorro
    socorridas: list        # as que couberam no tempo (subsequência de `vitimas`)
    puladas: list           # as que não couberam
    custo_trajeto: float    # caminhada da viagem pelo A*, da base de volta à base


class PlanoSocorro(NamedTuple):
    acoes: list             # [(dx, dy, tem_vitima)]: um walk por deliberate; first_aid() quando tem_vitima
    socorridas: list        # seq na ordem de socorro, de todas as viagens
    puladas: list           # seq que não couberam no tempo
    custo_trajeto: float    # só caminhada (soma dos custos A*) de todas as viagens
    tempo_total: float      # caminhada + kits: o que o simulador vai descontar do TLIM
    viagens: list           # uma Viagem por sequência, na ordem da fila


def montar_plano(astar, vitimas, sequencias, tlim, custo_kit):
    """Plano de ações do socorrista: `sequencias` = [(número, [seq, ...]), ...], na ordem da fila (Fase 2). Cada sequência
    é uma viagem: sai da base, socorre as vítimas na ordem da sequência e volta à base (como na T4 do Thiago, em que o
    custo de uma sequência é o trajeto fechado base -> vítimas -> base e o socorrista faz as suas sequências uma depois da
    outra). Todos os trechos são caminhos do A* (`astar.caminho`), e tudo cabe no `tlim`.

    Interrupção e retorno, decididos antes de andar (os custos são determinísticos e o mapa é exato): a vítima seguinte
    só entra se ainda couber ir até ela, deixar o kit e voltar dela à base, contando o tempo das viagens anteriores,
        gasto + custo(pos -> vítima) + custo_kit + custo(vítima -> base) <= tlim − FOLGA;
    senão é pulada e tenta-se a próxima (decisão D1). Isso mantém o invariante "o que sobra do orçamento cobre a volta
    da posição atual à base", então o retorno de cada viagem (A* da última vítima socorrida até a base) sempre cabe.
    A volta é uma busca própria (vítima -> base): o custo depende da célula de destino e não é simétrico."""
    acoes, socorridas, puladas, viagens, caminhada = [], [], [], [], 0.0
    for numero, sequencia in sequencias:
        pos, inicio, socorridas_v, puladas_v = BASE, caminhada, [], []
        for seq in sequencia:
            alvo = vitimas[seq][0]
            ida, custo_ida = astar.caminho(pos, alvo)
            _, custo_volta = astar.caminho(alvo, BASE)
            gasto = caminhada + custo_kit * len(socorridas)
            if gasto + custo_ida + custo_kit + custo_volta > tlim - FOLGA:
                puladas_v.append(seq)
                continue
            assert ida, f"vítima {seq} em {alvo}: já estou nela, não há passo onde marcar o kit"
            acoes += [(dx, dy, False) for dx, dy in ida[:-1]] + [(*ida[-1], True)]
            caminhada += custo_ida
            socorridas.append(seq)
            socorridas_v.append(seq)
            pos = alvo
        volta, custo_volta = astar.caminho(pos, BASE)
        acoes += [(dx, dy, False) for dx, dy in volta]
        caminhada += custo_volta
        puladas += puladas_v
        viagens.append(Viagem(numero, list(sequencia), socorridas_v, puladas_v, caminhada - inicio))
    return PlanoSocorro(acoes, socorridas, puladas, caminhada, caminhada + custo_kit * len(socorridas), viagens)


class Rescuer(AbstAgent):
    def __init__(self, env, config_file):
        super().__init__(env, config_file)
        self.map = Map()            # só o SOC_1 (mestre) recebe os mapas
        self.victims = {}           # seq -> ((x, y), sinais), fundido de todos os exploradores (contrato C1)
        self.plan = []              # ações (dx, dy, tem_vitima) ainda por executar
        self.plano = None           # só no mestre: {1..5: [(número, [seq, ...]), ...]} (contrato C2), após o último merge_maps
        self.sequencias = []        # as sequências recebidas do mestre (C2), na ordem da fila
        self.plano_socorro = None   # PlanoSocorro montado em do_rescue (socorridas, puladas, custos): usado nos resultados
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
        self.plano = planejar(self.victims)      # contrato C2: {1..5: [(número, [seq, ...]), ...]}
        print(f"{self.NAME}: plano pronto, vítimas por socorrista "
              f"{[sum(len(ids) for _, ids in seqs) for seqs in self.plano.values()]}")
        for k in range(N_SOCORRISTAS):
            self.rescuers[k].do_rescue(self.map, self.victims, self.plano[k + 1])

    def do_rescue(self, map, victims, sequencias):
        """Recebe do mestre o mapa fundido, as vítimas (C1) e as suas sequências na ordem da fila (C2) e planeja o
        socorro com o tempo que lhe resta. O planejamento não consome tempo do simulador (só as ações consomem)."""
        astar = AEstrela(map, self.COST_LINE, self.COST_DIAG)
        self.sequencias = [(numero, list(ids)) for numero, ids in sequencias]
        self.plano_socorro = montar_plano(astar, victims, self.sequencias, self.get_rtime(), self.COST_FIRST_AID)
        self.plan = list(self.plano_socorro.acoes)
        p = self.plano_socorro
        total = sum(len(ids) for _, ids in self.sequencias)
        print(f"{self.NAME}: {len(self.sequencias)} sequências, socorre {len(p.socorridas)} de {total} vítimas, "
              f"{len(self.plan)} ações, custo A* {p.custo_trajeto:.2f}, tempo {p.tempo_total:.2f} de {self.get_rtime():.2f}")
        self.set_state(VS.ACTIVE)

    def deliberate(self) -> bool:
        """Uma ação do plano por ciclo. Plano vazio: o socorrista está na base e termina (ENDED)."""
        if not self.plan:
            return False
        dx, dy, tem_vitima = self.plan.pop(0)
        if self.walk(dx, dy) != VS.EXECUTED:          # não deveria ocorrer: o plano só passa por células do mapa
            print(f"{self.NAME}: falha ao andar ({dx}, {dy}), rtime {self.get_rtime():.2f}")
        elif tem_vitima and self.first_aid() is not True:
            print(f"{self.NAME}: falha ao deixar o kit, rtime {self.get_rtime():.2f}")
        return True
