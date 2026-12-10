# -*- coding: utf-8 -*-
"""Gera relatorio/relatorio.pdf da Tarefa 4 a partir dos CSV/figuras de saida/ (números lidos, não digitados)."""
import sys
import numpy as np, pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, HRFlowable, CondPageBreak)
from comum import *
from atribuicao import atribuir, tabela_atribuicao

os.makedirs(os.path.join(RAIZ, "relatorio"), exist_ok=True)
PDF = os.path.join(RAIZ, "relatorio", sys.argv[1] if len(sys.argv) > 1 else "relatorio.pdf")
NOME = "Vicente do Nascimento Seabra"

# ---------- dados ----------
T1 = pd.read_csv(os.path.join(SAIDA, "tabela1_resultados.csv"))
par = pd.read_csv(os.path.join(SAIDA, "param_ag.csv"))
lam12 = pd.read_csv(os.path.join(SAIDA, "param_lambda.csv"))
lam345 = pd.read_csv(os.path.join(SAIDA, "param_lambda_restritos.csv"))
cl, vit = carregar_clusters(), carregar_vitimas()
atrib, prio = atribuir(cl, vit)
f = lambda x, d=2: f"{x:.{d}f}".replace(".", ",")
fm = lambda m, s, d=2: f"{f(m, d)} ± {f(s, d)}"

# ---------- estilos ----------
AZUL = colors.HexColor("#1F3A5F")
corpo = ParagraphStyle("c", fontName="Helvetica", fontSize=11, leading=15, alignment=TA_JUSTIFY, spaceAfter=6)
item = ParagraphStyle("item", parent=corpo, leftIndent=16, bulletIndent=4, spaceAfter=4)
h1 = ParagraphStyle("h1", parent=corpo, fontName="Helvetica-Bold", fontSize=13, leading=16, textColor=AZUL, spaceBefore=12, spaceAfter=3, alignment=0, keepWithNext=1)
h2 = ParagraphStyle("h2", parent=corpo, fontName="Helvetica-Bold", spaceBefore=6, spaceAfter=4, alignment=0, keepWithNext=1)
leg = ParagraphStyle("leg", parent=corpo, fontName="Helvetica-Oblique", leading=13.5, alignment=0, spaceBefore=3, spaceAfter=10)
formula = ParagraphStyle("fm", parent=corpo, fontName="Helvetica-Oblique", alignment=1, spaceBefore=2, spaceAfter=8)
titulo = ParagraphStyle("t", parent=corpo, fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=AZUL, alignment=0, spaceAfter=2)
P = lambda s, st=corpo: Paragraph(s, st)
LI = lambda s: Paragraph(s, item, bulletText="•")


def H1(txt):
    return [P(txt, h1), HRFlowable(width="100%", thickness=0.8, color=AZUL, spaceBefore=0, spaceAfter=7)]


def tabela(dados, larguras, extra=()):
    t = Table(dados, colWidths=larguras, hAlign="CENTER")
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Helvetica", 11), ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 11),
                           ("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE6F2")),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F7FA")]),
                           ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
                           ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3), *extra]))
    return t


def img(path, largura):
    from PIL import Image as PI
    w, h = PI.open(path).size
    return Image(path, width=largura, height=largura * h / w)


def bloco(conteudo, legenda):
    return KeepTogether([conteudo, P(legenda, leg)])


S = []
S.append(P("Tarefa 4: Sequenciamento de socorro (VictSim)", titulo))
S.append(P(f"UTFPR - Curitiba - Sistemas Inteligentes - {NOME}", ParagraphStyle("sub", parent=corpo, alignment=0, spaceAfter=4)))
S.append(P("Cenário 75x75_410v, base (30,40), 5 socorristas, 410 vítimas do map.csv, agrupadas em 7 clusters na Tarefa 3. "
           "As coordenadas x_rel e y_rel são relativas à base, que é a origem (0,0) dos trajetos."))

