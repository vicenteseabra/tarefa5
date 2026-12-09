# Tarefa 5 — Sistema multiagente de socorro

Projeto final de Sistemas Inteligentes: 5 exploradores e 5 socorristas no simulador VictimSim (cenário `75x75_410v`, base em (30, 40)).
Os exploradores mapeiam o ambiente com DFS online e localizam as vítimas; o socorrista mestre classifica, agrupa e sequencia as vítimas
(reaproveitando as Tarefas 1 a 4); os socorristas executam as sequências com A\*, interrompem o trajeto a tempo e voltam à base.

Enunciado: [Tar5_enunciado_proj_final.pdf](Tar5_enunciado_proj_final.pdf)

## Equipe

- Vicente do Nascimento Seabra
- Thiago Moreira Gomes de Lima
- Pedro Augusto Scalcon

## Fases

| Fase | O que faz | Módulos |
|---|---|---|
| 1. Exploração | 5 exploradores com DFS online, retorno à base, mapa e vítimas fundidos pelo mestre | `exp.py`, `mapa.py`, `metricas_exp.py` |
| 2. Planejamento | Classificação (T1) e regressão (T2) com CART, K-Means (T3), atribuição de clusters e AG de sequenciamento (T4) | `planejamento.py`, `atribuicao.py`, `ag.py`, `modelos/` |
| 3. Socorro e resultados | A\*, corte por tempo, retorno à base, duas configurações e tabelas | `astar.py`, `soc.py`, `main.py`, `gerar_cfg.py`, `resultados.py` |

Os contratos entre as fases (C1: mapa e vítimas; C2: sequências por socorrista) estão em [docs/divisao_em_fases.md](docs/divisao_em_fases.md).

## Estrutura

```
codigo/      código da Tarefa 5 (a pasta `origem/` guarda o código das Tarefas 1 a 4 de onde o reuso veio)
cenario/     cenário 75x75_410v (env_config, obstáculos, vítimas)
cfg/         arquivos de configuração dos agentes (gerados por gerar_cfg.py)
saida/       resultados: cluster_*.txt, resultados.json e tabelas por configuração; tabelas.md
docs/        divisão em fases, planos e rascunhos do relatório (fases 2 e 3)
VictSim3/    simulador do professor (submódulo git; não editar)
```

## Como rodar

Requisitos: Python 3 com `numpy`, `pandas`, `scikit-learn` e `pygame`. Os modelos em `codigo/modelos/*.joblib` foram treinados com
scikit-learn 1.8.0, então use essa versão (ou compatível). Clone com o submódulo: `git clone --recurse-submodules <url>`.

```
cd codigo
python main.py                 # roda as duas configurações, uma depois da outra
python main.py relaxada        # TLIM exploração 4000, socorro 2000
python main.py restrita        # TLIM exploração 400, socorro 200
python main.py restrita --janela   # com a janela do simulador
```

Sem `--janela` o pygame roda sem tela. Uma simulação completa leva alguns minutos (o AG do planejamento é a parte mais demorada).

Cada execução grava em `saida/<config>/` as sequências `cluster_<agente>.txt`, o `resultados.json` e a `tabela1.csv`, e regenera
`saida/tabelas.md` e `saida/tabela_acumulada.csv` (Tabela 1 e tabela acumulada). `python resultados.py` refaz só as tabelas, sem simular.

## Testes

Scripts de verificação em `codigo/`, executados diretamente:

```
python testar_astar.py        # A* contra um Dijkstra independente; consistência e admissibilidade de h (~5 s)
python testar_planejamento.py # planejar() sobre as 410 vítimas reais
python testar_socorro.py      # planos de socorro com vários TLIMs, sem simulador (~15 s)
python testar_integracao.py   # simulação completa nas duas configurações (lento)
```

## Relatório

Rascunhos das seções por fase: [docs/relatorio_fase2.md](docs/relatorio_fase2.md) (itens 1b a 1e) e
[docs/relatorio_fase3.md](docs/relatorio_fase3.md) (itens 1f, 2 e 3). Os números das tabelas vêm de `saida/tabelas.md`.
