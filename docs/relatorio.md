# **Projeto final: Sistema multiagente de socorro de vítimas**

UTFPR Curitiba · Sistemas Inteligentes

**Equipe:** 

Pedro Scalcon (RA 2358050\)

Thiago Moreira Gomes de Lima (RA 2413108\) 

Vicente Seabra (RA 2602717\)

# **1\. Síntese das técnicas utilizadas no sistema**

## **1a. Tarefa final — Exploração**

**Estratégia:** Cada um dos 5 exploradores faz uma busca em profundidade (DFS) online a partir da base, sem conhecer o ambiente. Em cada célula, ele consulta os 8 vizinhos (check\_walls\_and\_lim, que não consome tempo), anda para o primeiro vizinho livre, ainda não visitado e dentro do seu setor (ver Coordenação), na sua ordem de prioridade de direções, lê as vítimas que encontra (read\_vital\_signals) e registra a célula, com a dificuldade medida, no seu mapa. Quando não há vizinho novo (beco), ele desempilha e dá o passo inverso (backtrack). O backtrack já é o caminho de volta, então a pilha do DFS guarda só os passos da base até a posição atual.

**Retorno à base:** O simulador cobra, por passo, o custo base (1,0 em linha reta, 1,5 na diagonal) vezes a dificuldade da célula de destino. Por isso, voltar de B para A custa a dificuldade de A, já conhecida do mapa. A cada passo empilhado o explorador soma esse custo exato de volta e, ao desempilhar, subtrai. Quando o tempo restante menos o custo de volta fica abaixo de 11,0 (o pior caso de mais um passo: 2 × 1,5 × 3 \+ 2,0, isto é, passo de dificuldade máxima 3, leitura de uma vítima e volta desse passo), o explorador para de avançar e só desempilha até a base.

**Coordenação:** Sem comunicação durante a exploração. A área em volta da base é dividida em 5 setores circulares de 72°, com os ângulos medidos no sentido horário a partir de “para cima”: o explorador 1 fica com o setor de 324° a 36°, o 2 com o de 36° a 108°, o 3 com o de 108° a 180°, o 4 com o de 180° a 252° e o 5 com o de 252° a 324°. O explorador só avança para células do seu setor; as 8 células vizinhas da base valem para todos, para que cada um consiga sair dela. Ele testa as 8 direções a partir da mais próxima do centro do seu setor (para cima, direita, diagonal direita-baixo, diagonal esquerda-baixo e esquerda, nos exploradores 1 a 5\) e segue no sentido horário. O backtrack nunca é bloqueado: ele só refaz passos já dados dentro do setor, de modo que as ações continuam reversíveis, como o DFS online exige. Ao terminar, cada explorador entrega ao socorrista mestre (SOC\_1) o seu mapa e as vítimas lidas; o mestre funde os mapas e as vítimas e só inicia o planejamento quando o quinto explorador entrega.

**Resultados da exploração:** As Tabelas 0a e 0b mostram as vítimas encontradas por explorador e por estado, com os valores reais do simulador. Todos os exploradores terminam na base (estado ENDED). Os exploradores 1 e 5 encontram 1 vítima cada e gastam o mesmo tempo nas duas configurações (36,3 e 98,75): os obstáculos perto da base fecham a passagem dentro dos seus setores, e eles não podem contorná-los pelo setor vizinho. Na restrita, os exploradores 2, 3 e 4 usam todo o tempo e voltam com 10,75 a 10,96 de sobra (menos que a folga de 11,0). Na relaxada, eles esgotam os próprios setores antes do fim do tempo e encontram todas as vítimas que há neles. A sobreposição é zero nas duas configurações, porque, fora das 8 células vizinhas da base, cada célula pertence a um só setor.

*Tabela 0a: exploração, config relaxada (TLIM de exploração \= 4000).*

