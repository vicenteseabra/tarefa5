# Tarefa 5 — Plano de implementação

Princípios: **KISS** (a solução mais simples que cumpre o enunciado), **DRY** (cada regra em um só lugar; reuso das T1–T4),
**Clean code** (módulos pequenos, funções puras onde der, nomes do domínio).
Divisão em fases/pessoas: [divisao_em_fases.md](divisao_em_fases.md).

## 0. Estado

- **Fase 1 (exploração):** pronta (`exp.py`, `metricas_exp.py`). O ponto de entrada `rodar_exploracao.py` virou `main.py` no passo 4 da Fase 3.
- **Fase 2 (planejamento):** pronta (`planejamento.py`, `fixtures.py`, `testar_planejamento.py`; texto dos itens 1b–1e em
  [relatorio_fase2.md](relatorio_fase2.md)). O mestre já chama `planejar` em `merge_maps` e entrega a sequência de cada
  socorrista em `do_rescue(mapa, vitimas, sequencia)`.
- **Fase 3 (socorro e resultados):** pronta (`astar.py`, `soc.py`, `main.py`, `gerar_cfg.py`, `resultados.py`; testes
  `testar_astar.py`, `testar_socorro.py`, `testar_integracao.py`; texto dos itens 1f, 2 e 3 em
  [relatorio_fase3.md](relatorio_fase3.md)). Passos, verificações e decisões em [plano_fase3.md](plano_fase3.md).

## 1. Visão geral

```
Explorer x5 (DFS online) ──merge_maps──▶ Rescuer mestre (SOC_1)
                                           │  planejar(vitimas)        ← Fase 2 (função pura)
                                           ▼
                                  plano {1..5: [seq, ...]}
                                           │  do_rescue(mapa, vitimas, sequencia)
                                           ▼
                        Rescuer x5: A* entre vítimas, corte por tempo, volta à base
```

O esqueleto de referência é `VictSim3/sma/2026_1` (3+3 agentes, 94x94). Ficam iguais: `Map`, o fluxo `merge_maps → do_rescue`
e o formato do plano `(dx, dy, tem_vitima)`. Muda: 5+5 agentes, cenário `75x75_410v`, DFS, planejamento e A\*.

## 2. Estrutura de pastas

Nosso código fica **fora** de `VictSim3` (a entrega é "sem o VictimSim"). `comum.py` põe `VictSim3` no `sys.path` para `from vs...` funcionar.

```
tarefa5/
  VictSim3/                 simulador (não entra na entrega; não editar)
  codigo/
    comum.py                constantes + caminhos (único lugar)
    mapa.py                 Map (cópia do esqueleto, sem mudanças)
    exp.py                  Explorer (DFS online)                       [Fase 1]
    planejamento.py         planejar(vitimas) -> plano                  [Fase 2]
    atribuicao.py  ag.py    copiados da tarefa4 (origem anotada no topo)[Fase 2]
    modelos/                tri_cart.joblib, sobr_cart.joblib (da tarefa3/modelos)
    astar.py                A* puro: caminho(mapa, a, b) -> (ações, custo)  [Fase 3]
    soc.py                  Rescuer                                     [Fase 3]
    main.py                 monta Env, 5 Explorer, 5 Rescuer, roda      [Fase 3]
    gerar_cfg.py            escreve os cfg das 2 configs                [Fase 3]
    resultados.py           Tabela 1 e tabela acumulada                 [Fase 3]
    fixtures.py             vitimas_reais(), mapa_completo()            [trio, dia 0]
  cfg/relaxada/  cfg/restrita/   exp_1..5.txt, soc_1..5.txt  (gerados)
  saida/                    tabelas, logs, sequências
  relatorio/
```

`comum.py` (DRY — nada disto se repete em outro arquivo):

```python
N_EXPLORADORES = N_SOCORRISTAS = 5
IDADE_CRIANCA = 12                    # socorristas 3,4,5 só salvam idade > 12
AGENTES_LIVRES, AGENTES_RESTRITOS = [1, 2], [3, 4, 5]
DIF_MAX = 3                           # enunciado: dificuldade em ]0, 3]
CONFIGS = {"relaxada": (4000, 2000), "restrita": (400, 200)}   # (TLIM exploração, TLIM socorro)
K_CLUSTERS = 7                        # decisão da T3 (melhor score)
```

