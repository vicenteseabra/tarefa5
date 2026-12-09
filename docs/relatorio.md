# Projeto final: sistema multiagente de socorro de vítimas

**Tarefa 5 — Sistemas Inteligentes (UTFPR/Curitiba, Prof. Tacla)** · cenário 75x75_410v, base em (30, 40), 5 exploradores e 5 socorristas

**Equipe:** Vicente do Nascimento Seabra · Thiago Moreira Gomes de Lima (RA 2413108) · Pedro Augusto Scalcon

## 1. Síntese das técnicas utilizadas no sistema

Cada item abaixo indica a opção escolhida entre as realizadas individualmente nas tarefas anteriores e a propositora.

### 1a. Tarefa final — Exploração (propositora: Vicente do Nascimento Seabra)

**Estratégia.** Cada um dos 5 exploradores faz uma busca em profundidade (DFS) **online** a partir da base, sem conhecer o
ambiente. Em cada célula, ele consulta os 8 vizinhos (`check_walls_and_lim`, que não consome tempo), anda para o primeiro
vizinho livre e ainda não visitado, **na sua ordem de prioridade de direções**, lê as vítimas que encontra
(`read_vital_signals`) e registra a célula, com a dificuldade medida, no seu mapa. Quando não há vizinho novo (beco), ele
desempilha e dá o passo inverso (*backtrack*). O backtrack já é o caminho de volta, então a pilha do DFS guarda só os passos
da base até a posição atual.

**Retorno à base.** O simulador cobra, por passo, o custo base (1,0 em linha reta, 1,5 na diagonal) vezes a dificuldade da
célula de **destino**. Por isso, voltar de B para A custa a dificuldade de A, já conhecida do mapa. A cada passo
empilhado o explorador soma esse custo exato de volta e, ao desempilhar, subtrai. Quando o tempo restante menos o custo de
volta não comporta mais um passo no pior caso (dificuldade máxima 3) com a leitura de uma vítima e a volta desse passo, o
explorador para de avançar e só desempilha até a base.

**Coordenação.** Sem comunicação durante a exploração. O explorador *i* (0 a 4) começa a varrer as direções a partir da
posição ⌊8i/5⌋ (0, 1, 3, 4 e 6) e segue em ordem circular, de modo que cada um abre caminho para um setor diferente a
partir da base. Ao terminar, cada explorador entrega ao socorrista mestre (SOC_1) o seu mapa e as vítimas lidas, e o mestre
funde os mapas (células ainda ausentes) e as vítimas. O mestre só inicia o planejamento quando o quinto explorador entrega.

**Resultados da exploração.** Vítimas encontradas por explorador e por estado (VD, AM, VM, PR), com os valores reais do
simulador. Todos os exploradores terminaram na base (estado ENDED) com cerca de 10 de tempo sobrando.

*Tabela 0a: exploração, config relaxada (TLIM = 4000).*

| Explorador | VD | AM | VM | PR | Total |
|---|---|---|---|---|---|
| 1 | 30 | 31 | 37 | 38 | 136 |
| 2 | 26 | 21 | 30 | 23 | 100 |
| 3 | 39 | 34 | 38 | 23 | 134 |
| 4 | 40 | 45 | 30 | 26 | 141 |
| 5 | 16 | 28 | 25 | 23 | 92 |
| Acumulado (sem repetições) | 95 | 103 | 103 | 91 | 392 |

*Tabela 0b: exploração, config restrita (TLIM = 400).*

| Explorador | VD | AM | VM | PR | Total |
|---|---|---|---|---|---|
| 1 | 1 | 3 | 4 | 2 | 10 |
| 2 | 5 | 0 | 2 | 1 | 8 |
| 3 | 4 | 3 | 3 | 1 | 11 |
| 4 | 5 | 5 | 1 | 1 | 12 |
| 5 | 2 | 2 | 2 | 3 | 9 |
| Acumulado (sem repetições) | 12 | 10 | 12 | 7 | 41 |