| Explorador | Setor | VD | AM | VM | PR | Total | Tempo sobrando |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | 324° a 36° | 0 | 0 | 0 | 1 | 1 | 3963,70 |
| 2 | 36° a 108° | 22 | 29 | 33 | 27 | 111 | 534,48 |
| 3 | 108° a 180° | 26 | 20 | 22 | 26 | 94 | 825,68 |
| 4 | 180° a 252° | 31 | 25 | 30 | 18 | 104 | 1342,00 |
| 5 | 252° a 324° | 0 | 0 | 1 | 0 | 1 | 3901,25 |
| **Total** |  | 79 | 74 | 86 | 72 | 311 |  |

*Tabela 0b: exploração, config restrita (TLIM de exploração \= 400).*

| Explorador | Setor | VD | AM | VM | PR | Total | Tempo sobrando |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | 324° a 36° | 0 | 0 | 0 | 1 | 1 | 363,70 |
| 2 | 36° a 108° | 1 | 2 | 2 | 3 | 8 | 10,75 |
| 3 | 108° a 180° | 3 | 3 | 3 | 1 | 10 | 10,95 |
| 4 | 180° a 252° | 2 | 3 | 3 | 2 | 10 | 10,96 |
| 5 | 252° a 324° | 0 | 0 | 1 | 0 | 1 | 301,25 |
| **Total** |  | 6 | 8 | 9 | 7 | 30 |  |

## **1b. Tarefa 1 — Classificação (propositor: Thiago)**

**Técnica:** rede neural MLP (MLPClassifier: uma camada oculta de 64 neurônios, ativação ReLU, otimizador Adam, taxa de aprendizado 0,001, regularização L2 α \= 0,0001, até 2000 iterações), com os sinais vitais padronizados pelo StandardScaler no mesmo pipeline. Na T1, foi escolhida por validação cruzada estratificada (5 folds, F1 macro) entre parametrizações subajustada, equilibrada e sobreajustada, e comparada com a melhor árvore CART. F1 macro de validação 0,944 ± 0,004; no teste cego (1300 vítimas), F1 macro 0,935 e acurácia 0,940. Nesse mesmo arquivo de teste cego, foi o classificador de maior F1 macro entre os dos três integrantes (0,9352, contra 0,9305 da árvore CART do Vicente e 0,9299 da rede neural do Pedro).

**Uso no sistema:** prevê a classe de triagem tri (VD/AM/VM/PR) de cada vítima encontrada a partir dos sinais vitais lidos pelo explorador (idade, fc, fr, pas, spo2, temp, pr, sg, fx, queim). Na versão atual, a tri prevista é calculada e fica disponível no planejamento, mas **não entra em nenhuma decisão**: a prioridade usa a sobr prevista pelo regressor (item 1c), que é contínua e ordena melhor as vítimas dentro de uma mesma classe.

## **1c. Tarefa 2 — Regressão (propositor: Pedro)**

**Técnica:** rede neural MLP (MLPRegressor: duas camadas ocultas de 64 e 32 neurônios, ativação ReLU, otimizador Adam, taxa de aprendizado 0,001, regularização L2 α \= 0,01, até 2000 iterações), com os sinais vitais normalizados para \[0, 1\] pelo MinMaxScaler ajustado na T2, que é entregue junto com o modelo e aplicado pelo sistema aos sinais lidos pelos exploradores. Na T2, foi escolhida por validação cruzada (5 folds, MSE) entre parametrizações subajustada, equilibrada e sobreajustada, e comparada com a melhor árvore CART. MSE de validação 0,00170 ± 0,00009; no teste cego (1300 vítimas), MSE 0,00165 (RMSE 0,041). Nesse mesmo arquivo de teste cego, foi o regressor de menor MSE entre os dos três integrantes (0,00165, contra 0,00169 da rede neural do Thiago e 0,00268 da árvore CART do Vicente). Dentro do sistema, os dois modelos (itens 1b e 1c) dão nesse arquivo as mesmas métricas entregues na T1 e na T2 (testar\_modelos.py).

