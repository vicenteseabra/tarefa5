# Relatório — itens 1f, 2 e 3 (Fase 3: socorro e resultados)

Rascunho das seções do relatório que cabem à Fase 3 (ver [divisao_em_fases.md](divisao_em_fases.md), seção 5).
Código: `codigo/astar.py` (A\*), `codigo/soc.py` (`montar_plano`, `do_rescue`, `deliberate`), `codigo/main.py`
(simulação das duas configurações) e `codigo/resultados.py` (tabelas). Verificação: `testar_astar.py`,
`testar_socorro.py` e `testar_integracao.py`. Os números são os da rodada final (passo 6 de [plano_fase3.md](plano_fase3.md));
as tabelas abaixo são cópias de `saida/tabelas.md`, gerado por `resultados.py`.

Equipe: Vicente do Nascimento Seabra (RA [preencher]) · Thiago Moreira Gomes de Lima (RA 2413108) · Pedro Augusto Scalcon (RA [preencher])

## 1f. Tarefa final — Realização do socorro (propositora: Pedro Augusto Scalcon)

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

## O que foi feito na Fase 3

- `codigo/astar.py`: classe `AEstrela`, o A\* do item 2 sobre `mapa.map_data`, com cache dos caminhos já calculados.
- `codigo/soc.py`: `montar_plano(astar, vitimas, sequencia, tlim, custo_kit)` monta o plano com o corte por tempo e o
  retorno do item 1f e devolve um `PlanoSocorro` (ações, socorridas, puladas, custo do trajeto, tempo total).
  `do_rescue` monta o plano ao receber a sequência do mestre, e `deliberate` executa uma ação por ciclo (`walk` e,
  na posição da vítima, `first_aid`).
- `codigo/main.py`: novo ponto de entrada. Era o `rodar_exploracao.py`, renomeado num commit separado para o
  `git log --follow` continuar chegando às Fases 1 e 2. Roda as duas configs sem janela (`--janela` para ver o
  simulador) e grava `saida/<config>/cluster_*.txt`, `saida/<config>/resultados.json` e as tabelas.
- `codigo/gerar_cfg.py`: escreve `cfg/<config>/` (exp_i e soc_i com o TLIM da config); a saída é igual aos arquivos
  versionados.
- `codigo/resultados.py`: Tabela 1 de cada config, tabela acumulada e comparação relaxada × restrita, em
  `saida/tabelas.md`, `saida/<config>/tabela1.csv` e `saida/tabela_acumulada.csv`.
- Mudanças no código das outras fases: `fixtures.custos_cfg()` (Fase 2) lê os custos do `soc_1.txt` para os testes;
  a fórmula da sobreposição saiu de `metricas_exploracao` para `metricas_exp.sobreposicao()` (Fase 1), que a tabela
  acumulada também usa. O resultado da Fase 1 não mudou.
- Decisões (detalhes na seção 7 de [plano_fase3.md](plano_fase3.md)): o socorro segue a sequência da Fase 2 (D0); a
  vítima que não cabe é pulada (D1); média e desvio de *sobr* são das vítimas salvas (D2), com desvio populacional
  (D3); o custo do trajeto é só a caminhada, e o tempo com os kits fica numa coluna à parte (D4); `main.py` substitui
  `rodar_exploracao.py` (D5); as tabelas usam os estados reais (D6).
- Pendências: o trio decidir se mantém a D0 (ver item 3a); nomes e RAs; item 1a (Fase 1); itens 4 e 5, que o trio
  escreve sem uso de modelos de linguagem.

## Números para conferência

Como conferir, a partir de `codigo/` (com o Python do venv da T4):

| Comando | O que verifica | Tempo |
|---|---|---|
| `python testar_astar.py` | A\* com o mesmo custo de um Dijkstra em 400 buscas; *h* consistente em todas as arestas e admissível em todas as células; casos limite | ~6 s |
| `python testar_socorro.py` | 40 planos (sequências da T4 × 8 TLIMs, de 0 a 2000) no mapa completo: o plano volta à base, cabe no TLIM, deixa cada kit na posição da vítima, respeita a ordem, e toda vítima pulada de fato não cabia | ~30 s |
| `python testar_integracao.py [config]` | simulação completa: os 10 agentes terminam na base, nenhuma vítima é salva duas vezes, salvas = planejadas, tempo descontado = planejado, socorristas 3 a 5 só salvam maiores de 12 anos | ~6 min a relaxada, ~1 min a restrita |
| `python main.py [config]` | regenera `saida/`; duas rodadas seguidas deram arquivos idênticos | igual ao anterior |

Quase todo o tempo da simulação é o AG da Fase 2. Montar um plano de socorro leva menos de 1 s (40 planos em 21 s no
mapa completo), e esse tempo não consome o TLIM: o simulador só desconta as ações.

Com o mapa completo e as sequências da T4 (fixture, sem simulador), `testar_socorro.py` imprime:

| Socorrista | Vítimas na sequência | TLIM 2000: socorridas, tempo total | TLIM 200: socorridas, tempo total |
|---|---|---|---|
| 1 | 137 | 137, 928,4 | 20, 198,8 |
| 2 | 136 | 136, 899,2 | 8, 199,8 |
| 3 | 61 | 61, 422,6 | 39, 199,6 |
| 4 | 36 | 36, 301,0 | 22, 194,1 |
| 5 | 40 | 40, 279,2 | 24, 199,2 |

Na simulação (rodada final, `saida/<config>/resultados.json`):

| Config | Na sequência (1..5) | Salvas | Puladas | Tempo consumido (TLIM) |
|---|---|---|---|---|
| Relaxada | 131, 131, 26, 62, 42 | 131, 131, 26, 62, 42 | 0, 0, 0, 0, 0 | 933,03; 784,41; 229,60; 406,64; 296,38 (2000) |
| Restrita | 15, 12, 5, 4, 5 | 4, 1, 4, 4, 3 | 11, 11, 1, 0, 2 | 199,52; 143,17; 181,43; 101,28; 131,53 (200) |

Nos 10 socorristas, a maior diferença entre o tempo descontado pelo simulador e o planejado foi 8 × 10⁻¹³. Os
5 exploradores também terminam na base nas duas configs, com cerca de 10 de tempo sobrando.

No mapa completo há 5070 células livres, 5069 delas alcançáveis da base; cada busca do A\* leva cerca de 10 ms.
