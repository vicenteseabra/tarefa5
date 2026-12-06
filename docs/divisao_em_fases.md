# Tarefa 5 — Divisão do trabalho em trio (3 fases)

Projeto final: sistema multiagente de socorro (5 exploradores + 5 socorristas) no cenário `75x75_410v`, base em (30, 40).
Documento irmão: [plano_implementacao.md](plano_implementacao.md) (como implementar cada fase).

## 1. Critério da divisão

Dividimos **pelas fronteiras de dados do pipeline**, não por tarefa antiga (T1…T4). Assim cada pessoa entrega um módulo
que roda e é testável sozinho, e o único acoplamento entre as fases são dois contratos pequenos (seção 3).

```
 FASE 1                     FASE 2                         FASE 3
 Exploração          ─▶     Planejamento           ─▶      Socorro e resultados
 (5 exploradores,           (T1 classif. + T2 regr. +      (A*, execução, corte por tempo,
  DFS online)                T3 clusters/atribuição +       retorno à base, 2 configs,
                             T4 sequenciamento)             tabelas e relatório)
        │  contrato C1                  │  contrato C2
        └─ mapa + vítimas com sinais    └─ 5 sequências (ids de vítimas)
```

| Fase | Nome | Responsável | Tamanho (código) | Risco principal |
|---|---|---|---|---|
| 1 | Exploração | `Vicente` | médio | cobertura baixa / sobreposição alta entre exploradores |
| 2 | Planejamento | `Thiago Moreira Gomes de Lima (RA 2413108)` | pequeno (reuso das T1–T4) | tempo de execução do AG; poucas vítimas na config restrita |
| 3 | Socorro e resultados | `[preencher nome e RA]` | grande (A* + execução + experimentos) | retorno à base no limite do tempo (agente "morre" se estourar) |

> Equipe: Thiago Moreira Gomes de Lima (RA 2413108) · [preencher nome e RA] · [preencher nome e RA]. A pessoa que **propôs** cada técnica (exigência do item 1 do relatório) é listada na seção 5.

## 2. Escopo de cada fase

### Fase 1 — Exploração (`exp.py`, `mapa.py`, cfg dos exploradores)

**Objetivo:** cada um dos 5 exploradores vasculha o ambiente com **DFS online**, volta à base antes de acabar o tempo e entrega ao
socorrista mestre o mapa e as vítimas encontradas (com sinais vitais).

Entregáveis:
- Explorador DFS online, com coordenação entre os 5 (cada um com prioridade de direção diferente) e retorno à base com custo calculado.
- Método `merge_maps` do mestre adaptado para 5 exploradores (já existe no esqueleto; só muda o conjunto esperado).
- Cálculo da **sobreposição** `(ΣVi / V) − 1`, com `Vi` = vítimas achadas pelo explorador *i* e `V` = vítimas distintas.
- Resultados de exploração por estado (VD/AM/VM/PR), por explorador e acumulado (o VictimSim já imprime).
- Texto do relatório: item 1a (estratégia de exploração) e colunas EXPLORAÇÃO da tabela do item 3.

Pronto quando: os 5 exploradores terminam **na base** (estado `ENDED`) nas duas configs (TLIM 4000 e 400) e o contrato C1 é entregue.

### Fase 2 — Planejamento (`planejamento.py`, `atribuicao.py`, `ag.py`, `modelos/`)

**Objetivo:** dado o dicionário de vítimas encontradas (C1), devolver as 5 sequências de socorro (C2). É uma **função pura**, sem simulador.

Entregáveis:
- Predição de `tri` (T1, CART) e `sobr` (T2, CART) a partir dos sinais (`idade…queim`).
- Clustering K-Means em `x_rel, y_rel, sobr` padronizados (T3).
- Atribuição de clusters aos socorristas, respeitando "agentes 3, 4 e 5 só salvam idade > 12" (T3/T4).
- Sequenciamento por AG, um por socorrista (T4).
- Tratamento de poucas vítimas (config restrita): `K = min(7, nº de vítimas)`; zero vítimas → 5 listas vazias.
- Texto do relatório: itens 1b, 1c, 1d, 1e (técnica + descrição sucinta + propositora).
- **Montagem final**: junta as seções dos três, gera o PDF e o pacote do Moodle (código sem VictimSim, `cluster_*.txt`, relatório).

Pronto quando: `planejar(vitimas)` roda sobre as 410 vítimas reais (fixture) em tempo razoável e passa nas verificações do plano (nenhuma vítima repetida, nenhuma criança com os agentes 3–5).

### Fase 3 — Socorro e resultados (`soc.py`, `astar.py`, `main.py`, `resultados.py`, `gerar_cfg.py`)

**Objetivo:** os 5 socorristas executam as sequências usando **A\***, interrompem o trajeto a tempo e voltam à base; rodar as duas configs e produzir as tabelas.