**Sobreposição** = (ΣVeᵢ / Ve) − 1. Na relaxada, ΣVeᵢ = 603 e Ve = 392, logo a sobreposição é 603 / 392 − 1 = **0,538**:
houve sobreposição, e cada vítima encontrada foi lida, em média, 1,54 vez. Na restrita, ΣVeᵢ = 50 e Ve = 41, logo
50 / 41 − 1 = **0,220**. Com o tempo curto, cada explorador cobre pouco além do setor que abriu a partir da
base; com mais tempo, a exploração chega à região dos demais (discussão no item 3a). O mapa
fundido tem 4787 células na relaxada e 640 na restrita.

### 1b. Tarefa 1 — Classificação (propositora: Thiago Moreira Gomes de Lima (RA 2413108))

**Técnica:** árvore de decisão CART (`DecisionTreeClassifier`, critério entropia, profundidade máxima 8,
mínimo de 5 amostras por folha; 85 folhas), escolhida por validação cruzada estratificada (3 folds, F1 macro)
entre parametrizações subajustada, equilibrada e sobreajustada. F1 macro de validação 0,938 ± 0,006; no
teste cego (1300 vítimas), F1 macro 0,952 e acurácia 0,953.

**Uso no sistema:** prevê a classe de triagem `tri` (VD/AM/VM/PR) de cada vítima encontrada a partir dos
sinais vitais lidos pelo explorador (idade, fc, fr, pas, spo2, temp, pr, sg, fx, queim). Na versão atual, a
`tri` prevista é calculada e fica disponível no planejamento, mas **não entra em nenhuma decisão**: a
prioridade usa a `sobr` prevista pelo regressor (item 1c), que é contínua e ordena melhor as vítimas dentro de
uma mesma classe.

### 1c. Tarefa 2 — Regressão (propositora: Thiago Moreira Gomes de Lima (RA 2413108))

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

### 1d. Tarefa 3 — Agrupamento (propositora: Thiago Moreira Gomes de Lima (RA 2413108))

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

### 1e. Tarefa 4 — Sequenciamento (propositora: Thiago Moreira Gomes de Lima (RA 2413108))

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
real do trajeto é calculado depois pelo A\* (item 2), que também decide o que cabe no tempo.


### 1f. Tarefa final — Realização do socorro (propositora: Pedro Augusto Scalcon)

**Trajetória.** Quando o último explorador volta, o socorrista mestre (SOC_1) faz o planejamento (itens 1b a 1e) e
entrega a cada socorrista o mapa fundido, as vítimas encontradas e a sua sequência de socorro. Cada socorrista então
monta, antes de dar o primeiro passo, o plano completo de ações: sai da base e visita as vítimas **na ordem da
sequência**, e cada trecho (base → vítima, vítima → vítima e vítima → base) é o caminho de menor custo dado pelo A\*
(item 2) sobre as células visitadas pelos exploradores. Ao chegar à posição de uma vítima, deixa o kit de primeiros
socorros (`first_aid`). O plano é executado uma ação por ciclo do simulador.

Planejar tudo antes de andar é possível porque o custo de cada passo é determinístico e o mapa guarda a dificuldade
exata de cada célula visitada: o tempo que o simulador descontou foi igual ao planejado (diferença menor que 10⁻⁹) em
todos os socorristas, nas duas configurações.

**Interrupção.** Antes de incluir a próxima vítima da sequência, o socorrista verifica se ainda dá tempo de ir até
ela, deixar o kit e voltar dela à base:

*gasto até aqui + custo(posição atual → vítima) + custo do kit + custo(vítima → base) ≤ TLIM*

Se não couber, a vítima é pulada e testa-se a seguinte, sem mudar a ordem da estratégia. Quando nenhuma das vítimas
restantes cabe, o trajeto é interrompido e começa o retorno.