## 3. Fase 1 — Exploração (DFS online)

Reaproveitar o `Explorer` do esqueleto, trocando "andar aleatório + voltar na metade do tempo" por DFS.

**Estado por explorador:** `visitadas` (conjunto), `pilha` (passos da raiz até aqui), `custo_volta` (custo acumulado do retorno à base).

**Ciclo `deliberate` (um `walk` por chamada):**
1. Se `rtime − custo_volta < 2·COST_DIAG·DIF_MAX + COST_READ` → **modo retorno**: desempilha um passo por chamada; ao esvaziar a pilha,
   chama `resc.merge_maps(...)` e devolve `False`.
2. Senão, olha os vizinhos (`check_walls_and_lim()` não consome tempo): pega o **primeiro** livre e não visitado na ordem de prioridade
   do explorador → anda, empilha, marca visitada; se há vítima (`check_for_victim()`) e ainda não lida → `read_vital_signals()`.
3. Sem vizinho novo (beco) → **backtrack**: desempilha e dá o passo inverso. O backtrack do DFS já é o caminho de volta.

**Armadilha do custo de retorno:** o simulador cobra `base × dificuldade da célula de DESTINO`. Voltar de B para A custa a dificuldade de A,
não a de B. Logo, ao empilhar o passo A→B soma-se em `custo_volta` o valor `base(dx,dy) × dificuldade(A)` (a dificuldade de A está no `Map`; a da base é 1);
ao desempilhar, subtrai-se. É isso que permite voltar com folga mínima (o esqueleto desperdiça metade do tempo).

**Coordenação (KISS):** cada explorador *i* (0..4) tem uma permutação das 8 direções começando em `(i·8)//5` (0, 1, 3, 4, 6). Efeito: cada um
"abre caminho" para um setor diferente da base. Sem comunicação durante a exploração. Se a sobreposição ficar alta, o incremento
opcional é um conjunto compartilhado de células reivindicadas (decisão do trio; ver seção 9).

**`merge_maps` do mestre:** só trocar `explorers_remaining` para `{EXP_1..EXP_5}` (gerar a partir de `N_EXPLORADORES`).
Quando o último chega: `plano = planejar(self.victims)`; para cada socorrista *k*: `soc[k].do_rescue(self.map, self.victims, plano[k])`.

**Sobreposição:** `sum(len(e) for e in achadas_por_explorador) / len(union) − 1`, calculado em `resultados.py` a partir de `env.found`.

## 4. Fase 2 — Planejamento

`planejar(vitimas) -> plano`, função pura (testável sem pygame). Passos, cada um já feito em tarefa anterior:

| Passo | Origem | Implementação |
|---|---|---|
| 1. prever `tri` e `sobr` | T1, T2 (CART) | `X = [sinais[1:11]]` → `tri_cart.predict`, `sobr_cart.predict` (a Fase 2 só carrega os `.joblib`) |
| 2. features de cluster | T3 | `x_rel, y_rel` (já relativos à base) + `sobr`, `StandardScaler` |
| 3. clusters | T3 | `KMeans(K=min(K_CLUSTERS, n))`, `random_state` fixo |
| 4. atribuir a socorristas | T3/T4 | `atribuicao.atribuir(clusters, vit)` — prioridade por `sobr` média; críticos aos agentes 3–5 (só adultos), crianças críticas e demais clusters aos agentes 1–2 |
| 5. sequenciar | T4 | `ag.executar_ag(...)` por socorrista, λ=1, pop 200, pc 0,9, pm 0,3, 500 gerações |