# ================= 1. Estratégia =================
S += H1("1. Estratégia de socorro")
S.append(P("1.1 Agrupamento", h2))
S.append(LI("<b>Critério:</b> x_rel, y_rel e sobr (sobrevivência estimada), padronizados (média 0, desvio 1). tri e sobr vêm dos modelos CART das "
            "Tarefas 1 e 2. A posição reduz o deslocamento; sobr junta vítimas de mesma urgência."))
S.append(LI("<b>Número de clusters:</b> fixo, K=7 (K-Means; silhueta global 0,372, a melhor entre K = 5, 7 e 10), independente do número de socorristas. "
            "O mapa é conhecido; se mudar, repete-se a escolha de K."))
linhas = [["Cluster", "Vítimas", "Até 12 anos", "tri G/Y/R/B", "sobr méd.", "Socorrista(s)"]]
dono = {}
for ag, grupos in atrib.items():
    for c, parte, ids, fs in grupos:
        dono.setdefault(c, []).append(f"{ag}" + ("" if parte == "inteiro" else " (adultos)" if parte == "adultos" else " (crianças)"))
for c in prio:
    d = vit.loc[cl[c]]
    linhas.append([str(c), str(len(d)), str(int((d.idade <= IDADE_CRIANCA).sum())), "/".join(str(int((d.tri == k).sum())) for k in range(4)),
                   f(d.sobr.mean(), 3), ", ".join(dono[c])])
S.append(bloco(tabela(linhas, [1.8 * cm, 1.9 * cm, 2.5 * cm, 3.2 * cm, 2.3 * cm, 4.2 * cm]),
               "Tabela 1.1: clusters em ordem de prioridade (sobr média crescente) e socorristas responsáveis."))

S.append(P("1.2 Atribuição e coordenação", h2))
S.append(P("A atribuição está implementada em <i>atribuicao.py</i>, com regras determinísticas derivadas das restrições do enunciado e da prioridade por sobr:"))
S.append(LI("Os 3 clusters de maior prioridade (sobr média mais baixa) vão, um para cada, aos socorristas 3, 4 e 5, que só salvam maiores de 12 anos; "
            "eles levam só os adultos do cluster."))
S.append(LI("As crianças (até 12 anos) desses clusters críticos só podem ser salvas pelos socorristas 1 e 2. Os 4 clusters restantes vão inteiros para 1 e 2."))
S.append(LI("A divisão entre 1 e 2 é a que minimiza a diferença de carga (nº de vítimas), por busca exaustiva (2<super>7</super> combinações); no empate, "
            "minimiza a diferença na carga de crianças críticas."))
S.append(LI("Na sequência de 1 e 2, as crianças dos clusters críticos (fase 1) vêm antes das demais vítimas (fase 2), para não atrasar quem é mais urgente."))
S.append(P("O socorro é <b>em paralelo</b>: cada vítima pertence a uma única sequência, então não há disputa. Cada socorrista tem <b>uma sequência</b>, "
           "um único trajeto que sai da base, passa por todas as suas vítimas e volta à base. Resultado: socorrista 1 com "
           f"{int(T1.Total[0])} vítimas, 2 com {int(T1.Total[1])}, 3 com {int(T1.Total[2])}, 4 com {int(T1.Total[3])} e 5 com {int(T1.Total[4])}. "
           "O programa confere que nenhuma criança fica com 3, 4 ou 5 e que as 410 vítimas aparecem uma única vez."))

S.append(P("1.3 Sequenciamento", h2))
S.append(P("Cada socorrista ordena as suas vítimas com um Algoritmo Genético, com dois critérios:"))
S.append(LI("<b>Distância:</b> a ordem determina o trajeto; ordens ruins fazem o agente cruzar o mapa várias vezes. Minimizar a distância "
            "reduz o deslocamento total."))
S.append(LI("<b>Urgência:</b> vítimas com sobr baixa devem ser atendidas mais cedo. Cada vítima k recebe peso w<sub>k</sub> = 1 - sobr<sub>k</sub>, "
            "e penaliza-se a distância percorrida até chegar a ela, ponderada por esse peso (latência ponderada, critério clássico de escalonamento)."))
