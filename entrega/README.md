# Entrega — Tarefa 5 (sistema multiagente de socorro)

Equipe: Vicente do Nascimento Seabra · Thiago Moreira Gomes de Lima · Pedro Augusto Scalcon

| Item do Moodle | Onde está |
|---|---|
| 1. Códigos (sem o VictimSim) | `codigo/` (+ `cenario/75x75_410v`, o cenário de referência, e `cfg/`, os arquivos de configuração dos agentes) |
| 2. Arquivos de saída `cluster_*.txt` ordenados | `saida/relaxada/` e `saida/restrita/` |
| 3. Relatório em PDF | `relatorio.pdf` (o mesmo conteúdo, editável, em `relatorio.docx`) |

## Como rodar

O simulador do professor não faz parte da entrega. Copie a pasta `VictSim3` para esta pasta (ao lado de `codigo/`) e rode
com Python 3, `numpy`, `pandas`, `scikit-learn` (os modelos `.joblib` foram treinados com a 1.8.0) e `pygame`:

```
cd codigo
python main.py              # as duas configurações (relaxada e restrita); sem janela
python main.py restrita     # uma só
```

O `main.py` gera os `cfg/` dos agentes, roda a simulação e grava em `saida/<config>/` os `cluster_<agente>.txt`
(sequência de vítimas de cada socorrista), o `resultados.json` e as tabelas (`saida/tabelas.md`).
Uma simulação completa leva alguns minutos (o AG do planejamento é a parte mais lenta).

## Módulos

- `exp.py`, `mapa.py`, `metricas_exp.py`: exploração DFS online (5 exploradores) e métricas (sobreposição).
- `planejamento.py`, `atribuicao.py`, `ag.py`, `modelos/`: classificação e regressão (CART), K-Means, atribuição e AG.
- `astar.py`, `soc.py`: A* e socorristas (corte por tempo e retorno à base).
- `main.py`, `gerar_cfg.py`, `resultados.py`, `comum.py`, `fixtures.py`: ponto de entrada, cfg, tabelas e constantes.
- `testar_*.py`: scripts de verificação.