**Uso no sistema:** prevê a probabilidade de sobrevivência sobr de cada vítima encontrada, com as mesmas entradas do classificador. A sobr prevista é usada em três pontos:

1\. como terceira característica do agrupamento (item 1d);

2\. para ordenar os agrupamentos por prioridade na atribuição (menor sobr média \= mais urgente);

3\. como peso de urgência w \= 1 − sobr na aptidão do algoritmo genético (item 1e).

O planejamento só usa valores **previstos**: os valores reais de tri e sobr só aparecem nas tabelas de resultados, para medir o socorro.

## **1d. Tarefa 3 — Agrupamento (propositor: Vicente)**

**Técnica:** K-Means com K \= 7, sobre (x\_rel, y\_rel, sobr) padronizados (StandardScaler, média 0 e desvio 1\) e n\_init \= 10 com semente fixa. Na T3, K \= 7 foi o cotovelo e a maior silhueta da varredura K \= 2..12. Com poucas vítimas (config restrita), usa-se K \= min(7, nº de vítimas).

**Estratégia:** agrupar por posição e gravidade ao mesmo tempo produz grupos compactos no mapa (trajetos curtos para quem os atende) com gravidade parecida (a prioridade de um grupo vale para todas as suas vítimas).

**Atribuição dos grupos aos socorristas** (atribuicao.py), que respeita a restrição de idade do enunciado:

1\. Os grupos são ordenados por sobr média crescente (o mais grave primeiro).

2\. Os 3 grupos mais graves vão um para cada socorrista restrito (3, 4 e 5), que leva só os **maiores de 12 anos** do grupo.

3\. As crianças desses 3 grupos e os 4 grupos restantes vão para os socorristas 1 e 2 (todas as idades). A divisão entre 1 e 2 é a que melhor equilibra o nº de vítimas e, em caso de empate, o nº de crianças graves, por busca exaustiva (2⁷ combinações).

4\. As crianças dos grupos graves recebem a **fase 1**: os socorristas 1 e 2 as atendem antes de suas demais vítimas, para a criança grave não ser preterida por ter sido separada do seu grupo.

## **1e. Tarefa 4 — Sequenciamento (propositor: Vicente)**

**Técnica:** algoritmo genético, um por socorrista, que ordena as vítimas atribuídas a ele.

- **Indivíduo:** permutação das vítimas; rota base → v₁ → … → vₙ → base.  
- **Aptidão (minimizar):** D \+ λ·L, λ \= 1\. D \= distância euclidiana total da rota. L \= latência ponderada (1/n)·Σ (1 − sobr\_k)·c\_k, com c\_k \= distância percorrida da base até a vítima *k*: atrasar uma vítima grave custa mais.  
- **Operadores:** seleção por torneio (3), cruzamento de ordem OX (pc \= 0,9), mutação por troca ou inversão (pm \= 0,3), elitismo (2), população 200, até 500 gerações (para após 150 sem melhora). A população inicial inclui a rota gulosa do vizinho mais próximo. Indivíduos que põem uma vítima de fase 2 antes de uma de fase 1 são reparados por ordenação estável por fase.  
- **Execuções:** 5 sementes independentes por socorrista; vale a de menor custo.

**Coordenação dos agentes:** centralizada no socorrista mestre (SOC\_1). Ao receber o mapa do último explorador, ele agrupa, atribui e sequencia, e entrega a cada socorrista a sua lista ordenada (do\_rescue). Cada vítima fica com exatamente um socorrista, então eles não disputam vítimas e não precisam se comunicar durante o socorro.

**Aproximação assumida:** o AG mede distância euclidiana (sem obstáculos, sem dificuldade das células). O custo real do trajeto é calculado depois pelo A\* (Fase 3), que também decide o que cabe no tempo.

## **1f. Tarefa final — Realização do socorro (propositor: Pedro)**

**Trajetória:**

