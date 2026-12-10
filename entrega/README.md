# Entrega — Tarefa 5 (sistema multiagente de socorro)

Equipe: Vicente do Nascimento Seabra · Thiago Moreira Gomes de Lima · Pedro Augusto Scalcon

| Item do Moodle | Onde está |
|---|---|
| 1. Códigos (sem o VictimSim) | esta pasta, organizada como no fluxograma do professor: `cfg/`, `datasets/`, `main.py`, `exp.py`, `soc.py`, `map.py` e os módulos que eles usam |
| 2. Arquivos de saída `cluster_*.txt` ordenados | `saida/relaxada/` e `saida/restrita/` (um arquivo por socorrista, ids na ordem de socorro) |
| 3. Relatório em PDF | `relatorio.pdf` |

## Como rodar

O simulador não faz parte da entrega. Como no fluxograma, extraia a pasta `vs` do VictimSim3 dentro desta pasta
(ao lado de `main.py`) e instale as dependências de `requirements.txt` (Python 3.14; os modelos `.joblib` foram salvos
com o scikit-learn 1.9.1):

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py              # as duas configurações (relaxada e restrita), sem janela (~7 min)
.venv\Scripts\python.exe main.py restrita     # uma só (~1 min); --janela mostra o simulador
```

O `main.py` regrava `cfg/` com os TLIM da rodada, roda a simulação e grava em `saida/<config>/` os
`cluster_<socorrista>.txt`, o `resultados.json` e as tabelas do relatório (`saida/tabelas.md`).

Outro cenário: coloque o ambiente em `datasets/env/<nome>/` e o `data.csv` em `datasets/vict/<n>v/` e passe os tempos
limite de exploração e de socorro. Os resultados vão para `saida/teste_cego/`.

```
.venv\Scripts\python.exe main.py --ambiente datasets\env\<nome> --vitimas datasets\vict\<n>v --tlim <exploração> <socorro>
```

## Módulos

| Arquivo | Papel | Item do relatório |
|---|---|---|
| `main.py` | instancia o ambiente e os agentes e roda a simulação | — |
| `exp.py` | exploradores: DFS online em setores de 72° em volta da base | 1a |
| `map.py` | mapa do esqueleto do professor, sem mudanças | — |
| `soc.py` | socorristas: o SOC_1 funde os mapas e atribui os grupos; cada um ordena o seu grupo, socorre com A\*, pula o que não cabe no tempo e volta à base | 1e, 1f |
| `planejamento.py`, `modelos/` | previsão de `tri` (rede neural do Thiago) e `sobr` (rede neural do Pedro) e K-Means | 1b, 1c, 1d |
| `atribuicao.py`, `ag.py` | atribuição dos grupos e algoritmo genético (Vicente) | 1e |
| `astar.py` | A\* com a heurística octil escalada | 1f, 2 |
| `gerar_cfg.py`, `metricas_exp.py`, `resultados.py`, `comum.py` | arquivos de configuração dos agentes, sobreposição, tabelas e constantes | 3 |