Entregáveis:
- A\* (custo, heurística, justificativa de admissibilidade e consistência).
- Socorrista: monta o plano de ações a partir da sequência, corta o que não cabe no tempo, retorna à base, executa 1 ação por `deliberate`.
- `main.py` com 5+5 agentes, escolha da config (relaxada/restrita) e `gerar_cfg.py` (arquivos cfg a partir de um modelo).
- `resultados.py`: Tabela 1 (por sequência) e tabela acumulada (por config), com Vs/Ve e a análise relaxada × restrita.
- Texto do relatório: item 1f, item 2 (parametrização do A\*, a, b, c) e item 3 (incluindo "a diferença foi linear?").

Pronto quando: os 5 socorristas terminam **na base** (`ENDED`, nenhum `DEAD`) nas duas configs e as tabelas são geradas por script.

## 3. Contratos entre as fases

**C1 — Fase 1 → Fase 2** (sai de `merge_maps` do mestre)

```python
mapa    : Map                       # mapa fundido; (x, y) relativo à base -> (dificuldade, seq_vitima, ações)
vitimas : dict[int, tuple]          # seq -> ((x, y), sinais)   (x, y) relativo à base (base = (0, 0))
# sinais = lista de read_vital_signals(): [id, idade, fc, fr, pas, spo2, temp, pr, sg, fx, queim, gcs, avpu]
#          os modelos usam sinais[1:11]  (idade … queim)
```

**C2 — Fase 2 → Fase 3**

```python
plano : dict[int, list[int]]        # socorrista (1..5) -> lista ORDENADA de seq de vítimas (chaves de `vitimas`)
```

Regras fixas do contrato: cada `seq` aparece em no máximo uma lista; listas dos socorristas 3, 4 e 5 só têm vítimas com idade > 12.

**Atenção a um detalhe do simulador:** o `seq` devolvido por `check_for_victim()` é 0-based (índice em `env_victims.txt`), mas o primeiro
elemento de `sinais` (`id`) é 1-based. Usar sempre `seq` como chave; `sinais[0]` não serve como id.

## 4. Como trabalhar em paralelo (fixtures)

Para ninguém esperar ninguém, na primeira reunião (dia 0, ~1 h) o trio faz **juntos** apenas:
1. Criar a estrutura de pastas do plano (seção 2 do plano de implementação) e `comum.py`.
2. Escrever `fixtures.py`, que lê `env_victims.txt` + `datasets/vict/410v/data.csv` + `env_obst.txt` e devolve:
   - `vitimas_reais()` — C1 com as 410 vítimas, sem simulador → usado pela **Fase 2**;
   - `mapa_completo()` — `Map` com todas as células livres e suas dificuldades → usado pela **Fase 3**.
3. Combinar o ambiente: usar `tarefa3\.venv` (scikit-learn 1.8.0 e pygame 2.6.1 já instalados; os `.joblib` foram treinados com 1.8.0).

Depois cada um trabalha na sua fase com a fixture; a Fase 3 pode usar as sequências da Tarefa 4 (`tarefa4\saida\sequencias\`) como C2 de teste.

| Quem precisa de | Usa até a fase anterior ficar pronta |
|---|---|
| Fase 2 | `fixtures.vitimas_reais()` |
| Fase 3 | `fixtures.mapa_completo()` + sequências da Tarefa 4 |
| Fase 1 | nada (só o simulador) |

## 5. Relatório: quem escreve o quê

| Item do enunciado | Conteúdo | Quem escreve |
|---|---|---|
| 1a | Estratégia de exploração + propositora | Fase 1 |
| 1b | Classificação (T1): técnica, uso, propositora | Fase 2 |
| 1c | Regressão (T2): técnica, uso, propositora | Fase 2 |
| 1d | Clustering (T3): técnica, estratégia, propositora | Fase 2 |
| 1e | Sequenciamento (T4): técnica, coordenação, propositora | Fase 2 |
| 1f | Trajetória de socorro, interrupção e retorno | Fase 3 |
| 2a, 2b | Custo g(n) e heurística h(n) do A\*; admissibilidade e consistência | Fase 3 |
| 2c | Tabela 1 (relaxada e restrita) | Fase 3 |
| 3 | Tabela acumulada, sobreposição, Vs/Ve, linearidade | Fase 1 (exploração) + Fase 3 (socorro) |
| 4 e 5 (opcionais) | Ética e delegação a modelos de linguagem | **os três, sem uso de LLM** (exigência do enunciado) |

Propositoras: T1 `Thiago Moreira Gomes de Lima (RA 2413108); [preencher nome e RA]` · T2 `Thiago Moreira Gomes de Lima (RA 2413108); [preencher nome e RA]` · T3 `Thiago Moreira Gomes de Lima (RA 2413108); [preencher nome e RA]` · T4 `Thiago Moreira Gomes de Lima (RA 2413108); [preencher nome e RA]` · exploração `[preencher nome e RA]`.

## 6. Entrega (Moodle)

1. Códigos que fizemos, **sem** a pasta `VictSim3` (`tarefa5/codigo/`).
2. Arquivos de saída ordenados `cluster_*.txt` (as sequências por socorrista; uma por config ou a da relaxada — ver decisões em aberto no plano).
3. Relatório em PDF.

Responsável pela montagem: Fase 2. Prazo: `[preencher]`.