Quando o último explorador volta, o socorrista mestre (SOC\_1) faz o planejamento (itens 1b a 1e) e entrega a cada socorrista o mapa fundido, as vítimas encontradas e a sua sequência de socorro. Cada socorrista então monta, antes de dar o primeiro passo, o plano completo de ações: sai da base e visita as vítimas **na ordem da sequência**, e cada trecho (base → vítima, vítima → vítima e vítima → base) é o caminho de menor custo dado pelo A\* (item 2\) sobre as células visitadas pelos exploradores. Ao chegar à posição de uma vítima, deixa o kit de primeiros socorros (first\_aid). O plano é executado uma ação por ciclo do simulador.

Planejar tudo antes de andar é possível porque o custo de cada passo é determinístico e o mapa guarda a dificuldade exata de cada célula visitada: o tempo que o simulador descontou foi igual ao planejado (diferença menor que 10⁻⁹) em todos os socorristas, nas duas configurações.

**Interrupção:**

Antes de incluir a próxima vítima da sequência, o socorrista verifica se ainda dá tempo de ir até ela, deixar o kit e voltar dela à base:

*gasto até aqui \+ custo(posição atual → vítima) \+ custo do kit \+ custo(vítima → base) ≤ TLIM*

Se não couber, a vítima é pulada e testa-se a seguinte, sem mudar a ordem da estratégia. Quando nenhuma das vítimas restantes cabe, o trajeto é interrompido e começa o retorno.

**Retorno:**

É o caminho A\* da última vítima socorrida até a base. A regra acima garante que ele sempre cabe no tempo: depois de cada vítima aceita, o tempo que sobra cobre a volta dela à base, e pular uma vítima não muda nem a posição nem o gasto. A volta é calculada com uma busca própria (vítima → base), e não invertendo o caminho de ida, porque o custo de um passo depende da célula de destino e, por isso, ida e volta entre as mesmas células custam diferente.

**Resultado:**

Nas duas configurações os 5 socorristas terminam na base (estado ENDED) e nenhum morre. Na relaxada nenhuma vítima é cortada. Na restrita, 3 das 30 vítimas das sequências ficam de fora, todas do SOC\_1; o SOC\_2 é o que volta à base com menos tempo sobrando (8,25).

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

Verificação (testar\_astar.py): em 400 buscas (200 pares de células, nos dois sentidos), o A\* deu o mesmo custo de um Dijkstra implementado à parte; a consistência foi conferida em todas as arestas do mapa e a admissibilidade em todas as células, para 6 destinos diferentes.

## **2c. Resultados**

Seq. *k* é a sequência do socorrista *k*. Os estados (VD, AM, VM, PR) e a *sobr* são os valores reais do simulador; a média e o desvio padrão de *sobr* são das vítimas salvas na sequência (desvio padrão populacional). O custo do trajeto A\* é só a caminhada; a coluna *Tempo consumido* soma também os kits (1,0 por vítima). *Na sequência* é o número de vítimas que o planejamento deu ao socorrista.

*Tabela 1a: resultados de socorro, config relaxada (TLIM de socorro \= 2000).*

| Seq. | Agente | VD | AM | VM | PR | Total | Custo trajeto A\* | sobr média | sobr desvio | Na sequência | Tempo consumido |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | 1 | 44 | 41 | 14 | 2 | 101 | 573,82 | 0,8081 | 0,1635 | 101 | 674,82 |
| 2 | 2 | 35 | 32 | 32 | 1 | 100 | 585,68 | 0,7662 | 0,1771 | 100 | 685,68 |
| 3 | 3 | 0 | 0 | 8 | 37 | 45 | 279,61 | 0,2611 | 0,0763 | 45 | 324,61 |
| 4 | 4 | 0 | 1 | 10 | 15 | 26 | 185,17 | 0,3215 | 0,1272 | 26 | 211,17 |
| 5 | 5 | 0 | 0 | 22 | 17 | 39 | 188,87 | 0,3821 | 0,1569 | 39 | 227,88 |
| **μ ± σ** |  |  |  |  |  | 62,20 ± 31,87 | 362,63 ± 180,52 |  |  |  |  |

