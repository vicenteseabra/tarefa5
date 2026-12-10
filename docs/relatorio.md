# **Projeto final: Sistema multiagente de socorro de vítimas**

UTFPR Curitiba · Sistemas Inteligentes

**Equipe:** 

Pedro Scalcon (RA 2358050\)

Thiago Moreira Gomes de Lima (RA 2413108\) 

Vicente Seabra (RA 2602717\)

# **1\. Síntese das técnicas utilizadas no sistema**

## **1a. Tarefa final — Exploração**

**Estratégia:** cada um dos 5 exploradores faz uma busca em profundidade (DFS) online a partir da base, sem conhecer o ambiente. A área em volta da base é dividida em 5 setores de 72°, um por explorador, e cada um só avança para células do seu setor, sem comunicação com os outros. Em cada célula, o explorador anda para o primeiro vizinho livre e ainda não visitado, testando as direções a partir da mais próxima do centro do seu setor, lê as vítimas que encontra e registra a célula no seu mapa; quando não há vizinho novo, volta um passo (backtrack). Ele soma o custo de volta de cada passo dado e, quando o tempo restante menos esse custo fica abaixo de uma folga de 11,0, para de avançar e desempilha até a base. Ao terminar, entrega o mapa e as vítimas ao socorrista mestre (SOC\_1).

## **1b. Tarefa 1 — Classificação (propositor: Thiago)**

**Técnica:** rede neural MLP (MLPClassifier: uma camada oculta de 64 neurônios, ativação ReLU, otimizador Adam), com os sinais vitais padronizados pelo StandardScaler. Foi escolhida por ter o maior F1 macro no teste cego entre os classificadores dos três integrantes (0,935).

**Uso no sistema:** prevê a classe de triagem tri de cada vítima encontrada a partir dos sinais vitais lidos pelo explorador. A tri prevista fica disponível no planejamento, mas **não entra em nenhuma decisão**: a prioridade usa a sobr prevista pelo regressor (item 1c).

## **1c. Tarefa 2 — Regressão (propositor: Pedro)**

**Técnica:** rede neural MLP (MLPRegressor: camadas ocultas de 64 e 32 neurônios, ativação ReLU, otimizador Adam), com os sinais vitais normalizados para \[0, 1\] pelo MinMaxScaler da T2. Foi escolhida por ter o menor MSE no teste cego entre os regressores dos três integrantes (0,00165).

**Uso no sistema:** prevê a probabilidade de sobrevivência sobr de cada vítima encontrada. A sobr prevista é usada no agrupamento (item 1d), para ordenar os grupos por prioridade e como peso de urgência no algoritmo genético (item 1e). O planejamento só usa valores previstos; os reais aparecem apenas nas tabelas de resultados.

## **1d. Tarefa 3 — Agrupamento (propositor: Vicente)**

**Técnica:** K-Means com K \= 7 (escolhido na T3 pelo cotovelo e pela silhueta) sobre (x\_rel, y\_rel, sobr) padronizados; com poucas vítimas, K \= min(7, nº de vítimas).

**Estratégia:** agrupar por posição e gravidade ao mesmo tempo gera grupos compactos no mapa e com gravidade parecida. Os grupos são ordenados por sobr média crescente. Os 3 mais graves vão um para cada socorrista restrito (3, 4 e 5), que leva só os **maiores de 12 anos** do grupo. As crianças desses grupos e os demais grupos vão para os socorristas 1 e 2, divididos de modo a equilibrar o número de vítimas, e essas crianças são atendidas antes das outras vítimas.

## **1e. Tarefa 4 — Sequenciamento (propositor: Vicente)**

**Técnica:** algoritmo genético, um por socorrista, que ordena as vítimas atribuídas a ele. Cada indivíduo é uma permutação das vítimas (rota base → vítimas → base), e a aptidão a minimizar é a distância euclidiana da rota mais a latência ponderada pela urgência, (1/n)·Σ (1 − sobr\_k)·c\_k, em que c\_k é a distância percorrida da base até a vítima k. Usa seleção por torneio, cruzamento OX, mutação por troca ou inversão e elitismo; vale a melhor de 5 execuções.

