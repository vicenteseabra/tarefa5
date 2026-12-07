# Fase 3: socorro e resultados (plano de execução)

Branch: `fase3-socorro` (a partir da `main` com as Fases 1 e 2). Documentos irmãos: [plano_implementacao.md](plano_implementacao.md)
(seção 5: o desenho do A\* e do corte) e [divisao_em_fases.md](divisao_em_fases.md) (escopo e contratos).

Regra de trabalho: um passo de cada vez, na ordem abaixo. Cada passo só termina quando (1) a verificação dele passa e
(2) foi conferido com o trecho do enunciado indicado na coluna "Enunciado".

## 1. O que o enunciado exige da Fase 3

| Ref. | Exigência (texto do enunciado, resumido) | Onde fica no código |
|---|---|---|
| §1 Socorro | ir até cada vítima, deixar o kit e, **antes do fim do tempo limite, voltar à base** | `soc.py` |
| §2.2 | socorristas 1 e 2 salvam todas as idades; 3, 4 e 5 só maiores de 12 anos | garantido pela Fase 2 (C2); a Fase 3 **confere** em `resultados.py` |
| §2.6 | sair da base, salvar as vítimas dos seus agrupamentos **na ordem da estratégia**, voltar à base no TLIM; **o caminho entre as vítimas DEVE ser feito pelo A\***; vítima socorrida = `first_aid()` na posição dela | `astar.py`, `soc.py` |
| §2.7 | rodar com relaxada (4000/2000) e restrita (400/200) | `gerar_cfg.py`, `main.py` |
| §3.1 item 1f | como foi feita a trajetória, a **interrupção** quando é hora de voltar e o **retorno** | `docs/relatorio_fase3.md` |
| §3.1 item 2a, 2b | `g(n)`; `h(n)` com justificativa de admissibilidade e consistência | `astar.py` + relatório |
| §3.1 item 2c | Tabela 1 por config: Seq., Agente, VD/AM/VM/PR salvas, Total, Custo do trajeto A\*, `sobr` média e desvio; última linha μ ± σ de Total e Custo | `resultados.py` |
| §3.1 item 3 | tabela acumulada: encontradas por estado, Ve, %Ve, sobreposição, salvas por estado, Vs, %Vs, Vs/Ve; **3a: a diferença relaxada × restrita foi linear?** | `resultados.py` + relatório |
| §3.1 itens 4 e 5 | opcionais, **sem uso de modelos de linguagem** | fora da Fase 3; não são redigidos com IA |
| §3.2 | código sem o VictimSim; `cluster_*.txt` ordenados; PDF | `cluster_*.txt` já são gravados pela Fase 2; `main.py` mantém isso |

Leituras do enunciado que valem para as tabelas:
- **Desvio padrão de `sobr`** = desvio dos valores de `sobr` das vítimas, não o erro padrão da média. O exemplo da Tabela 1 prova:
  média 0,5275 e desvio 0,36 com 15 vítimas; como erro padrão, o desvio dos valores seria 0,36·√15 ≈ 1,39, impossível para `sobr` ∈ [0, 1].
- **Estados e `sobr` nas tabelas são os reais** do simulador (`env.tri`, `env.sobr`). O texto da Fase 2 (item 1c) já assume isso:
  o planejamento usa os valores previstos, os reais só medem o resultado.
- **Sequência k = socorrista k** (5 sequências por config). Os `cluster_k.txt` guardam a sequência **planejada**; o que o corte
  deixou de fora aparece na Tabela 1, não nesses arquivos.

## 2. Contratos que a Fase 3 consome (conferidos no código da `main`)

- **C1** (Fase 1, `merge_maps`): `mapa.map_data[(x, y)] = (dificuldade, seq|NO_VICTIM, ações)`, coordenadas relativas à base.
  Só tem células visitadas (livres, dificuldade conhecida); a base `(0, 0)` tem dificuldade 1 (conferido no `env`).
  `vitimas[seq] = ((x, y), sinais)`.