*Tabela 1b: resultados de socorro, config restrita (TLIM de socorro \= 200).*

| Seq. | Agente | VD | AM | VM | PR | Total | Custo trajeto A\* | sobr média | sobr desvio | Na sequência | Tempo consumido |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | 1 | 2 | 3 | 2 | 0 | 7 | 118,25 | 0,7786 | 0,1659 | 10 | 125,25 |
| 2 | 2 | 3 | 3 | 3 | 1 | 10 | 181,75 | 0,7720 | 0,2095 | 10 | 191,75 |
| 3 | 3 | 0 | 0 | 1 | 3 | 4 | 47,90 | 0,3150 | 0,1218 | 4 | 51,90 |
| 4 | 4 | 0 | 0 | 2 | 1 | 3 | 98,20 | 0,3467 | 0,1181 | 3 | 101,20 |
| 5 | 5 | 0 | 0 | 1 | 2 | 3 | 93,25 | 0,3067 | 0,1652 | 3 | 96,25 |
| **μ ± σ** |  |  |  |  |  | 5,40 ± 2,73 | 107,87 ± 43,52 |  |  |  |  |

Na relaxada, todos os socorristas salvam a sequência inteira usando no máximo 686 dos 2000 de tempo. Os socorristas 3, 4 e 5 ficaram com os grupos mais graves (quase só VM e PR, *sobr* média de 0,26 a 0,38) e os socorristas 1 e 2 com os demais (*sobr* média de 0,81 e 0,77), reflexo da atribuição por prioridade (item 1d). Na restrita, 27 das 30 vítimas são salvas e o corte atinge só o socorrista 1\. Ele recebeu 7 vítimas a sudoeste da base (um grupo inteiro e uma criança de um grupo grave) e um segundo grupo, de 3 vítimas, a leste. Depois de socorrer as 7 do sudoeste, ir até qualquer uma das 3 do leste, deixar o kit e voltar levaria o seu tempo total a 205,75 ou mais, acima dos 200 disponíveis; por isso as 3 ficam de fora e ele volta à base com 74,75 de sobra. A atribuição divide os grupos entre os socorristas 1 e 2 pelo número de vítimas, sem considerar onde os grupos estão.

# **3\. Resultados acumulados do sistema**

Colunas *Ve*: exploração (vítimas encontradas); colunas *Vs*: socorro (vítimas salvas). Os percentuais são sobre as 410 vítimas do cenário. Sobreposição \= (ΣVeᵢ / Ve) − 1, com Veᵢ \= vítimas encontradas pelo explorador *i*.

*Tabela 2: resultados acumulados.*

| Config. | EXPLORAÇÃO |  |  |  |  |  |  | SOCORRO |  |  |  |  |  | Vs/Ve |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
|  | **VD** | **AM** | **VM** | **PR** | **Total Ve** | **% Ve** | **Sobreposição** | **VD** | **AM** | **VM** | **PR** | **Total Vs** | **% Vs** |  |
| **Relaxada** | 79 | 74 | 86 | 72 | 311 | 75,9 | 0,000 | 79 | 74 | 86 | 72 | 311 | 75,9 | 1,000 |
| **Restrita** | 6 | 8 | 9 | 7 | 30 | 7,3 | 0,000 | 5 | 6 | 9 | 7 | 27 | 6,6 | 0,900 |

## **3a. A diferença entre relaxada e restrita foi linear?**

*Tabela 3: relaxada × restrita.*

| Grandeza | Relaxada | Restrita | Relaxada / Restrita |
| :---: | :---: | :---: | :---: |
| TLIM exploração | 4000 | 400 | 10,00 |
| TLIM socorro | 2000 | 200 | 10,00 |
| Células no mapa explorado | 3334 | 477 | 6,99 |
| Ve (encontradas) | 311 | 30 | 10,37 |
| Vs (salvas) | 311 | 27 | 11,52 |
| Vs/Ve | 1,00 | 0,90 | 1,11 |
| Custo A\* somado dos 5 socorristas | 1813,15 | 539,35 | 3,36 |