**Coordenação dos agentes:** ao receber o mapa do último explorador, o socorrista mestre (SOC\_1) agrupa as vítimas, atribui os grupos e entrega a cada socorrista o mapa fundido e o seu grupo (do\_rescue). Cada socorrista roda o próprio AG para ordenar o seu grupo e planeja o trajeto com o A\*. Cada vítima fica com um só socorrista, então eles não precisam se comunicar durante o socorro.

## **1f. Tarefa final — Realização do socorro (propositor: Pedro)**

**Trajetória:**

Quando o último explorador volta, o socorrista mestre prevê tri e sobr, agrupa as vítimas e atribui os grupos (itens 1b a 1d), e entrega a cada socorrista o mapa fundido e o seu grupo, que ele ordena com o AG (item 1e). Antes de dar o primeiro passo, cada socorrista monta o plano de ações: visita as vítimas **na ordem da sequência**, e cada trecho (base → vítima, vítima → vítima e vítima → base) é o caminho de menor custo dado pelo A\* (item 2\) sobre as células visitadas pelos exploradores. Na posição de cada vítima, deixa o kit de primeiros socorros (first\_aid).

**Interrupção:**

Antes de incluir a próxima vítima da sequência, o socorrista verifica se ainda dá tempo de ir até ela, deixar o kit e voltar dela à base:

*gasto até aqui \+ custo(posição atual → vítima) \+ custo do kit \+ custo(vítima → base) ≤ TLIM*

Se não couber, a vítima é pulada e testa-se a seguinte, sem mudar a ordem da estratégia. Quando nenhuma das vítimas restantes cabe, o trajeto é interrompido e começa o retorno.

**Retorno:**

É o caminho A\* da última vítima socorrida até a base, calculado com uma busca própria (vítima → base), porque ida e volta entre as mesmas células custam diferente. A regra acima garante que ele sempre cabe no tempo: depois de cada vítima aceita, o tempo que sobra cobre a volta dela à base.

# **2\. Realização do socorro: parametrização do A\***

O A\* faz a busca no grafo das células do mapa fundido pelo mestre (só as visitadas pelos exploradores, portanto livres e com dificuldade conhecida), com os 8 vizinhos de cada célula. Como no simulador, um passo diagonal depende só da célula de destino.

## **2a. Função de custo g(n)**

*g(n)* é a soma dos custos dos passos desde a origem até *n*, com o mesmo custo que o simulador desconta quando o agente anda:

*c(n → n′) \= custo\_base × dificuldade(n′)*, com *custo\_base* \= 1,0 (passo horizontal ou vertical) ou 1,5 (diagonal)

A dificuldade é a da célula de destino, em \]0, 3\] (no cenário, de 0,5 a 1,97). Assim, o custo de um caminho do A\* é exatamente o tempo gasto para percorrê-lo. Os custos base são lidos do arquivo de configuração do socorrista.

## **2b. Função heurística h(n)**

*$h(n)\ =\ d\_min\ ×\ [\ max(Δx,\ Δy)\ +\ 0,5\ ×\ min(Δx,\ Δy)\ ]$*

em que Δx e Δy são as distâncias em x e em y de *n* até o destino e *d\_min* \= 0,5 é a menor dificuldade entre as células do mapa explorado. O termo entre colchetes é a distância octil com os custos base do simulador: num grid de 8 vizinhos sem obstáculos, o caminho mais barato usa min(Δx, Δy) passos diagonais (1,5 cada) e o restante em linha reta (1,0 cada), ou seja, 1,5 × min \+ (max − min) \= max \+ 0,5 × min.