- **C2** (Fase 2, `planejar`): `{1..5: [seq]}`; o mestre chama `rescuers[k].do_rescue(mapa, vitimas, plano[k+1])` (`soc.py:42-43`).
- Toda vítima do C2 está numa célula do mapa (o explorador pisou nela para ler os sinais), e todas as células do mapa
  são alcançáveis a partir da base pelo próprio mapa (cada explorador anda em árvore a partir da base). O A\* sempre acha caminho.

## 3. Fatos medidos que o desenho precisa respeitar

| Fato | Valor | Consequência |
|---|---|---|
| Custo do passo no simulador | `(1,0 reto \| 1,5 diagonal) × dificuldade da célula de DESTINO` (`physical_agent._walk`) | ida e volta têm custos diferentes: a volta é um A\* próprio `(vítima → base)`, nunca a ida invertida |
| Menor dificuldade no mapa explorado | 0,5 (relaxada e restrita) | `h` é escalada por `d_min` lido do mapa; com 1 a heurística superestima e o A\* deixa de ser ótimo |
| Erro das dificuldades no mapa (deduzidas pelo explorador via `rtime`) | ≤ 2,2·10⁻¹³ | folga de 1e-6 no orçamento basta |
| Diagonal no simulador | só testa a célula de destino (não as quinas) | o A\* também não testa quinas |
| Relaxada (TLIM 2000) | maior trajeto estimado 933 (socorrista 1) | o corte não deve atuar: Vs/Ve ≈ 1 |
| Restrita (TLIM 200) | 16 de 41 salvas seguindo a ordem da Fase 2 (seção 6) | o corte atua em 4 dos 5 socorristas; decisão D0 |
| Tempo de CPU do planejamento | ~80 s na relaxada (Fase 2) | não consome TLIM (o simulador só desconta ações) |

## 4. Passos

| # | Passo | Arquivos | Verificação (critério para avançar) | Enunciado |
|---|---|---|---|---|
| 0 | Preparação | branch, submódulo `VictSim3` em `803a01e`, venv | Fases 1 e 2 reproduzem os números da `main` (seção 5) | n/a |
| 1 | A\* | `astar.py`, `testar_astar.py` | (a) mesmo custo que um Dijkstra independente em 200 pares aleatórios do `mapa_completo()`, nos dois sentidos; (b) consistência conferida aresta por aresta, `h(n) ≤ c(n,n') + h(n')`, para alguns destinos; (c) soma do custo das ações devolvidas == custo devolvido | §2.6; 2a; 2b |
| 2 | Plano de socorro com corte e retorno | `soc.py` (`montar_plano`, função pura), `testar_socorro.py` | com `mapa_completo()` + `vitimas_reais()` + sequências da T4: TLIM 2000 sem corte; TLIM 200 com corte; sempre: custo total ≤ TLIM − folga, o plano termina na base (Σdx = Σdy = 0), vítimas marcadas == socorridas, **ordem da sequência preservada** | §1; §2.6; 1f |
| 3 | Execução no simulador | `soc.py` (`do_rescue`, `deliberate`) | restrita e depois relaxada: 5 socorristas `ENDED`, nenhum `DEAD`; `env.saved` de cada um == socorridas planejadas; tempo consumido medido (`TLIM − rtime`) == custo planejado + nº de kits × `COST_FIRST_AID` | §1; §2.6 |
| 4 | Configs e ponto de entrada | `gerar_cfg.py` (sai de `rodar_exploracao.escrever_cfg`), `main.py` (sai de `rodar_exploracao.py`) | `python main.py relaxada\|restrita` roda tudo sem janela, grava `cluster_*.txt` (como hoje) e `saida/<config>/resultados.json`; cfgs gerados idênticos aos versionados | §2.7; §3.2 |
| 5 | Tabelas | `resultados.py` (reusa `metricas_exp.py`) | Tabela 1 por config e tabela acumulada em `saida/` (markdown + csv); salvas ⊆ encontradas; restritos sem criança (idade real de `env.signals`); nº por estado bate com o `print_acum_results` do simulador | 2c; 3 |
| 6 | Rodada final | `saida/` | as 2 configs completas; números conferidos com os passos 3 e 5 | §2.7; 3a |
| 7 | Relatório da Fase 3 | `docs/relatorio_fase3.md`; atualizar seção 0 e decisões do `plano_implementacao.md` | itens 1f, 2a, 2b, 2c, 3 e 3a redigidos com os números do passo 6; 4 e 5 ficam para o trio, sem IA | §3.1 |
| 8 | PR para a `main` | n/a | revisão do grupo | n/a |

