# Relatório — itens 1b a 1e (Fase 2: planejamento)

Rascunho das seções do relatório que cabem à Fase 2 (ver [divisao_em_fases.md](divisao_em_fases.md), seção 5).
Código: `codigo/planejamento.py` (`planejar(vitimas) -> {1..5: [seq, ...]}`), chamado pelo socorrista mestre ao
receber o mapa do último explorador. Verificação: `python testar_planejamento.py`.

Equipe: Thiago Moreira Gomes de Lima (RA 2413108) · [preencher nome e RA] · [preencher nome e RA]

Propositoras dos itens 1b a 1e: Thiago Moreira Gomes de Lima (RA 2413108); os outros dois membros acrescentam os seus nomes onde couber.

## 1b. Tarefa 1 — Classificação (propositora: Thiago Moreira Gomes de Lima (RA 2413108); [preencher nome e RA])

**Técnica:** árvore de decisão CART (`DecisionTreeClassifier`, critério entropia, profundidade máxima 8,
mínimo de 5 amostras por folha; 85 folhas), escolhida por validação cruzada estratificada (3 folds, F1 macro)
entre parametrizações subajustada, equilibrada e sobreajustada. F1 macro de validação 0,938 ± 0,006; no
teste cego (1300 vítimas), F1 macro 0,952 e acurácia 0,953.

**Uso no sistema:** prevê a classe de triagem `tri` (VD/AM/VM/PR) de cada vítima encontrada a partir dos
sinais vitais lidos pelo explorador (idade, fc, fr, pas, spo2, temp, pr, sg, fx, queim). Na versão atual, a
`tri` prevista é calculada e fica disponível no planejamento, mas **não entra em nenhuma decisão**: a
prioridade usa a `sobr` prevista pelo regressor (item 1c), que é contínua e ordena melhor as vítimas dentro de
uma mesma classe.

## 1c. Tarefa 2 — Regressão (propositora: Thiago Moreira Gomes de Lima (RA 2413108); [preencher nome e RA])

**Técnica:** árvore de regressão CART (`DecisionTreeRegressor`, erro quadrático, profundidade máxima 10,
mínimo de 20 amostras por folha; 272 folhas), escolhida por validação cruzada (3 folds). MSE de validação
0,0027; no teste cego, MSE 0,0027 (RMSE 0,052).

**Uso no sistema:** prevê a probabilidade de sobrevivência `sobr` de cada vítima encontrada, com as mesmas
entradas do classificador. A `sobr` prevista é usada em três pontos:
1. como terceira característica do agrupamento (item 1d);
2. para ordenar os agrupamentos por prioridade na atribuição (menor `sobr` média = mais urgente);
3. como peso de urgência `w = 1 − sobr` na aptidão do algoritmo genético (item 1e).

O planejamento só usa valores **previstos**: os valores reais de `tri` e `sobr` só aparecem nas tabelas de
resultados, para medir o socorro.

## 1d. Tarefa 3 — Agrupamento (propositora: Thiago Moreira Gomes de Lima (RA 2413108); [preencher nome e RA])

**Técnica:** K-Means com K = 7, sobre `(x_rel, y_rel, sobr)` padronizados (`StandardScaler`, média 0 e
desvio 1) e `n_init = 10` com semente fixa. Na T3, K = 7 foi o cotovelo e a maior silhueta da varredura
K = 2..12. Com poucas vítimas (config restrita), usa-se K = min(7, nº de vítimas).

**Estratégia:** agrupar por posição e gravidade ao mesmo tempo produz grupos compactos no mapa (trajetos
curtos para quem os atende) com gravidade parecida (a prioridade de um grupo vale para todas as suas vítimas).

**Atribuição dos grupos aos socorristas** (`atribuicao.py`), que respeita a restrição de idade do enunciado:
1. Os grupos são ordenados por `sobr` média crescente (o mais grave primeiro).
2. Os 3 grupos mais graves vão um para cada socorrista restrito (3, 4 e 5), que leva só os **maiores de 12 anos**
   do grupo.
3. As crianças desses 3 grupos e os 4 grupos restantes vão para os socorristas 1 e 2 (todas as idades). A
   divisão entre 1 e 2 é a que melhor equilibra o nº de vítimas e, em caso de empate, o nº de crianças graves,
   por busca exaustiva (2⁷ combinações).
4. As crianças dos grupos graves recebem a **fase 1**: os socorristas 1 e 2 as atendem antes de suas demais
   vítimas, para a criança grave não ser preterida por ter sido separada do seu grupo.

## 1e. Tarefa 4 — Sequenciamento (propositora: Thiago Moreira Gomes de Lima (RA 2413108); [preencher nome e RA])

**Técnica:** algoritmo genético, um por socorrista, que ordena as vítimas atribuídas a ele.
- **Indivíduo:** permutação das vítimas; rota base → v₁ → … → vₙ → base.
- **Aptidão (minimizar):** `D + λ·L`, λ = 1. `D` = distância euclidiana total da rota. `L` = latência
  ponderada `(1/n)·Σ (1 − sobr_k)·c_k`, com `c_k` = distância percorrida da base até a vítima *k*: atrasar uma
  vítima grave custa mais.
- **Operadores:** seleção por torneio (3), cruzamento de ordem OX (pc = 0,9), mutação por troca ou inversão
  (pm = 0,3), elitismo (2), população 200, até 500 gerações (para após 150 sem melhora). A população inicial
  inclui a rota gulosa do vizinho mais próximo. Indivíduos que põem uma vítima de fase 2 antes de uma de fase 1
  são reparados por ordenação estável por fase.
- **Execuções:** 5 sementes independentes por socorrista; vale a de menor custo.

**Coordenação dos agentes:** centralizada no socorrista mestre (SOC_1). Ao receber o mapa do último
explorador, ele agrupa, atribui e sequencia, e entrega a cada socorrista a sua lista ordenada
(`do_rescue`). Cada vítima fica com exatamente um socorrista, então eles não disputam vítimas e não precisam
se comunicar durante o socorro.

**Aproximação assumida:** o AG mede distância euclidiana (sem obstáculos, sem dificuldade das células). O custo
real do trajeto é calculado depois pelo A\* (Fase 3), que também decide o que cabe no tempo.

## Números para conferência

Com as 410 vítimas (fixture, sem simulador), o planejamento reproduz **exatamente** as sequências da T4:

| Socorrista | Vítimas | Custo D+λL | D | L |
|---|---|---|---|---|
| 1 | 137 | 611 | 557 | 53 |
| 2 | 136 | 693 | 610 | 83 |
| 3 | 61 | 390 | 315 | 75 |
| 4 | 36 | 243 | 187 | 57 |
| 5 | 40 | 274 | 207 | 68 |

Na simulação (vítimas encontradas pelos exploradores):

| Config | Vítimas encontradas | Vítimas por socorrista (1..5) | Arquivos |
|---|---|---|---|
| Relaxada | 392 | 131, 131, 26, 62, 42 | `saida/relaxada/cluster_1..5.txt` |
| Restrita | 41 | 15, 12, 5, 4, 5 | `saida/restrita/cluster_1..5.txt` |

Tempo de CPU do planejamento: cerca de 80 s com 392–410 vítimas (5 sementes × 5 socorristas). Esse tempo **não**
consome o TLIM: o simulador só desconta tempo das ações (`walk`, `read_vital_signals`, `first_aid`).
