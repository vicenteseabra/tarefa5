# Resultados (gerado por `codigo/resultados.py`; não editar à mão)

Fonte: `saida/<config>/resultados.json` (o que o simulador registrou, gravado por `main.py`) e `data.csv` do VictimSim (tri e sobr reais). Estados e sobr são os reais; sobr média e desvio são das vítimas salvas da sequência; desvios populacionais (ddof = 0); custo do trajeto = só a caminhada pelo A\*. Colunas além das do enunciado: *Na sequência* (vítimas que a Fase 2 deu ao socorrista) e *Tempo consumido* (caminhada + kits, segundo o simulador).

## Tabela 1: resultados de socorro, config relaxada (TLIM socorro = 2000)

| Seq. | Agente | VD | AM | VM | PR | Total | Custo trajeto A* | sobr média | sobr desvio | Na sequência | Tempo consumido |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 41 | 50 | 30 | 9 | 130 | 556,55 | 0,7336 | 0,2128 | 130 | 686,55 |
| 2 | 2 | 54 | 53 | 18 | 4 | 129 | 920,37 | 0,8093 | 0,1670 | 129 | 1049,37 |
| 3 | 3 | 0 | 0 | 10 | 17 | 27 | 241,39 | 0,2967 | 0,1173 | 27 | 268,39 |
| 4 | 4 | 0 | 0 | 20 | 43 | 63 | 348,34 | 0,2959 | 0,1151 | 63 | 411,34 |
| 5 | 5 | 0 | 0 | 25 | 18 | 43 | 268,35 | 0,3916 | 0,1575 | 43 | 311,35 |
| μ ± σ |  |  |  |  |  | 78,40 ± 43,26 | 467,00 ± 252,19 |  |  |  |  |

## Tabela 1: resultados de socorro, config restrita (TLIM socorro = 200)

| Seq. | Agente | VD | AM | VM | PR | Total | Custo trajeto A* | sobr média | sobr desvio | Na sequência | Tempo consumido |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 6 | 5 | 0 | 0 | 11 | 154,50 | 0,8900 | 0,0520 | 15 | 165,50 |
| 2 | 2 | 2 | 2 | 3 | 0 | 7 | 190,55 | 0,7100 | 0,2001 | 13 | 197,55 |
| 3 | 3 | 0 | 0 | 0 | 5 | 5 | 179,08 | 0,2160 | 0,0350 | 6 | 184,08 |
| 4 | 4 | 0 | 0 | 1 | 1 | 2 | 86,12 | 0,2550 | 0,0750 | 2 | 88,12 |
| 5 | 5 | 0 | 0 | 3 | 0 | 3 | 128,52 | 0,6733 | 0,0694 | 5 | 131,53 |
| μ ± σ |  |  |  |  |  | 5,60 ± 3,20 | 147,76 ± 37,49 |  |  |  |  |

## Resultados acumulados do sistema (item 3)

Colunas *Ve*: exploração (encontradas); colunas *Vs*: socorro (salvas). Percentuais sobre as 410 vítimas do cenário.

| Config. | Ve VD | Ve AM | Ve VM | Ve PR | Total Ve | % Ve | Sobreposição | Vs VD | Vs AM | Vs VM | Vs PR | Total Vs | % Vs | Vs/Ve |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Relaxada | 95 | 103 | 103 | 91 | 392 | 95,6 | 0,538 | 95 | 103 | 103 | 91 | 392 | 95,6 | 1,000 |
| Restrita | 12 | 10 | 12 | 7 | 41 | 10,0 | 0,220 | 8 | 7 | 7 | 6 | 28 | 6,8 | 0,683 |

## Relaxada × restrita (apoio ao item 3a)

| Grandeza | Relaxada | Restrita | Relaxada / Restrita |
|---|---|---|---|
| TLIM exploração | 4000 | 400 | 10,00 |
| TLIM socorro | 2000 | 200 | 10,00 |
| Células no mapa explorado | 4787 | 640 | 7,48 |
| Ve (encontradas) | 392 | 41 | 9,56 |
| Vs (salvas) | 392 | 28 | 14,00 |
| Vs/Ve | 1,00 | 0,68 | 1,46 |
| Custo A* somado dos 5 socorristas | 2335,00 | 738,78 | 3,16 |