**Retorno.** É o caminho A\* da última vítima socorrida até a base. A regra acima garante que ele sempre cabe no
tempo: depois de cada vítima aceita, o tempo que sobra cobre a volta dela à base, e pular uma vítima não muda nem a
posição nem o gasto. A volta é calculada com uma busca própria (vítima → base), e não invertendo o caminho de ida,
porque o custo de um passo depende da célula de destino e, por isso, ida e volta entre as mesmas células custam
diferente.

**Resultado.** Nas duas configurações os 5 socorristas terminam na base (estado ENDED) e nenhum morre. Na relaxada
nenhuma vítima é cortada. Na restrita, 25 das 41 vítimas das sequências ficam de fora; o SOC_1 volta à base com 0,48
de tempo sobrando.

## 2. Realização do socorro: parametrização do A\*

O A\* busca no grafo das células do mapa fundido pelo mestre (só as visitadas pelos exploradores, portanto livres e
com dificuldade conhecida), com os 8 vizinhos de cada célula. Como no simulador, um passo diagonal depende só da
célula de destino.

### 2a. Função de custo g(n)

*g(n)* é a soma dos custos dos passos desde a origem até *n*, com o mesmo custo que o simulador desconta quando o
agente anda:

*c(n → n′) = custo_base × dificuldade(n′)*, com *custo_base* = 1,0 (passo horizontal ou vertical) ou 1,5 (diagonal)

A dificuldade é a da célula de destino, em ]0, 3] (no cenário, de 0,5 a 1,97). Assim, o custo de um caminho do A\* é
exatamente o tempo gasto para percorrê-lo. Os custos base são lidos do arquivo de configuração do socorrista.

### 2b. Função heurística h(n)

*h(n) = d_min × [max(Δx, Δy) + 0,5 × min(Δx, Δy)]*

em que Δx e Δy são as distâncias em x e em y de *n* até o destino e *d_min* = 0,5 é a menor dificuldade entre as
células do mapa explorado. O termo entre colchetes é a distância octil com os custos base do simulador: num grid de 8
vizinhos sem obstáculos, o caminho mais barato usa min(Δx, Δy) passos diagonais (1,5 cada) e o restante em linha reta
(1,0 cada), ou seja, 1,5 × min + (max − min) = max + 0,5 × min.

- **Admissível:** qualquer caminho de *n* até o destino precisa cobrir Δx e Δy. O menor custo base possível para isso
  é a distância octil, e cada passo custa no mínimo *d_min* vezes o seu custo base. Logo o custo real é pelo menos
  *d_min* × octil = *h(n)*: a heurística nunca superestima.
- **Consistente:** para vizinhos *n* e *n′*, a distância octil obedece à desigualdade triangular,
  octil(n) ≤ custo_base(n → n′) + octil(n′). Multiplicando por *d_min* e usando *d_min* × custo_base(n → n′) ≤ c(n → n′),
  obtém-se *h(n) ≤ c(n → n′) + h(n′)*. Com *h* consistente, um nó retirado da fila de prioridade já tem o *g* ótimo e
  nunca precisa ser reaberto.
- **Por que d_min e não 1:** o cenário tem 478 células com dificuldade menor que 1 (a menor é 0,5). Com dificuldade 1
  na heurística, num trecho reto sobre células de dificuldade 0,5 cada passo custaria 0,5 e *h* estimaria 1: a
  heurística superestimaria e o A\* poderia devolver um caminho que não é o mais barato.

Verificação (`testar_astar.py`): em 400 buscas (200 pares de células, nos dois sentidos), o A\* deu o mesmo custo de
um Dijkstra implementado à parte; a consistência foi conferida em todas as arestas do mapa e a admissibilidade em
todas as células, para 6 destinos diferentes.

### 2c. Resultados

