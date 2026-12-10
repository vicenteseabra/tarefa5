# Resultados (gerado por `codigo/resultados.py`; não editar à mão)

Fonte: `saida/<config>/resultados.json` (o que o simulador registrou, gravado por `main.py`) e `data.csv` do VictimSim (tri e sobr reais). Estados e sobr são os reais; sobr média e desvio são das vítimas salvas da sequência; desvios populacionais (ddof = 0); custo do trajeto = só a caminhada pelo A\*. Colunas além das do enunciado: *Na sequência* (vítimas que a Fase 2 deu ao socorrista) e *Tempo consumido* (caminhada + kits, segundo o simulador).

## Tabela 1: resultados de socorro, config relaxada (TLIM socorro = 2000)

| Seq. | Agente | VD | AM | VM | PR | Total | Custo trajeto A* | sobr média | sobr desvio | Na sequência | Tempo consumido |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 44 | 41 | 14 | 2 | 101 | 573,82 | 0,8081 | 0,1635 | 101 | 674,82 |
| 2 | 2 | 35 | 32 | 32 | 1 | 100 | 585,68 | 0,7662 | 0,1771 | 100 | 685,68 |
| 3 | 3 | 0 | 0 | 8 | 37 | 45 | 279,61 | 0,2611 | 0,0763 | 45 | 324,61 |
| 4 | 4 | 0 | 1 | 10 | 15 | 26 | 185,17 | 0,3215 | 0,1272 | 26 | 211,17 |
| 5 | 5 | 0 | 0 | 22 | 17 | 39 | 188,87 | 0,3821 | 0,1569 | 39 | 227,88 |
| μ ± σ |  |  |  |  |  | 62,20 ± 31,87 | 362,63 ± 180,52 |  |  |  |  |

## Tabela 1: resultados de socorro, config restrita (TLIM socorro = 200)

| Seq. | Agente | VD | AM | VM | PR | Total | Custo trajeto A* | sobr média | sobr desvio | Na sequência | Tempo consumido |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 2 | 3 | 2 | 0 | 7 | 118,25 | 0,7786 | 0,1659 | 10 | 125,25 |
| 2 | 2 | 3 | 3 | 3 | 1 | 10 | 181,75 | 0,7720 | 0,2095 | 10 | 191,75 |
| 3 | 3 | 0 | 0 | 1 | 3 | 4 | 47,90 | 0,3150 | 0,1218 | 4 | 51,90 |
| 4 | 4 | 0 | 0 | 2 | 1 | 3 | 98,20 | 0,3467 | 0,1181 | 3 | 101,20 |
| 5 | 5 | 0 | 0 | 1 | 2 | 3 | 93,25 | 0,3067 | 0,1652 | 3 | 96,25 |
| μ ± σ |  |  |  |  |  | 5,40 ± 2,73 | 107,87 ± 43,52 |  |  |  |  |

## Resultados acumulados do sistema (item 3)

Colunas *Ve*: exploração (encontradas); colunas *Vs*: socorro (salvas). Percentuais sobre as 410 vítimas do cenário.

| Config. | Ve VD | Ve AM | Ve VM | Ve PR | Total Ve | % Ve | Sobreposição | Vs VD | Vs AM | Vs VM | Vs PR | Total Vs | % Vs | Vs/Ve |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Relaxada | 79 | 74 | 86 | 72 | 311 | 75,9 | 0,000 | 79 | 74 | 86 | 72 | 311 | 75,9 | 1,000 |
| Restrita | 6 | 8 | 9 | 7 | 30 | 7,3 | 0,000 | 5 | 6 | 9 | 7 | 27 | 6,6 | 0,900 |

## Relaxada × restrita (apoio ao item 3a)

| Grandeza | Relaxada | Restrita | Relaxada / Restrita |
|---|---|---|---|
| TLIM exploração | 4000 | 400 | 10,00 |
| TLIM socorro | 2000 | 200 | 10,00 |
| Células no mapa explorado | 3334 | 477 | 6,99 |
| Ve (encontradas) | 311 | 30 | 10,37 |
| Vs (salvas) | 311 | 27 | 11,52 |
| Vs/Ve | 1,00 | 0,90 | 1,11 |
| Custo A* somado dos 5 socorristas | 1813,15 | 539,35 | 3,36 |
