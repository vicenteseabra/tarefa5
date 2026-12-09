## 1a. Tarefa final — Exploração (propositora: Vicente do Nascimento Seabra)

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