Seq. *k* é a sequência do socorrista *k*. Os estados (VD, AM, VM, PR) e a *sobr* são os valores reais do simulador; a
média e o desvio padrão de *sobr* são das vítimas salvas na sequência (desvio padrão populacional). O custo do
trajeto A\* é só a caminhada; a coluna *Tempo consumido* soma também os kits (1,0 por vítima). *Na sequência* é o
número de vítimas que o planejamento deu ao socorrista.

*Tabela 1a: resultados de socorro, config relaxada (TLIM de socorro = 2000).*

| Seq. | Agente | VD | AM | VM | PR | Total | Custo trajeto A* | sobr média | sobr desvio | Na sequência | Tempo consumido |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 54 | 52 | 22 | 3 | 131 | 802,03 | 0,8018 | 0,1717 | 131 | 933,03 |
| 2 | 2 | 41 | 51 | 29 | 10 | 131 | 653,40 | 0,7354 | 0,2123 | 131 | 784,41 |
| 3 | 3 | 0 | 0 | 9 | 17 | 26 | 203,60 | 0,2881 | 0,1109 | 26 | 229,60 |
| 4 | 4 | 0 | 0 | 20 | 42 | 62 | 344,65 | 0,2977 | 0,1136 | 62 | 406,64 |
| 5 | 5 | 0 | 0 | 23 | 19 | 42 | 254,37 | 0,3795 | 0,1581 | 42 | 296,38 |
| μ ± σ |  |  |  |  |  | 78,40 ± 44,44 | 451,61 ± 234,68 |  |  |  |  |

*Tabela 1b: resultados de socorro, config restrita (TLIM de socorro = 200).*

| Seq. | Agente | VD | AM | VM | PR | Total | Custo trajeto A* | sobr média | sobr desvio | Na sequência | Tempo consumido |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 3 | 0 | 0 | 4 | 195,52 | 0,7900 | 0,1168 | 15 | 199,52 |
| 2 | 2 | 0 | 0 | 1 | 0 | 1 | 142,17 | 0,4500 | 0,0000 | 12 | 143,17 |
| 3 | 3 | 0 | 0 | 0 | 4 | 4 | 177,43 | 0,2250 | 0,0335 | 5 | 181,43 |
| 4 | 4 | 0 | 0 | 2 | 2 | 4 | 97,27 | 0,3000 | 0,1358 | 4 | 101,28 |
| 5 | 5 | 0 | 0 | 3 | 0 | 3 | 128,52 | 0,6733 | 0,0694 | 5 | 131,53 |
| μ ± σ |  |  |  |  |  | 3,20 ± 1,17 | 148,19 ± 34,96 |  |  |  |  |

Na relaxada, todos os socorristas salvam a sequência inteira usando no máximo 933 dos 2000 de tempo. Os socorristas
3, 4 e 5 ficaram com os grupos mais graves (só VM e PR, *sobr* média de 0,29 a 0,38) e os socorristas 1 e 2 com os
demais (*sobr* média de 0,80 e 0,74), reflexo da atribuição por prioridade (item 1d). Na restrita, 16 das 41 vítimas
são salvas: o corte atinge 4 dos 5 socorristas, e o socorrista 2 salva só 1 das 12 vítimas da sua sequência, porque
a primeira delas já custa 142 dos 200 de ida e volta e nenhuma outra cabe depois.

## 3. Resultados acumulados do sistema

Colunas *Ve*: exploração (vítimas encontradas); colunas *Vs*: socorro (vítimas salvas). Os percentuais são sobre as
410 vítimas do cenário. Sobreposição = (ΣVeᵢ / Ve) − 1, com Veᵢ = vítimas encontradas pelo explorador *i*.

*Tabela 2: resultados acumulados.*

| Config. | Ve VD | Ve AM | Ve VM | Ve PR | Total Ve | % Ve | Sobreposição | Vs VD | Vs AM | Vs VM | Vs PR | Total Vs | % Vs | Vs/Ve |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Relaxada | 95 | 103 | 103 | 91 | 392 | 95,6 | 0,538 | 95 | 103 | 103 | 91 | 392 | 95,6 | 1,000 |
| Restrita | 12 | 10 | 12 | 7 | 41 | 10,0 | 0,220 | 1 | 3 | 6 | 6 | 16 | 3,9 | 0,390 |