* **Admissível:** qualquer caminho de *n* até o destino precisa cobrir Δx e Δy. O menor custo base possível para isso é a distância octil, e cada passo custa no mínimo *d\_min* vezes o seu custo base. Logo o custo real é pelo menos *d\_min* × octil \= *h(n)*: a heurística nunca superestima.  
* **Consistente:** para vizinhos *n* e *n′*, a distância octil obedece à desigualdade triangular, octil(n) ≤ custo\_base(n → n′) \+ octil(n′). Multiplicando por *d\_min* e usando *d\_min* × custo\_base(n → n′) ≤ c(n → n′), obtém-se *h(n) ≤ c(n → n′) \+ h(n′)*. Com *h* consistente, um nó retirado da fila de prioridade já tem o *g* ótimo e nunca precisa ser reaberto.  
* **Por que d\_min e não 1:** o cenário tem 478 células com dificuldade menor que 1 (a menor é 0,5). Com dificuldade 1 na heurística, num trecho reto sobre células de dificuldade 0,5 cada passo custaria 0,5 e *h* estimaria 1: a heurística superestimaria e o A\* poderia devolver um caminho que não é o mais barato.

## **2c. Resultados**

Seq. *k* é a sequência do socorrista *k*. Os estados (VD, AM, VM, PR) e a *sobr* são os valores reais do simulador; a média e o desvio padrão (populacional) de *sobr* são das vítimas salvas na sequência.

*Tabela 1a: resultados de socorro, config relaxada (TLIM de socorro \= 2000).*

| Seq. | Agente | VD | AM | VM | PR | Total vítimas | Custo trajeto A\* | sobr média | sobr desvio padrão |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | 1 | 44 | 41 | 14 | 2 | 101 | 573,82 | 0,8081 | 0,1635 |
| 2 | 2 | 35 | 32 | 32 | 1 | 100 | 585,68 | 0,7662 | 0,1771 |
| 3 | 3 | 0 | 0 | 8 | 37 | 45 | 279,61 | 0,2611 | 0,0763 |
| 4 | 4 | 0 | 1 | 10 | 15 | 26 | 185,17 | 0,3215 | 0,1272 |
| 5 | 5 | 0 | 0 | 22 | 17 | 39 | 188,87 | 0,3821 | 0,1569 |
| **μ ± σ** |  |  |  |  |  | 62,20 ± 31,87 | 362,63 ± 180,52 |  |  |

*Tabela 1b: resultados de socorro, config restrita (TLIM de socorro \= 200).*

| Seq. | Agente | VD | AM | VM | PR | Total vítimas | Custo trajeto A\* | sobr média | sobr desvio padrão |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | 1 | 2 | 3 | 2 | 0 | 7 | 118,25 | 0,7786 | 0,1659 |
| 2 | 2 | 3 | 3 | 3 | 1 | 10 | 181,75 | 0,7720 | 0,2095 |
| 3 | 3 | 0 | 0 | 1 | 3 | 4 | 47,90 | 0,3150 | 0,1218 |
| 4 | 4 | 0 | 0 | 2 | 1 | 3 | 98,20 | 0,3467 | 0,1181 |
| 5 | 5 | 0 | 0 | 1 | 2 | 3 | 93,25 | 0,3067 | 0,1652 |
| **μ ± σ** |  |  |  |  |  | 5,40 ± 2,73 | 107,87 ± 43,52 |  |  |

# **3\. Resultados acumulados do sistema**

Colunas *Ve*: exploração (vítimas encontradas); colunas *Vs*: socorro (vítimas salvas). Os percentuais são sobre as 410 vítimas do cenário. Sobreposição \= (ΣVeᵢ / Ve) − 1, com Veᵢ \= vítimas encontradas pelo explorador *i*.

*Tabela 2: resultados acumulados.*