S.append(P("custo = D + λ · L, &nbsp; L = (1/n) · Σ w<sub>k</sub> · c<sub>k</sub>", formula))
S.append(P("D é a distância total do trajeto (com a volta à base) e c<sub>k</sub> a distância percorrida da base até a vítima k. "
           "A intenção é obter trajetos curtos sem abandonar a prioridade da estratégia: dentro de uma mesma fase, vítimas mais graves tendem a vir antes quando "
           "isso não custa muita distância. O peso λ regula esse equilíbrio (seção 2.1)."))

# ================= 2. Algoritmo =================
S += H1("2. Algoritmo de sequenciamento")
S.append(P("2.1 Algoritmo escolhido e parametrização", h2))
S.append(P("Algoritmo Genético, implementado em <i>ag.py</i>. Foram comparadas 3 configurações, com 5 execuções independentes (sementes 42 a 46) "
           "para os socorristas 1 e 2, os maiores sequenciamentos (λ = 1)."))
cfg = {"A": (50, "0,8", "0,1", 300), "B": (100, "0,9", "0,2", 500), "C": (200, "0,9", "0,3", 500)}
dados = [["Config.", "População", "Prob. cruz.", "Prob. mut.", "Gerações", "Custo soc. 1", "Custo soc. 2"]]
for k, (pop, pc, pm, g) in cfg.items():
    r1 = par[(par.config == k) & (par.agente == 1)].iloc[0]; r2 = par[(par.config == k) & (par.agente == 2)].iloc[0]
    dados.append([k, str(pop), pc, pm, str(g), fm(r1.custo_med, r1.custo_dp, 1), fm(r2.custo_med, r2.custo_dp, 1)])
S.append(bloco(tabela(dados, [1.7 * cm, 2.2 * cm, 2.3 * cm, 2.2 * cm, 2.1 * cm, 3.2 * cm, 3.2 * cm],
                      [("BACKGROUND", (0, 3), (-1, 3), colors.HexColor("#E4F2EA"))]),
               "Tabela 2.1: custo médio ± desvio padrão (amostral) em 5 execuções. Quanto menor, melhor. Escolhida a configuração C."))
S.append(P("A configuração C teve o menor custo médio nos dois sequenciamentos, e foi adotada (população 200, cruzamento 0,9, mutação 0,3, 500 gerações), "
           "com a melhor de 5 execuções por socorrista. Para o peso λ, a tabela abaixo mostra a distância D e a latência L (médias de 5 execuções) para "
           "os socorristas 2, 3 e 5."))
dados = [["λ", "Soc. 2: D", "Soc. 2: L", "Soc. 3: D", "Soc. 3: L", "Soc. 5: D", "Soc. 5: L"]]
for lam in sorted(lam12.lam.unique()):
    a = lam12[(lam12.lam == lam) & (lam12.agente == 2)].iloc[0]
    b3 = lam345[(lam345.lam == lam) & (lam345.agente == 3)].iloc[0]
    b5 = lam345[(lam345.lam == lam) & (lam345.agente == 5)].iloc[0]
    dados.append([f(lam, 1), f(a.D, 1), f(a.L, 1), f(b3.D, 1), f(b3.L, 1), f(b5.D, 1), f(b5.L, 1)])
S.append(bloco(tabela(dados, [1.5 * cm, 2.4 * cm, 2.4 * cm, 2.4 * cm, 2.4 * cm, 2.4 * cm, 2.4 * cm],
                      [("BACKGROUND", (0, 3), (-1, 3), colors.HexColor("#E4F2EA"))]),
               "Tabela 2.2: efeito do peso λ (D = distância; L = latência ponderada; menores são melhores)."))