Notas:
- `idade` vem do próprio sinal vital (não é predita); é com ela que se separa crianças.
- Copiar `atribuicao.py` e `ag.py` da tarefa4 com **mudança mínima**: remover leitura de CSV/caminhos (recebem `DataFrame`/arrays) e usar as constantes de `comum.py`.
- **Tempo do AG (medido):** ~80 s de CPU com 392–410 vítimas, mantendo as **5 sementes** da T4. Esse tempo não consome TLIM (o simulador só desconta ações), por isso ficaram as 5 sementes; `planejar(vitimas, sementes=[42])` reduz para ~1/5 se for preciso.
- Casos limite: 0 vítimas → `{1..5: []}`; poucas vítimas → `K = n`.
- O AG usa distância euclidiana (como na T4). O A\* da Fase 3 é quem realiza o custo real; isso é uma aproximação assumida e vai no relatório.

## 5. Fase 3 — Socorro (A\*, corte por tempo, retorno)

### 5.1 A\* (`astar.py`)

Busca em 8 vizinhos **apenas sobre células presentes no `Map`** (visitadas na exploração, portanto livres e de dificuldade conhecida).

- **Custo do passo** `g(a→b) = (COST_LINE se reto, COST_DIAG se diagonal) × dificuldade(b)` — é exatamente a regra de `physical_agent._walk`.
- **Heurística** (distância octil escalada pela menor dificuldade do mapa):
  `h(n) = d_min · [ COST_LINE·(dx+dy) + (COST_DIAG − 2·COST_LINE)·min(dx,dy) ]`, com `dx,dy` = |Δ| até o destino e `d_min = min(dificuldade no mapa)`.
  - **Admissível:** nenhum caminho gasta menos que `d_min` por passo, e a combinação octil usa o passo mais barato possível por deslocamento (vale porque `COST_DIAG < 2·COST_LINE`: 1,5 < 2).
  - **Consistente:** a distância octil satisfaz a desigualdade triangular e cada passo custa ≥ `d_min × custo base`, logo `h(n) ≤ c(n,n') + h(n')`.
  - **Atenção:** neste cenário há 478 células com dificuldade 0,5 (< 1). Usar `h` com dificuldade 1 **seria inadmissível**. Por isso `d_min` é lido do mapa, nunca fixado em 1.
- Fila de prioridade com `heapq`; retorna `(lista de (dx,dy), custo)`. Cache por par `(a, b)` (DRY e rápido: o caminho vítima→vítima e vítima→base repetem).

### 5.2 Plano de ações e corte por tempo (`soc.py`)

Como os custos são determinísticos e exatos no mapa, o corte é **calculado no planejamento**, não a cada passo:

```
pos = base ; gasto = 0 ; plano = []
para cada seq na sequência do socorrista (na ordem):
    ida,  c_ida  = caminho(mapa, pos, vitima[seq])
    volta,c_volta= caminho(mapa, vitima[seq], base)
    se gasto + c_ida + COST_FIRST_AID + c_volta <= TLIM - folga:
        plano += ida (último passo marcado tem_vitima=True) ; gasto += c_ida + COST_FIRST_AID ; pos = vitima[seq]
    senão: pula esta vítima e tenta a próxima          # decisão: pular (não parar); ver seção 9
plano += caminho(mapa, pos, base)                       # retorno à base
```

- `folga` pequena (ex.: 1e-6) por causa de ponto flutuante.
- `deliberate` fica como no esqueleto: `pop(0)`, `walk`, `first_aid()` se `tem_vitima`; quando o plano acaba, `return False` (o agente está na base → `ENDED`).
- Cada socorrista planeja o **próprio** trajeto em `do_rescue` (sem estado compartilhado entre eles).
- Guardar em atributos do socorrista o que `resultados.py` precisa: custo total do trajeto A\* e lista de `seq` realmente socorridas.

### 5.3 Config e `main.py`

- `gerar_cfg.py` escreve `cfg/<config>/exp_i.txt` e `soc_i.txt` (i = 1..5) a partir de um modelo único, com `TLIM` de `CONFIGS`; custos 1,0 / 1,5 / 2,0 / 1,0 como no esqueleto. (Evita 40 arquivos escritos à mão.)
- `main.py <relaxada|restrita>`: cria `Env(vict="datasets/vict/410v", env="datasets/env/75x75_410v")`, 5 socorristas, 5 exploradores (cada um conhece `soc[0]`), `set_rescuers`, `env.run()`, e em seguida `resultados.gerar(env, ...)`.
- Aviso: `env.run()` termina com `input()`; é preciso teclar Enter para encerrar e só então as tabelas são gravadas.

