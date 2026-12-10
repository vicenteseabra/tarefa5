# Entrega — Tarefa 5 (sistema multiagente de socorro)

Equipe: Vicente do Nascimento Seabra · Thiago Moreira Gomes de Lima · Pedro Augusto Scalcon

| Item do Moodle | Onde está |
|---|---|
| 1. Códigos (sem o VictimSim) | `codigo/` (+ `cenario/75x75_410v`, o cenário de referência, e `cfg/`, os arquivos de configuração dos agentes) |
| 2. Arquivos de saída `cluster_*.txt` ordenados | `saida/relaxada/` e `saida/restrita/` |
| 3. Relatório em PDF | `relatorio.pdf` (o mesmo conteúdo, editável, em `relatorio.docx`) |

## Como rodar

O simulador do professor não faz parte da entrega. Copie a pasta `VictSim3` para esta pasta (ao lado de `codigo/`) e
instale as dependências de `requirements.txt` (Python 3.14; os modelos `.joblib` foram salvos com o scikit-learn 1.9.1):

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
cd codigo
..\.venv\Scripts\python.exe main.py              # as duas configurações (relaxada e restrita); sem janela
..\.venv\Scripts\python.exe main.py restrita     # uma só
```

O `main.py` gera os `cfg/` dos agentes, roda a simulação e grava em `saida/<config>/` os `cluster_<agente>.txt`
(sequência de vítimas de cada socorrista), o `resultados.json` e as tabelas (`saida/tabelas.md`).
Uma simulação completa leva alguns minutos (o AG do planejamento é a parte mais lenta).

Outro cenário (por exemplo, o do teste cego), com os tempos limite de exploração e de socorro:

```
..\.venv\Scripts\python.exe main.py --ambiente <pasta com env_config.txt, env_obst.txt e env_victims.txt> --vitimas <pasta com data.csv> --tlim <exploração> <socorro>
```

Os resultados vão para `saida/teste_cego/` (`--nome` muda o nome da pasta).

## Módulos

- `exp.py`, `mapa.py`, `metricas_exp.py`: exploração DFS online em setores (5 exploradores, cada um no seu setor de 72° em volta da base) e métricas
  (sobreposição).
- `planejamento.py`, `atribuicao.py`, `ag.py`, `modelos/`: classificação (rede neural do Thiago) e regressão (rede neural
  do Pedro), K-Means, atribuição e AG (Vicente).
- `astar.py`, `soc.py`: A* e socorristas (corte por tempo e retorno à base).
- `main.py`, `gerar_cfg.py`, `resultados.py`, `comum.py`, `fixtures.py`: ponto de entrada, cfg, tabelas e constantes.
- `testar_*.py`: scripts de verificação (`testar_modelos.py` e `testar_planejamento.py` conferem que a T1, a T2 e a T4
  dão, dentro do sistema, os resultados entregues nas tarefas de origem).
- `origem/`: código das Tarefas 1 a 4 do Vicente; os CART da T1 e da T2 e as sequências da T4 servem ao teste de fidelidade.