Não. O tempo limite é 10 vezes menor na restrita, mas a exploração e o socorro reagem de modos diferentes.

**Exploração: limitada pelo tempo na restrita e pelos setores na relaxada.** As vítimas encontradas caem 10,4 vezes (311 → 30), perto do fator 10, mas o limite é outro em cada configuração. Na restrita, os exploradores 2, 3 e 4 usam todo o tempo, então o que exploram cresce com o tempo. Na relaxada, eles esgotam os próprios setores e voltam à base com 534 a 1342 de sobra, de modo que mais tempo de exploração não encontraria nenhuma vítima a mais. Por isso a área explorada cresce só 7,0 vezes. As vítimas encontradas crescem mais que a área porque a região perto da base tem menos vítimas por célula (0,063, na restrita) do que a área explorada na relaxada (0,093). As 99 vítimas não encontradas na relaxada estão todas nos setores dos exploradores 1 (62) e 5 (37), que os obstáculos perto da base fecham.

**Socorro: não linear.** As vítimas salvas caem 11,5 vezes (311 → 27\) e a razão Vs/Ve cai de 1,00 para 0,90. Na relaxada o socorro não é o gargalo: o socorrista mais carregado usa 686 dos 2000 de tempo e todas as vítimas encontradas são salvas, de modo que mais tempo de socorro não salvaria nenhuma vítima a mais. Na restrita o tempo de socorro passa a ser o gargalo, por dois motivos:

1\. **Custo fixo de ir e voltar.** Cada socorrista paga a ida até a primeira vítima e a volta à base, qualquer que seja o número de vítimas que socorre. Com 200 de tempo, esse custo come boa parte do orçamento: a mediana do custo da base até uma vítima encontrada é 45,4 e a mais distante custa 75,6. Cada vítima, sozinha, cabe numa ida e volta direta (as 30 cabem), mas duas regiões distantes entre si não cabem no mesmo trajeto.

2\. **Divisão dos grupos sem considerar a posição.** A atribuição (item 1d) reparte os grupos entre os socorristas 1 e 2 pelo número de vítimas. Na restrita, o socorrista 1 recebeu um grupo a sudoeste e outro a leste da base e, depois das vítimas do sudoeste, as 3 do leste já não cabem no tempo (item 2c). A ordem da sequência não é a causa: com as mesmas vítimas por socorrista, apenas reordenadas pelo custo real do A\* (sempre a vítima mais barata a partir da posição atual), uma estimativa feita sobre o mapa da restrita salvaria 25 vítimas, menos que as 27 da ordem atual.

O socorro tem, portanto, um comportamento de limiar: acima de certo tempo, todas as vítimas encontradas são salvas (Vs/Ve \= 1); abaixo dele, o número de salvas cai mais rápido que o tempo, porque o custo fixo de cada viagem e as vítimas distantes ocupam uma fração cada vez maior do orçamento. O resultado também mostra o efeito da prioridade pela *sobr* prevista: os 3 grupos mais graves ficam com os socorristas 3, 4 e 5, que salvam todas as suas vítimas, e na restrita todas as 7 vítimas PR e as 9 VM encontradas são salvas. As 3 que ficam de fora (1 VD e 2 AM) são de um grupo menos grave.

![Figura 1: mapa fundido da rodada restrita](figuras/mapa_restrita.png)

Figura 1: mapa fundido da rodada restrita (400 / 200). Células exploradas coloridas pela dificuldade; vítimas coloridas pela gravidade real. Círculos são as 27 vítimas salvas, quadrados as 3 encontradas e não salvas; os pontos cinza são as 380 não encontradas. As linhas tracejadas separam os setores dos 5 exploradores.