S.append(P("Com λ = 0 só a distância conta. No socorrista 3, λ = 1 reduz L de " + f(lam345[(lam345.lam == 0) & (lam345.agente == 3)].L.iloc[0], 1) + " para "
           + f(lam345[(lam345.lam == 1) & (lam345.agente == 3)].L.iloc[0], 1) + " ao custo de um aumento de D; acima de 1 a latência quase não melhora, "
           "e no socorrista 5 λ = 5 piora muito a distância. Nos socorristas 1 e 2, cujos clusters são pouco urgentes (sobr média alta), λ altera pouco o resultado. "
           "Adotou-se <b>λ = 1</b>, valor em que D e L têm a mesma ordem de grandeza e no qual a maior parte do ganho de L já ocorre. "
           "O ruído entre execuções (veja o desvio na Tabela 2.1) é do mesmo tamanho de algumas diferenças da Tabela 2.2, e por isso não se ajustou λ além disso."))

S.append(P("2.2 Modelagem", h2))
S.append(LI("<b>Indivíduo:</b> permutação das vítimas do socorrista, que é a ordem de socorro; a rota é base, vítimas na ordem, base."))
S.append(LI("<b>Aptidão:</b> custo = D + λ · L (seção 1.3), a minimizar."))
S.append(LI("<b>População inicial:</b> 200 indivíduos, 199 permutações aleatórias e 1 gerada pelo vizinho mais próximo (vai sempre à vítima mais próxima); "
            "todos respeitam a ordem das fases."))
S.append(LI("<b>Seleção:</b> torneio de tamanho 3. <b>Elitismo:</b> os 2 melhores passam sem alteração."))
S.append(LI("<b>Cruzamento:</b> de ordem (OX), com probabilidade 0,9. Copia um trecho de um pai e completa com os genes restantes na ordem do outro."))
S.append(LI("<b>Mutação:</b> probabilidade 0,3 por indivíduo; metade das vezes troca duas posições, metade inverte um trecho."))
S.append(LI("<b>Infactíveis:</b> OX e as mutações sempre geram permutações válidas. A única restrição é de fase (crianças críticas antes das demais, "
            "só para os socorristas 1 e 2). Um indivíduo que a viole é reparado por ordenação estável por fase, que mantém a ordem relativa dentro de cada fase."))
S.append(LI("<b>Parada:</b> 500 gerações ou 150 gerações seguidas sem melhora. Sementes fixas (42 a 46); vale a execução de menor custo."))

# ================= 3. Distância =================
S += H1("3. Distância estimada do trajeto")
S.append(P("Para cada sequência, a distância é a soma das distâncias euclidianas entre pontos consecutivos do trajeto base, v<sub>1</sub>, ..., v<sub>n</sub>, base, "
           "sem considerar obstáculos:"))
S.append(P("d = √(Δx² + Δy²), &nbsp; distância = d(base, v<sub>1</sub>) + Σ d(v<sub>i</sub>, v<sub>i+1</sub>) + d(v<sub>n</sub>, base)", formula))
S.append(P("Ela foi recalculada em separado, a partir dos arquivos de ordem gravados e das coordenadas de cada vítima, e coincide com o D do AG. "
           "Como referência, a tabela compara com uma ordem aleatória (média de 500, respeitando as fases) e com o vizinho mais próximo."))
dados = [["Socorrista", "Aleatória", "Vizinho mais próx.", "AG", "Redução vs.\nviz. próx."]]
for _, r in T1.iterrows():
    dados.append([str(int(r.Agente)), f(r.aleatoria, 1), f(r.vizinho_proximo, 1), f(r.Distancia, 1), f"{f((1 - r.Distancia / r.vizinho_proximo) * 100, 1)}%"])
S.append(bloco(tabela(dados, [2.4 * cm, 2.8 * cm, 4 * cm, 2.4 * cm, 4 * cm]),
               "Tabela 3.1: distância do trajeto (células) por método. O AG reduz de " + f(((1 - T1.Distancia / T1.aleatoria) * 100).min(), 0) + "% a " + f(((1 - T1.Distancia / T1.aleatoria) * 100).max(), 0) + "% em relação à ordem aleatória e de " +
               f"{f(((1 - T1.Distancia / T1.vizinho_proximo) * 100).min(), 1)}% a {f(((1 - T1.Distancia / T1.vizinho_proximo) * 100).max(), 1)}% em relação ao vizinho mais próximo."))

