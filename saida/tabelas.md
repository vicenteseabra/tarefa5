# Resultados (gerado por `codigo/resultados.py`; não editar à mão)

Fonte: `saida/<config>/resultados.json` (o que o simulador registrou, gravado por `main.py`) e `data.csv` do VictimSim (tri e sobr reais). Estados e sobr são os reais; sobr média e desvio são das vítimas salvas da sequência; desvios populacionais (ddof = 0); custo do trajeto = só a caminhada pelo A\* (a viagem da base de volta à base). Cada sequência é uma viagem de um socorrista. Coluna além das do enunciado: *Na sequência* (vítimas que a Fase 2 pôs na sequência). *Tempo consumido* = caminhada + kits, segundo o simulador.

## Tabela 1: resultados de socorro, config relaxada (TLIM socorro = 2000)

| Seq. | Agente | VD | AM | VM | PR | Total | Custo trajeto A* | sobr média | sobr desvio | Na sequência |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 0 | 0 | 10 | 1 | 11 | 115,35 | 0,4655 | 0,1025 | 11 |
| 2 | 1 | 6 | 10 | 1 | 0 | 17 | 206,50 | 0,8565 | 0,1030 | 17 |
| 3 | 1 | 0 | 0 | 5 | 2 | 7 | 175,99 | 0,4414 | 0,1281 | 7 |
| 4 | 1 | 0 | 0 | 1 | 2 | 3 | 149,36 | 0,2933 | 0,1228 | 3 |
| 5 | 2 | 3 | 4 | 7 | 0 | 14 | 148,63 | 0,7007 | 0,1970 | 14 |
| 6 | 2 | 13 | 12 | 3 | 0 | 28 | 244,79 | 0,8654 | 0,1144 | 28 |
| 7 | 2 | 12 | 9 | 0 | 0 | 21 | 152,50 | 0,8910 | 0,0811 | 21 |
| 8 | 3 | 23 | 22 | 3 | 0 | 48 | 228,28 | 0,8496 | 0,0976 | 48 |
| 9 | 3 | 0 | 0 | 10 | 17 | 27 | 228,73 | 0,2967 | 0,1173 | 27 |
| 10 | 3 | 10 | 13 | 0 | 0 | 23 | 210,25 | 0,8387 | 0,1004 | 23 |
| 11 | 4 | 3 | 15 | 10 | 8 | 36 | 267,32 | 0,5819 | 0,2257 | 36 |
| 12 | 4 | 0 | 0 | 20 | 43 | 63 | 398,89 | 0,2959 | 0,1151 | 63 |
| 13 | 5 | 0 | 0 | 25 | 18 | 43 | 281,24 | 0,3916 | 0,1575 | 43 |
| 14 | 5 | 25 | 18 | 8 | 0 | 51 | 350,59 | 0,8304 | 0,1208 | 51 |
| μ ± σ |  |  |  |  |  | 28,00 ± 17,30 | 225,60 ± 77,08 |  |  |  |

Tempo por socorrista, config relaxada:

| Agente | Sequências | Salvas | Na fila | Tempo consumido | TLIM |
|---|---|---|---|---|---|
| 1 | 4 | 38 | 38 | 685,20 | 2000,00 |
| 2 | 3 | 63 | 63 | 608,92 | 2000,00 |
| 3 | 3 | 98 | 98 | 765,25 | 2000,00 |
| 4 | 2 | 99 | 99 | 765,21 | 2000,00 |
| 5 | 2 | 94 | 94 | 725,83 | 2000,00 |

## Tabela 1: resultados de socorro, config restrita (TLIM socorro = 200)

| Seq. | Agente | VD | AM | VM | PR | Total | Custo trajeto A* | sobr média | sobr desvio | Na sequência |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 3 | 0 | 0 | 4 | 136,50 | 0,8525 | 0,0383 | 4 |
| 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0,00 | — | — | 1 |
| 3 | 2 | 0 | 0 | 1 | 0 | 1 | 142,17 | 0,4500 | 0,0000 | 1 |
| 4 | 2 | 0 | 0 | 0 | 0 | 0 | 0,00 | — | — | 2 |
| 5 | 2 | 0 | 0 | 0 | 0 | 0 | 0,00 | — | — | 1 |
| 6 | 3 | 1 | 1 | 1 | 0 | 3 | 51,40 | 0,7300 | 0,1930 | 3 |
| 7 | 3 | 0 | 2 | 1 | 0 | 3 | 142,36 | 0,6800 | 0,0787 | 6 |
| 8 | 3 | 0 | 0 | 0 | 0 | 0 | 0,00 | — | — | 2 |
| 9 | 4 | 5 | 2 | 0 | 0 | 7 | 127,62 | 0,9114 | 0,0464 | 7 |
| 10 | 4 | 0 | 0 | 0 | 2 | 2 | 28,90 | 0,1850 | 0,0050 | 6 |
| 11 | 5 | 0 | 0 | 3 | 0 | 3 | 128,52 | 0,6733 | 0,0694 | 5 |
| 12 | 5 | 0 | 0 | 0 | 0 | 0 | 0,00 | — | — | 3 |
| μ ± σ |  |  |  |  |  | 1,92 ± 2,10 | 63,12 ± 62,97 |  |  |  |

Tempo por socorrista, config restrita:

| Agente | Sequências | Salvas | Na fila | Tempo consumido | TLIM |
|---|---|---|---|---|---|
| 1 | 2 | 4 | 5 | 140,50 | 200,00 |
| 2 | 3 | 1 | 4 | 143,17 | 200,00 |
| 3 | 3 | 6 | 11 | 199,75 | 200,00 |
| 4 | 2 | 9 | 13 | 165,53 | 200,00 |
| 5 | 2 | 3 | 8 | 131,53 | 200,00 |

## Resultados acumulados do sistema (item 3)

Colunas *Ve*: exploração (encontradas); colunas *Vs*: socorro (salvas). Percentuais sobre as 410 vítimas do cenário.

| Config. | Ve VD | Ve AM | Ve VM | Ve PR | Total Ve | % Ve | Sobreposição | Vs VD | Vs AM | Vs VM | Vs PR | Total Vs | % Vs | Vs/Ve |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Relaxada | 95 | 103 | 103 | 91 | 392 | 95,6 | 0,538 | 95 | 103 | 103 | 91 | 392 | 95,6 | 1,000 |
| Restrita | 12 | 10 | 12 | 7 | 41 | 10,0 | 0,220 | 7 | 8 | 6 | 2 | 23 | 5,6 | 0,561 |

## Relaxada × restrita (apoio ao item 3a)

| Grandeza | Relaxada | Restrita | Relaxada / Restrita |
|---|---|---|---|
| TLIM exploração | 4000 | 400 | 10,00 |
| TLIM socorro | 2000 | 200 | 10,00 |
| Células no mapa explorado | 4787 | 640 | 7,48 |
| Ve (encontradas) | 392 | 41 | 9,56 |
| Vs (salvas) | 392 | 23 | 17,04 |
| Vs/Ve | 1,00 | 0,56 | 1,78 |
| Custo A* somado dos 5 socorristas | 3158,40 | 757,48 | 4,17 |
