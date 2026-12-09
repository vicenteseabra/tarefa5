# Resultados (gerado por `codigo/resultados.py`; não editar à mão)

Fonte: `saida/<config>/resultados.json` (o que o simulador registrou, gravado por `main.py`) e `data.csv` do VictimSim (tri e sobr reais). Estados e sobr são os reais; sobr média e desvio são das vítimas salvas da sequência; desvios populacionais (ddof = 0); custo do trajeto = só a caminhada pelo A\*. Colunas além das do enunciado: *Na sequência* (vítimas que a Fase 2 deu ao socorrista) e *Tempo consumido* (caminhada + kits, segundo o simulador).

## Tabela 1: resultados de socorro, config relaxada (TLIM socorro = 2000)

| Seq. | Agente | VD | AM | VM | PR | Total | Custo trajeto A* | sobr média | sobr desvio | Na sequência | Tempo consumido |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 54 | 52 | 22 | 3 | 131 | 802,03 | 0,8018 | 0,1717 | 131 | 933,03 |
| 2 | 2 | 41 | 51 | 29 | 10 | 131 | 653,40 | 0,7354 | 0,2123 | 131 | 784,41 |
| 3 | 3 | 0 | 0 | 9 | 17 | 26 | 203,60 | 0,2881 | 0,1109 | 26 | 229,60 |
| 4 | 4 | 0 | 0 | 20 | 42 | 62 | 344,65 | 0,2977 | 0,1136 | 62 | 406,64 |
| 5 | 5 | 0 | 0 | 23 | 19 | 42 | 254,37 | 0,3795 | 0,1581 | 42 | 296,38 |
| μ ± σ |  |  |  |  |  | 78,40 ± 44,44 | 451,61 ± 234,68 |  |  |  |  |

## Tabela 1: resultados de socorro, config restrita (TLIM socorro = 200)

| Seq. | Agente | VD | AM | VM | PR | Total | Custo trajeto A* | sobr média | sobr desvio | Na sequência | Tempo consumido |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 3 | 0 | 0 | 4 | 195,52 | 0,7900 | 0,1168 | 15 | 199,52 |
| 2 | 2 | 0 | 0 | 1 | 0 | 1 | 142,17 | 0,4500 | 0,0000 | 12 | 143,17 |
| 3 | 3 | 0 | 0 | 0 | 4 | 4 | 177,43 | 0,2250 | 0,0335 | 5 | 181,43 |
| 4 | 4 | 0 | 0 | 2 | 2 | 4 | 97,27 | 0,3000 | 0,1358 | 4 | 101,28 |
| 5 | 5 | 0 | 0 | 3 | 0 | 3 | 128,52 | 0,6733 | 0,0694 | 5 | 131,53 |
| μ ± σ |  |  |  |  |  | 3,20 ± 1,17 | 148,19 ± 34,96 |  |  |  |  |

## Resultados acumulados do sistema (item 3)

Colunas *Ve*: exploração (encontradas); colunas *Vs*: socorro (salvas). Percentuais sobre as 410 vítimas do cenário.

| Config. | Ve VD | Ve AM | Ve VM | Ve PR | Total Ve | % Ve | Sobreposição | Vs VD | Vs AM | Vs VM | Vs PR | Total Vs | % Vs | Vs/Ve |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Relaxada | 95 | 103 | 103 | 91 | 392 | 95,6 | 0,538 | 95 | 103 | 103 | 91 | 392 | 95,6 | 1,000 |
| Restrita | 12 | 10 | 12 | 7 | 41 | 10,0 | 0,220 | 1 | 3 | 6 | 6 | 16 | 3,9 | 0,390 |

## Relaxada × restrita (apoio ao item 3a)

| Grandeza | Relaxada | Restrita | Relaxada / Restrita |
|---|---|---|---|
| TLIM exploração | 4000 | 400 | 10,00 |
| TLIM socorro | 2000 | 200 | 10,00 |
| Células no mapa explorado | 4787 | 640 | 7,48 |
| Ve (encontradas) | 392 | 41 | 9,56 |
| Vs (salvas) | 392 | 16 | 24,50 |
| Vs/Ve | 1,00 | 0,39 | 2,56 |
| Custo A* somado dos 5 socorristas | 2258,06 | 740,93 | 3,05 |