| Config. | EXPLORAÇÃO |  |  |  |  |  |  | SOCORRO |  |  |  |  |  | Vs/Ve |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
|  | **VD** | **AM** | **VM** | **PR** | **Total Ve** | **% Ve** | **Sobreposição** | **VD** | **AM** | **VM** | **PR** | **Total Vs** | **% Vs** |  |
| **Relaxada** | 79 | 74 | 86 | 72 | 311 | 75,9 | 0,000 | 79 | 74 | 86 | 72 | 311 | 75,9 | 1,000 |
| **Restrita** | 6 | 8 | 9 | 7 | 30 | 7,3 | 0,000 | 5 | 6 | 9 | 7 | 27 | 6,6 | 0,900 |

## **3a. A diferença entre relaxada e restrita foi linear?**

Não. O tempo limite é 10 vezes menor na restrita, mas as vítimas encontradas caem 10,4 vezes (311 → 30), as salvas 11,5 vezes (311 → 27\) e a área explorada só 7,0 vezes (3334 → 477 células).

**Exploração:** na restrita, os exploradores 2, 3 e 4 usam todo o tempo, então o que exploram cresce com o tempo. Na relaxada, eles esgotam os próprios setores antes do fim do tempo, e os exploradores 1 e 5 ficam presos perto da base pelos obstáculos dos seus setores: as 99 vítimas não encontradas estão todas nos setores 1 e 5, e mais tempo não encontraria nenhuma a mais. Por isso a área cresce menos que o tempo. As encontradas caem mais que a área porque a região perto da base, explorada na restrita, tem menos vítimas por célula (0,063) que a área explorada na relaxada (0,093).

**Socorro:** na relaxada sobra tempo (o socorrista mais carregado usa 686 dos 2000\) e todas as encontradas são salvas (Vs/Ve \= 1,00). Na restrita, o tempo passa a limitar: cada socorrista paga a ida e a volta à base, qualquer que seja o número de vítimas, e o socorrista 1 recebeu um grupo a sudoeste e outro a leste da base, de modo que, depois das vítimas do sudoeste, as 3 do leste já não cabem nos 200 de tempo (Vs/Ve \= 0,90). O socorro tem, portanto, um comportamento de limiar: acima de certo tempo, todas as encontradas são salvas; abaixo dele, as salvas caem mais rápido que o tempo.
# **4\. Consequências éticas no socorro**

**4a**. Acreditamos que o sistema não está sujeito a interferências externas durante o socorro, e isso, num cenário de desastre, pode ser considerado mais uma fraqueza do que uma vantagem. Já existem protocolos rígidos para esse tipo de situação, mas, ainda assim, socorristas humanos, ao priorizar a não ocorrência de mortes evitáveis, podem tomar decisões diferentes do estabelecido quando a situação exige. Já os nossos agentes seguem à risca os parâmetros definidos antes da execução.

**4b**. Ao diferenciar as vítimas pela gravidade, partimos da ideia de protocolos de triagem já existentes, que comprovadamente ajudam as próprias vítimas. O nosso critério, porém, não é idêntico a eles: o sistema atende primeiro os grupos com menor chance de sobrevivência, inclusive vítimas pretas, que em protocolos como o START ficam por último. O que seria injusto nesse caso seriam mortes causadas por erros no modelo ou por critérios definidos ao desenvolver esse tipo de sistema. E isso deve sempre ser rastreável a um indivíduo ou órgão responsável.

# **5\. Delegação de tarefas a modelos de linguagem**

**5a.** Na criação de um sistema como este, no nível técnico, é válido delegar a um modelo de linguagem tarefas que possam ser verificadas, desde que seja possível percorrer o caminho de uma decisão até o responsável por desenvolver o algoritmo que a tomou. As decisões sobre os critérios, como quem tem prioridade e que risco é aceitável, devem continuar humanas. Assim, em caso de contestação de algo que possa ser considerado injusto ou incorreto, temos uma pessoa ou um órgão que possa tanto se defender quanto arcar com as consequências.

**5b**. Na utilização em um cenário real, acreditamos que o sistema deve servir como apoio e não como decisão final, por outro motivo além de ter um responsável: o sistema só trabalha em cima dos seus parâmetros pré-definidos, que podem estar equivocados em um cenário real.