## 6. Resultados (`resultados.py`)

Tudo calculado a partir de `env.found`, `env.saved` e dos atributos dos socorristas (sem contar à mão):

- **Tabela 1 (por sequência 1..5)**: agente, nº de vítimas salvas por estado VD/AM/VM/PR, total, custo do trajeto A\*, média e desvio padrão de `sobr`.
- **Tabela acumulada (por config)**: encontradas por estado, total, % de 410, sobreposição, salvas por estado, total, % de 410, `Vs/Ve`.
- Estados e `sobr` usados nas tabelas são os **reais** do `env` (medem o resultado); as previsões dos modelos só servem para decidir.
- Análise "relaxada × restrita foi linear?": o TLIM é 10× menor na restrita; comparar `Ve` e `Vs` das duas configs contra o fator 10.

## 7. Verificação (sem GUI sempre que possível)

| Fase | Verificação | Critério |
|---|---|---|
| 1 | rodar em `12x12_10v` e `20x20_42v` (dataset de vítimas `100v` serve, o env só usa as primeiras *n*) | todos terminam `ENDED` na base; mapa cobre mais que o esqueleto |
| 1 | cenário de referência nas 2 configs | nenhum `DEAD`; sobreposição calculada |
| 2 | `planejar(fixtures.vitimas_reais())` | 410 vítimas, nenhuma repetida, ninguém ≤ 12 anos nos agentes 3–5; sequências **idênticas** às da T4 (D = 557/610/315/187/207) |
| 2 | `planejar({})` e com 3 vítimas | não quebra |
| 3 | A\* vs Dijkstra (A\* com `h=0`) em 200 pares aleatórios de `mapa_completo()` | mesmo custo → heurística admissível na prática (evidência para o item 2b) |
| 3 | soma dos custos das ações do plano == custo de `caminho()` | igual |
| integração | 2 configs completas | 5 socorristas `ENDED`; salvas ⊆ encontradas; agentes 3–5 sem criança |

Critério de aceite global: **nenhum agente em `DEAD`** (estouro de tempo ou término fora da base) nas duas configs.

## 8. Ordem de trabalho

1. **Dia 0 (trio, juntos):** pastas, `comum.py`, `fixtures.py`, ambiente Python. Congelar os contratos C1 e C2.
2. **Em paralelo:** Fase 1, Fase 2 e Fase 3 (cada uma contra sua fixture).
3. **Integração (trio):** ligar `merge_maps → planejar → do_rescue`, rodar a config relaxada, depois a restrita, corrigir.
4. **Relatório:** cada um escreve suas seções (tabela da seção 5 do doc de divisão); Fase 2 monta o PDF e o pacote do Moodle.

## 9. Decisões em aberto (o trio fecha antes de codar a fase correspondente)

1. **Nomes e propositoras** de cada técnica (T1, T2, T3, T4, exploração).
2. **Coordenação dos exploradores:** só prioridade de direção (proposta) ou também células reivindicadas compartilhadas, se a sobreposição ficar alta.
3. ~~**Corte por tempo**~~ **Decidido:** pular a vítima que não cabe e tentar as seguintes (D1 em [plano_fase3.md](plano_fase3.md); nos dados atuais dá o mesmo que parar).
4. ~~**K do K-Means em tempo de execução**~~ **Decidido:** fixo em 7 (T3), `min(7, n)` com poucas vítimas.
5. ~~**Arquivos `cluster_*.txt` da entrega**~~ **Decidido:** as duas configs em subpastas, `saida/<config>/cluster_<agente>.txt` (um `seq` por linha, na ordem de socorro; mesmo id do `map.csv` e do plot do professor).
6. ~~**Estados nas tabelas**~~ **Decidido:** reais do simulador (D6 em [plano_fase3.md](plano_fase3.md)).
