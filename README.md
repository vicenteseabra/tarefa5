# Tarefa 5 — Sistema multiagente de socorro

Projeto final de Sistemas Inteligentes: 5 exploradores e 5 socorristas no simulador VictimSim3 (cenário `75x75_410v`,
base em (30, 40)). Os exploradores mapeiam o ambiente com DFS online em setores; o socorrista mestre prevê `tri` e `sobr`,
agrupa as vítimas e atribui os grupos; cada socorrista ordena o seu grupo com um algoritmo genético, socorre com A\*,
pula o que não cabe no tempo e volta à base.

Enunciado: [Tar5_enunciado_proj_final.pdf](Tar5_enunciado_proj_final.pdf)

## Equipe

- Vicente do Nascimento Seabra
- Thiago Moreira Gomes de Lima
- Pedro Augusto Scalcon

## De quem é cada parte

Os itens 1b a 1f usam o trabalho individual de um integrante, como foi entregue; o código da T5 só faz a ligação.
A exploração (1a) é da equipe.

| Item do relatório | Técnica | Propositor | Onde está |
|---|---|---|---|
| 1a Exploração | DFS online em setores de 72° em volta da base, um por explorador | Equipe | `exp.py` |
| 1b T1 Classificação | Rede neural (MLP com StandardScaler) | Thiago | `modelos/tri_rn_thiago.joblib` |
| 1c T2 Regressão | Rede neural (MLP com MinMaxScaler) | Pedro | `modelos/sobr_rn_pedro.joblib`, `modelos/sobr_scaler_pedro.joblib` |
| 1d T3 Agrupamento | K-Means, K = 7, em (x, y, sobr) | Vicente | `planejamento.agrupar` |
| 1e T4 Sequenciamento | Atribuição dos grupos por prioridade (sobr) e um AG por socorrista | Vicente | `atribuicao.py`, `ag.py` |
| 1f Socorro | A\*, corte por tempo, retorno à base | Pedro | `astar.py`, `soc.py` |

`testar_modelos.py` confere que a T1 e a T2 dão, dentro do sistema, as métricas entregues; `testar_planejamento.py`
confere que, com os modelos CART do Vicente, o planejamento reproduz exatamente as sequências da T4 dele.

## Estrutura

`codigo/` é a pasta do projeto (a `prj` do fluxograma do professor, `VictSim3/sma/2026_1/Fluxograma_visao_geral.pdf`):

```
codigo/
  cfg/                       exp_1..5.txt e soc_1..5.txt (regravados pelo main.py com os TLIM de cada rodada)
  datasets/env/75x75_410v/   env_config.txt, env_obst.txt, env_victims.txt
  datasets/vict/410v/        data.csv (1300v: só para testar_modelos.py)
  vs/                        simulador VictimSim3 (cópia de VictSim3/vs, sem mudanças)
  main.py, exp.py, soc.py, map.py           como no esqueleto do professor (map.py é o dele, sem mudanças)
  planejamento.py, atribuicao.py, ag.py, astar.py, comum.py, gerar_cfg.py, metricas_exp.py, resultados.py, fixtures.py
  modelos/                   T1 e T2 (redes neurais)
  origem/                    Tarefas 1 a 4 do Vicente (os CART e as sequências da T4 servem ao teste de fidelidade)
  saida/                     cluster_*.txt, resultados.json e tabelas
docs/        planos e rascunhos; relatorio.md é uma cópia do relatório do Google Docs
entrega/     o que vai para o Moodle: só o necessário para executar (sem vs/, testes, fixtures.py, origem/ e 1300v)
VictSim3/    repositório do simulador (submódulo git), com os outros cenários e o fluxograma
```

Fluxo de uma rodada, como no fluxograma: os exploradores (`exp.py`) entregam o mapa e as vítimas ao SOC_1
(`merge_maps`); o SOC_1 prevê `tri` e `sobr`, roda o K-Means e atribui os grupos (`planejamento.agrupar_e_atribuir`);
cada socorrista recebe o seu grupo (`do_rescue`), ordena com o AG (`planejamento.sequenciar`), planeja o trajeto com o
A\* (`soc.montar_plano`) e executa uma ação por ciclo.

## Como rodar

### Instalação (uma vez por computador)

Python 3.14 e as bibliotecas de `requirements.txt` (scikit-learn 1.9.1, a versão dos modelos; `pygame-ce` no lugar do
`pygame`). No Windows (PowerShell):

```
git clone https://github.com/vicenteseabra/tarefa5.git
cd tarefa5
py -3.14 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

O simulador já está em `codigo/vs/`. O submódulo `VictSim3/` (`git submodule update --init`) só é preciso para os outros
cenários de ensaio.

### Cenário de referência (75x75_410v, o do relatório)

```
cd codigo
..\.venv\Scripts\python.exe main.py                 # as duas configurações (~7 min)
..\.venv\Scripts\python.exe main.py relaxada        # TLIM exploração 4000, socorro 2000 (~6 min)
..\.venv\Scripts\python.exe main.py restrita        # TLIM exploração 400, socorro 200 (~1 min)
..\.venv\Scripts\python.exe main.py restrita --janela   # com a janela do simulador
```

Sem `--janela` o pygame roda sem tela. Com `--janela`, aperte Enter quando o simulador pedir para encerrar.
Cada execução grava em `saida/<config>/` os `cluster_<socorrista>.txt`, o `resultados.json` e a `tabela1.csv`, e refaz
`saida/tabelas.md`. `python resultados.py` refaz só as tabelas, sem simular.

### Outro cenário (teste cego)

Coloque o ambiente em `codigo/datasets/env/<nome>/` e o `data.csv` em `codigo/datasets/vict/<n>v/`, como no fluxograma, e
passe as pastas e os dois TLIM (exploração, socorro) na linha de comando; nada no código muda:

```
cd codigo
..\.venv\Scripts\python.exe main.py --ambiente datasets\env\94x94_408v --vitimas datasets\vict\408v --tlim 1500 800
```

Grava em `saida/teste_cego/` (`--nome` muda o nome) as sequências, o `resultados.json` e um `tabelas.md` só dessa rodada,
sem mexer nas tabelas do relatório. Se o `env_config.txt` tiver `BASE x, y` com espaço, o programa usa uma cópia
corrigida e avisa.

## Testes

Em `codigo/`:

```
python testar_modelos.py      # T1 e T2 dão as métricas entregues (~2 s)
python testar_astar.py        # A* contra um Dijkstra independente; consistência e admissibilidade de h (~5 s)
python testar_socorro.py      # planos de socorro com vários TLIMs, sem simulador (~15 s)
python testar_planejamento.py # planejar() com 0 a 8 e com 410 vítimas; fidelidade à T4 do Vicente (~3 min)
python testar_integracao.py   # simulação completa nas duas configurações (~7 min)
```

## Relatório

A versão que vale é a do Google Docs; `docs/relatorio.md` é uma cópia. Os números das tabelas vêm de `codigo/saida/tabelas.md`.