### 4.1 Detalhes do passo 1 (A\*)

- `AEstrela(mapa, custo_linha, custo_diag)`: guarda `d_min = min(dificuldade no mapa)` e um cache por par `(origem, destino)`.
- Vizinhos: as 8 direções **na ordem de `AbstAgent.AC_INCR`**, só células presentes no mapa.
- `g`: soma de `custo_base(dx, dy) × dificuldade(destino do passo)`, com `custo_base` vindo do cfg do agente (não fixar 1,0/1,5 no código).
- `h(n) = d_min · [custo_linha·(Δx + Δy) + (custo_diag − 2·custo_linha)·min(Δx, Δy)]` (octil escalada).
  - admissível: todo passo custa pelo menos `d_min × custo_base`, e a octil é o menor custo base entre dois pontos no grid de 8 vizinhos
    (vale porque `custo_linha ≤ custo_diag ≤ 2·custo_linha`);
  - consistente: a octil obedece à desigualdade triangular com passos de custo base, `octil(n) ≤ custo_base(n→n') + octil(n')`;
    multiplicando por `d_min` e usando `d_min·custo_base ≤ c(n, n')`, sai `h(n) ≤ c(n, n') + h(n')`.
- Saída: `(lista de (dx, dy), custo)`; mesma origem e destino → `([], 0)`.

### 4.2 Detalhes do passo 2 (corte e retorno, decidido no planejamento)

Os custos são determinísticos e o mapa é exato, então o corte é calculado antes de andar (`montar_plano`):

```
pos = base ; gasto = 0 ; acoes = [] ; socorridas = []
para seq na sequência (na ordem da Fase 2):
    ida,  c_ida  = A*(pos, vítima)
    _,    c_volta = A*(vítima, base)
    se gasto + c_ida + COST_FIRST_AID + c_volta <= TLIM − folga:
        acoes += ida (último passo marcado com tem_vitima) ; gasto += c_ida + COST_FIRST_AID ; pos = vítima
    senão: [decisão D1: pular a vítima ou parar aqui]
acoes += A*(pos, base)
```

Invariante que garante o retorno: depois de cada vítima aceita, o orçamento restante cobre `A*(pos, base)`; ao recusar uma vítima,
`pos` não muda e o invariante continua valendo. `deliberate` fica como no esqueleto: uma ação por chamada, `first_aid()` quando marcada,
`return False` com o plano vazio (o agente está na base → `ENDED`).

## 5. Estado de partida (passo 0, conferido em 2026-12-06)