### 3a. A diferença entre relaxada e restrita foi linear?

*Tabela 3: relaxada × restrita.*

| Grandeza | Relaxada | Restrita | Relaxada / Restrita |
|---|---|---|---|
| TLIM exploração | 4000 | 400 | 10,00 |
| TLIM socorro | 2000 | 200 | 10,00 |
| Células no mapa explorado | 4787 | 640 | 7,48 |
| Ve (encontradas) | 392 | 41 | 9,56 |
| Vs (salvas) | 392 | 16 | 24,50 |
| Vs/Ve | 1,00 | 0,39 | 2,56 |
| Custo A* somado dos 5 socorristas | 2258,06 | 740,93 | 3,05 |

**Não.** O tempo limite é 10 vezes menor na restrita, mas a exploração e o socorro reagem de modos diferentes.

**Exploração: quase linear.** As vítimas encontradas caem 9,6 vezes (392 → 41), perto do fator 10. O DFS online
avança um passo por vez e cada explorador usa quase todo o seu tempo (todos voltam à base com cerca de 10 de sobra),
então o que se explora cresce com o tempo. A área explorada cresce menos que o tempo (7,5 vezes), porque, com mais
tempo, os exploradores refazem caminhos no backtracking e entram na região uns dos outros: a sobreposição sobe de
0,22 para 0,54. As vítimas encontradas crescem um pouco mais que a área porque, neste cenário, a região perto da base
tem menos vítimas por célula (0,064) do que a área explorada na relaxada (0,082). Na relaxada a exploração já está
perto do teto (95,6 % das vítimas), então mais tempo renderia pouco.

**Socorro: não linear.** As vítimas salvas caem 24,5 vezes (392 → 16) e a razão Vs/Ve cai de 1,00 para 0,39. Na
relaxada o socorro não é o gargalo: o socorrista mais carregado usa 933 dos 2000 de tempo e todas as vítimas
encontradas são salvas, de modo que mais tempo de socorro não salvaria nenhuma vítima a mais. Na restrita o tempo de
socorro passa a ser o gargalo, por dois motivos:

1. **Custo fixo de ir e voltar.** Cada socorrista paga a ida até a primeira vítima e a volta à base, qualquer que
   seja o número de vítimas que socorre. Com 200 de tempo, esse custo come boa parte do orçamento: a mediana do custo
   da base até uma vítima encontrada é 49,4, a mais distante custa 126,5, e 5 das 41 vítimas não cabem nem numa ida e
   volta direta.
2. **Ordem da sequência.** A estratégia (itens 1d e 1e) põe primeiro as vítimas mais graves (nos socorristas 1 e 2,
   as crianças dos grupos críticos) e o AG ordena pela distância em linha reta, sem considerar obstáculos nem o tempo
   disponível. Quando o tempo aperta, uma vítima distante no começo da sequência consome quase todo o orçamento. Com
   as mesmas vítimas por socorrista, apenas reordenadas pelo custo real do A\*, uma estimativa feita sobre o mapa da
   restrita salvaria 31 vítimas em vez de 16.

O socorro tem, portanto, um comportamento de limiar: acima de certo tempo, todas as vítimas encontradas são salvas
(Vs/Ve = 1); abaixo dele, o número de salvas cai mais rápido que o tempo, porque o custo fixo de cada viagem e as
vítimas prioritárias distantes ocupam uma fração cada vez maior do orçamento. O resultado também mostra a troca
embutida na estratégia: priorizar as vítimas mais graves custa vítimas salvas quando o tempo é escasso (na
restrita, 12 das 16 vítimas salvas são VM ou PR).
