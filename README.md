# Tarefa 5 — Sistema multiagente de socorro

Projeto final de Sistemas Inteligentes: 5 exploradores e 5 socorristas no simulador VictimSim (cenário `75x75_410v`, base em (30, 40)).
Os exploradores mapeiam o ambiente com DFS online e localizam as vítimas; o socorrista mestre classifica, agrupa e sequencia as vítimas
(reaproveitando as Tarefas 1 a 4 dos três integrantes); os socorristas executam as sequências com A\*, interrompem o trajeto a tempo
e voltam à base.

Enunciado: [Tar5_enunciado_proj_final.pdf](Tar5_enunciado_proj_final.pdf)

## Equipe

- Vicente do Nascimento Seabra
- Thiago Moreira Gomes de Lima
- Pedro Augusto Scalcon

## Fases

| Fase | O que faz | Módulos |
|---|---|---|
| 1. Exploração | 5 exploradores com DFS online, retorno à base, mapa e vítimas fundidos pelo mestre | `exp.py`, `mapa.py`, `metricas_exp.py` |
| 2. Planejamento | Classificação (T1) e regressão (T2) com redes neurais, K-Means (T3), atribuição das parcelas e AG de sequenciamento (T4) | `planejamento.py`, `modelos/`, `t4_thiago/` |
| 3. Socorro e resultados | A\*, corte por tempo, retorno à base, duas configurações e tabelas | `astar.py`, `soc.py`, `main.py`, `gerar_cfg.py`, `resultados.py` |

Os contratos entre as fases (C1: mapa e vítimas; C2: sequências por socorrista) estão em [docs/divisao_em_fases.md](docs/divisao_em_fases.md).
Desde a mistura, o C2 é `{socorrista: [(número da sequência, [vítimas]), ...]}`: cada socorrista recebe uma ou mais sequências, na
ordem da sua fila, e faz cada uma como uma viagem (sai da base, socorre, volta).

### De quem é cada parte

| Item do relatório | Técnica | Propositor | Onde está |
|---|---|---|---|
| 1a Exploração | DFS online, cada explorador começa numa direção | Vicente | `exp.py` |
| 1b T1 Classificação | Rede neural (MLP com StandardScaler) | Thiago | `modelos/tri_rn_thiago.joblib` |
| 1c T2 Regressão | Rede neural (MLP com MinMaxScaler) | Pedro | `modelos/sobr_rn_pedro.joblib`, `modelos/sobr_scaler_pedro.joblib` |
| 1d T3 Agrupamento | K-Means, K = 7, em (x, y, sobr) | Vicente | `planejamento.agrupar` |
| 1e T4 Sequenciamento | Parcelas adultos/geral, divisão que minimiza o tempo do último socorrista, fila pela regra de Smith, AG | Thiago | `t4_thiago/` (cópia da T4, só com imports relativos) |
| 1f Socorro | A\*, corte por tempo, retorno à base | Pedro | `astar.py`, `soc.py` |

Os modelos e a T4 entram como foram entregues: `testar_modelos.py` reproduz as métricas do teste cego da T1 e da T2, e
`testar_t4_thiago.py` reproduz as 14 sequências da T4 do Thiago a partir das entradas dele.

## Estrutura

```
codigo/      código da Tarefa 5 (`t4_thiago/` é a T4 do Thiago; `origem/` guarda o código das Tarefas 1 a 4 do Vicente, usado
             na primeira versão; dele, só a T3 continua em uso)
cenario/     cenário 75x75_410v (env_config, obstáculos, vítimas)
cfg/         arquivos de configuração dos agentes (gerados por gerar_cfg.py)
saida/       resultados: cluster_*.txt, resultados.json e tabelas por configuração; tabelas.md
docs/        divisão em fases, planos e rascunhos do relatório (fases 2 e 3)
VictSim3/    simulador do professor (submódulo git; não editar)
```

## Como rodar

### Instalação (uma vez por computador)

Requisitos: Python 3.14 e as bibliotecas de `requirements.txt` (scikit-learn 1.9.1, a versão em que os modelos foram
treinados; `pygame-ce` no lugar do `pygame`, que não tem versão para o Python 3.14). No Windows (PowerShell):

```
git clone --recurse-submodules https://github.com/vicenteseabra/tarefa5.git
cd tarefa5
py -3.14 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Se o repositório já foi clonado sem o simulador: `git submodule update --init` (cria `VictSim3/`).

### Cenário de referência (75x75_410v, o do relatório)

```
cd codigo
..\.venv\Scripts\python.exe main.py                 # as duas configurações, uma depois da outra (~7 min)
..\.venv\Scripts\python.exe main.py relaxada        # TLIM exploração 4000, socorro 2000 (~6 min)
..\.venv\Scripts\python.exe main.py restrita        # TLIM exploração 400, socorro 200 (~1 min)
..\.venv\Scripts\python.exe main.py restrita --janela   # com a janela do simulador
```

Sem `--janela` o pygame roda sem tela. Com `--janela`, aperte Enter quando o simulador pedir para encerrar.

Cada execução grava em `saida/<config>/` as sequências `cluster_<número da sequência>.txt`, o `resultados.json` e a `tabela1.csv`, e regenera
`saida/tabelas.md` e `saida/tabela_acumulada.csv` (Tabela 1 e tabela acumulada). `python resultados.py` refaz só as tabelas, sem simular.

### Outro cenário (teste cego)

O ambiente (pasta com `env_config.txt`, `env_obst.txt` e `env_victims.txt`), as vítimas (pasta com o `data.csv`) e os dois TLIMs
entram pela linha de comando; nada no código precisa ser editado:

```
cd codigo
..\.venv\Scripts\python.exe main.py --ambiente C:\caminho\do\ambiente --vitimas C:\caminho\das\vitimas --tlim 1000 500
```

`--tlim` recebe o TLIM da exploração e depois o do socorro. `--nome` muda o nome da rodada (padrão `teste_cego`). Grava em
`saida/teste_cego/` as sequências, o `resultados.json` e um `tabelas.md` só dessa rodada (não mexe nas tabelas do relatório).
Se o `env_config.txt` tiver `BASE x, y` com espaço (o leitor do simulador quebra com isso), o programa usa uma cópia
corrigida e avisa. Exemplo com um cenário do próprio VictSim3 (94x94, 408 vítimas, ~2 min):

```
..\.venv\Scripts\python.exe main.py --ambiente ..\VictSim3\datasets\env\94x94_408v --vitimas ..\VictSim3\datasets\vict\408v --tlim 1500 800
```

## Testes

Scripts de verificação em `codigo/`, executados diretamente:

```
python testar_modelos.py      # T1 e T2 dentro da T5 dão as métricas entregues no teste cego (~2 s)
python testar_t4_thiago.py    # a cópia da T4 reproduz as 14 sequências entregues pelo Thiago (~3 min)
python testar_astar.py        # A* contra um Dijkstra independente; consistência e admissibilidade de h (~5 s)
python testar_planejamento.py # planejar() com 0 a 8 vítimas e com as 410 vítimas reais (~4 min)
python testar_socorro.py      # planos de socorro (viagens) com vários TLIMs, sem simulador (~10 s)
python testar_integracao.py   # simulação completa nas duas configurações (lento)
```

## Relatório

Rascunhos das seções por fase: [docs/relatorio_fase2.md](docs/relatorio_fase2.md) (itens 1b a 1e) e
[docs/relatorio_fase3.md](docs/relatorio_fase3.md) (itens 1f, 2 e 3). Os números das tabelas vêm de `saida/tabelas.md`.