- `main` em `51f957d` (merge do PR #1 da Fase 2); simulador no submódulo `803a01e`.
- Python: venv da T04 (3.14, sklearn 1.9.1, pygame-ce 2.5.8). Os `.joblib` foram treinados com sklearn 1.8.0.
- Fase 1: relaxada 392/410 (sobreposição 0,538), restrita 41/410 (0,220); exploradores `ENDED`.
- Fase 2: `testar_planejamento.py` passa (casos 0/1/2/3/8 vítimas; 410 sem repetição e restritos sem criança; sequências
  **idênticas** às da T4). Rodando as duas configs, os `cluster_*.txt` regravados saem idênticos byte a byte aos versionados
  (relaxada 131/131/26/62/42, restrita 15/12/5/4/5). O sklearn 1.9.1 avisa da versão dos `.joblib`, mas as previsões não mudaram.

## 6. Estimativa do corte (sequências da Fase 2, custo exato sobre o mapa explorado)

Dijkstra sobre o mapa do mestre (mesmo custo que o A\* vai achar), orçamento `ida + kit + volta ≤ TLIM`.

| Config | Socorrista | Na sequência | Custo sem corte | Salvas seguindo a ordem (pular = parar) | Salvas em ordem gulosa por custo A\* (mesmas vítimas) |
|---|---|---|---|---|---|
| restrita (200) | 1 | 15 | 420,0 | 4 | 9 |
| | 2 | 12 | 296,9 | 1 | 11 |
| | 3 | 5 | 251,2 | 4 | 4 |
| | 4 | 4 | 101,3 | 4 | 4 |
| | 5 | 5 | 386,9 | 3 | 3 |
| | **total** | **41** | | **16** | **31** |
| relaxada (2000) | 1..5 | 131/131/26/62/42 | 933,0 / 784,4 / 229,6 / 406,6 / 296,4 | todas (392) | todas |

- Na restrita, **36 das 41** vítimas cabem numa ida e volta direta da base; a geometria não é o gargalo. Custo da base até
  cada vítima encontrada: mínimo 2,6, mediana 49,4, máximo 126,5.
- A perda vem da **ordem**: o AG da T4 mede distância euclidiana e põe as crianças dos grupos graves primeiro (fase 1). Exemplo:
  a 1ª vítima do socorrista 2 custa 142,2 de ida e volta (71 % do orçamento) e depois nenhuma outra cabe.
- "Pular" e "parar" dão o mesmo resultado nos dados atuais: depois da primeira recusa, nenhuma vítima seguinte cabe.

## 7. Decisões a fechar

| # | Decisão | Proposta | Estado |
|---|---|---|---|
| D0 | Ordem do socorro quando o tempo não dá para todos (restrita): **seguir a sequência da Fase 2** (16 salvas, fiel à §2.6 "de acordo com a estratégia definida anteriormente") ou **melhorar a ordem** (até 31). Se for melhorar, o lugar certo é a Fase 2 (AG com custo A\* real e/ou ciente do TLIM), não a Fase 3 | seguir a sequência agora; levar ao trio a troca prioridade × quantidade (bom material para o item 3a) | **aceita** pelo responsável da Fase 3 (seguir a sequência); falta levar ao trio |
| D1 | Vítima que não cabe no tempo: **pular** e tentar as seguintes, ou **parar** | pular (nos dados atuais dá o mesmo que parar; em geral salva mais e não muda a ordem) | **aceita** |
| D2 | `sobr` média/desvio da Tabela 1: das vítimas **salvas** da sequência ou de todas as planejadas | salvas (é o que as colunas VD..PR e Total contam) | **aceita** |
| D3 | Desvio padrão populacional (`ddof=0`) ou amostral (`ddof=1`) | populacional (definido com 1 vítima; declarar no relatório) | **aceita** |
| D4 | "Custo do trajeto A\*": só caminhada ou também os kits | só caminhada (soma dos custos A\*); tempo total consumido numa coluna à parte | **aceita** |
| D5 | `main.py` substitui `rodar_exploracao.py` (com `git mv`) | sim, um único ponto de entrada; avisar o grupo | **aceita**; grupo avisado |
| D6 | Estados reais nas tabelas (decisão 6 do plano geral) | reais (já assumido no texto da Fase 2) | **aceita** |

## 8. Registro dos passos

| Passo | Estado | Verificação | Conferência com o enunciado e as outras fases |
|---|---|---|---|
| 0 | feito | Fases 1 e 2 reproduzem a `main` (seção 5) | n/a |
| 1 | feito | `python testar_astar.py` (~5 s): 400 buscas (200 pares × 2 sentidos) com o custo de um Dijkstra independente; ações seguidas chegam ao destino somando o custo; `h` consistente em todas as arestas e admissível em todas as células para 6 destinos; casos limite. Mapa completo: 5070 células livres, 1 isolada (fora dos sorteios; o mapa explorado não tem isoladas). A\*: ~7 ms por busca | §2.6 (o caminho é feito pelo A\*, usado no passo 2 para base → vítima, vítima → vítima e vítima → base); 2a e 2b (`g`, `h`, admissibilidade e consistência no docstring de `astar.py`, base do texto do relatório). C1: lê `map_data[(x, y)][0]` (dificuldade), coordenadas relativas à base; custos vêm do cfg do agente |
| 2 | feito | `python testar_socorro.py` (~15 s): 40 planos (5 sequências da T4 × 8 TLIMs de 0 a 2000) com as ações executadas sobre o mapa: terminam na base, gastam ≤ TLIM − folga, tempo e caminhada batem com o plano, kits nas posições das socorridas, ordem da sequência mantida, cada pulada de fato não cabia; casos limite (sequência vazia, TLIM 0). Com TLIM 2000 o tempo total (928,4 / 899,2 / 422,6 / 301,0 / 279,2) é idêntico à estimativa independente da seção 6; com TLIM 200 sobra no máximo 5,9 de folga | §1 (vai até cada vítima, deixa o kit e volta à base antes do TLIM); §2.6 (todos os trechos pelo A\*, ordem da estratégia da Fase 2 preservada); 1f (interrupção e retorno descritos no docstring de `montar_plano`). C1: `vitimas[seq][0]`; C2: a sequência só perde vítimas, nunca ganha, então a regra de idade dos socorristas 3–5 continua valendo. `fixtures.custos_cfg()` adicionado (lê os custos do cfg dos agentes) |
| 3 | feito | `python testar_integracao.py [relaxada\|restrita]` (restrita ~1 min, relaxada ~6 min): os 10 agentes `ENDED` nas duas configs; socorrista k recebeu a sequência k do mestre e salvou exatamente as vítimas planejadas (`env.saved`), nenhuma duas vezes; tempo consumido no simulador == tempo planejado (tolerância 1e-9); salvas ⊆ encontradas; restritos sem criança (idade real). **Restrita:** salvas 4/1/4/4/3 de 15/12/5/4/5 → Vs = 16 de Ve = 41 (0,390); SOC_1 termina com 0,48 de sobra. **Relaxada:** 131/131/26/62/42, todas → Vs = Ve = 392 (1,000); tempo 933,0 / 784,4 / 229,6 / 406,6 / 296,4 de 2000. Números idênticos à estimativa da seção 6 | §1 e §2.6 (sai da base, socorre na ordem pelo A\*, `first_aid` na posição da vítima, volta à base dentro do TLIM); §2.2 (3–5 só maiores de 12, conferido com a idade real); §2.7 (as duas configs rodadas). C2: `rescuers[k]` recebe `plano[k+1]` e o nome `SOC_k` corresponde |
| 4 | feito | `python gerar_cfg.py` gera os 20 cfg idênticos aos versionados; `python main.py` (sem config roda as duas no mesmo processo, ~6 min) termina com os 10 agentes `ENDED` nas duas configs, regrava `cluster_*.txt` idênticos e grava `saida/<config>/resultados.json` (estado, tempo consumido, encontradas e salvas de cada agente segundo o simulador; sequência, socorridas, puladas e custo A\* de cada socorrista), conferido: salvas == planejadas, consumido == planejado, `cluster_k.txt` == sequência do SOC_k. `testar_integracao.py restrita` continua passando importando de `main.py` | §2.7 (as duas configs com os TLIMs da tabela, vindos de `comum.CONFIGS`); §3.2 (código fora do VictimSim; `cluster_*.txt` na ordem de socorro, iguais ao que cada socorrista executou). `rodar_exploracao.py` virou `main.py` (`git mv`, grupo avisado) |
| 5 | feito | `python resultados.py` (~1,5 s, sem simulador) lê os `resultados.json` e o `data.csv` (tri, sobr e idade reais) e grava `saida/tabelas.md`, `saida/<config>/tabela1.csv` e `saida/tabela_acumulada.csv`; antes, confere todos `ENDED`, nenhuma vítima salva duas vezes, salvas ⊆ encontradas, restritos sem criança. Conferido contra o que o próprio VictimSim imprimiu (`print_results` e `print_acum_results` no log do passo 4): VD/AM/VM/PR e tempo consumido de cada SOC e Ve/Vs por estado batem nas duas configs. Sobreposição igual à da Fase 1 (0,538 e 0,220). `main.py` chama `resultados.gerar()` ao final; rodá-lo de novo reproduz as tabelas byte a byte. A fórmula da sobreposição virou `metricas_exp.sobreposicao()` (usada pela Fase 1 e pelas tabelas) | 2c (Tabela 1 por config com Seq., Agente, VD/AM/VM/PR, Total, Custo trajeto A\*, sobr média e desvio, e a linha μ ± σ de Total e Custo); 3 (tabela acumulada com as colunas de exploração, sobreposição, socorro e Vs/Ve); 3a (tabela de razões relaxada/restrita como apoio à discussão). Decisões D2, D3, D4 e D6 aplicadas e declaradas no próprio `tabelas.md` |
| 6 | feito | `python main.py` (as duas configs, com todo o código no lugar): os 20 agentes `ENDED`, nenhuma linha de morte ou término fora da base no log do simulador; as 16 saídas versionadas em `saida/` (`cluster_*.txt`, `resultados.json`, `tabela1.csv`, `tabela_acumulada.csv`, `tabelas.md`) saíram idênticas byte a byte; Tabela 1 e acumulada conferidas de novo contra as impressões do VictimSim desta rodada. Testes sem simulador repetidos: `testar_astar.py`, `testar_socorro.py` e `testar_planejamento.py` (Fase 2, por causa do `fixtures.py`) passam. Números finais: relaxada Ve = Vs = 392 (95,6 %, Vs/Ve = 1,000, sobreposição 0,538); restrita Ve = 41 (10,0 %), Vs = 16 (3,9 %), Vs/Ve = 0,390, sobreposição 0,220 | §2.7 (as duas configs); critério global do plano (nenhum agente `DEAD` nas duas configs); números do item 3 e da discussão do 3a fechados para o passo 7 |
| 7 | feito | `docs/relatorio_fase3.md`: itens 1f, 2 (intro, 2a, 2b, 2c) e 3 (com 3a), com as tabelas copiadas por script de `saida/tabelas.md` e os números da rodada final; cada número citado tem origem registrada neste plano ou nas tabelas. Seção 0 e decisões 3 e 6 do `plano_implementacao.md` atualizadas. Itens 4 e 5 não redigidos (enunciado: sem uso de modelos de linguagem). Um .docx do relatório completo (1a e 4–5 como pendências; 1b–1e do `relatorio_fase2.md`; 1f, 2 e 3 daqui) foi gerado fora do repositório para edição conjunta no Google Docs | §3.1: 1f (trajetória, interrupção e retorno), 2a (g), 2b (h, admissibilidade e consistência), 2c (Tabela 1 das duas configs), 3 (tabela acumulada) e 3a (linearidade) |
| 8 | em revisão | branch `fase3-socorro` enviada ao `origin` para o PR na `main`; aguarda a revisão do grupo. Antes do envio, os números do 3a que não estão nas tabelas (36 de 41 alcançáveis, mediana 49,4 e máximo 126,5 do custo base → vítima, 478 células com dificuldade < 1) foram recalculados | revisão do grupo |