# ================= 4. Resultados =================
S.append(CondPageBreak(9 * cm))
S += H1("4. Resultados")
dados = [["Seq.", "Agente", "VD", "AM", "VM", "PR", "Total\nvítimas", "Distância\ntrajeto", "μ sobr", "σ sobr"]]
for _, r in T1.iterrows():
    dados.append([str(int(r["Seq."])), str(int(r.Agente)), str(int(r.VD)), str(int(r.AM)), str(int(r.VM)), str(int(r.PR)), str(int(r.Total)),
                  f(r.Distancia, 2), f(r.sobr_media, 4), f(r.sobr_dp, 3)])
dados.append(["", "", "", "", "", "", fm(T1.Total.mean(), T1.Total.std(ddof=1), 1), fm(T1.Distancia.mean(), T1.Distancia.std(ddof=1), 1), "", ""])
S.append(bloco(tabela(dados, [1.2 * cm, 1.6 * cm, 1.1 * cm, 1.1 * cm, 1.1 * cm, 1.1 * cm, 2.1 * cm, 2.7 * cm, 1.8 * cm, 1.7 * cm],
                      [("BACKGROUND", (2, 0), (2, 0), colors.HexColor("#8FD3A8")), ("BACKGROUND", (3, 0), (3, 0), colors.HexColor("#F7E04B")),
                       ("BACKGROUND", (4, 0), (4, 0), colors.HexColor("#E0453A")), ("BACKGROUND", (5, 0), (5, 0), colors.HexColor("#202830")),
                       ("TEXTCOLOR", (5, 0), (5, 0), colors.white), ("FONT", (6, 6), (7, 6), "Helvetica-Bold", 10), ("SPAN", (0, 6), (5, 6))]),
               "Tabela 1: resultados de socorro. VD, AM, VM e PR = vítimas verdes, amarelas, vermelhas e pretas (tri 0 a 3). Distância em células, "
               "ida e volta à base. σ é o desvio padrão amostral. Última linha: média ± desvio das 5 sequências."))
S.append(P("Os socorristas 3, 4 e 5, com os clusters críticos, têm sobr média entre " + f(T1.sobr_media[2:].min(), 2) + " e " + f(T1.sobr_media[2:].max(), 2) +
           " e só vítimas vermelhas e pretas; os socorristas 1 e 2 reúnem as verdes e amarelas e as crianças dos clusters críticos, com sobr média de " +
           f(T1.sobr_media[0], 2) + " e " + f(T1.sobr_media[1], 2) + ". A distância depende do número de vítimas e da dispersão de cada região, então não é comparável diretamente "
           "entre socorristas. A soma dos 5 trajetos é " + f(T1.Distancia.sum(), 1) + " células."))
S.append(bloco(img(os.path.join(SAIDA, "rotas_convergencia.png"), 15 * cm),
               "Figura 4.1: trajeto de cada socorrista (estrela = base; cores = classe de tri; cinza = paredes do map.csv) e convergência do AG."))
S.append(P("<b>Limitações.</b> (i) A distância ignora obstáculos e o custo de cada célula; o trajeto real é mais longo. (ii) O AG é estocástico e não garante o ótimo: "
           "para o socorrista 2 o custo variou entre as 5 execuções (Tabela 2.1); por isso vale a melhor. (iii) A população inicial contém uma solução gulosa, e a curva "
           "de convergência parte dela. (iv) O socorro não é executado nesta tarefa, então a ajuda entre agentes da Tarefa 3 não é simulada."))

doc = SimpleDocTemplate(PDF, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=1.7 * cm,
                        title="Tarefa 4 - Sequenciamento de socorro", author=NOME)
doc.build(S)
import pymupdf
d = pymupdf.open(PDF)
print("páginas:", len(d))
for i, p in enumerate(d):
    p.get_pixmap(dpi=70).save(os.path.join(RAIZ, "relatorio", f"prev_p{i+1}.png"))
