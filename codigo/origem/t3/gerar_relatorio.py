# -*- coding: utf-8 -*-
"""História 9: gera relatorio/relatorio.pdf (A4, fonte 11, máx. 4 páginas) a partir dos CSV/figuras de saida/.
Os números das tabelas são lidos dos arquivos gerados pelas histórias anteriores (sem digitar à mão)."""
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, HRFlowable)
from comum import *

SAIDA = os.path.join(RAIZ, "saida")
os.makedirs(os.path.join(RAIZ, "relatorio"), exist_ok=True)
import sys
PDF = os.path.join(RAIZ, "relatorio", sys.argv[1] if len(sys.argv) > 1 else "relatorio.pdf")
NOME_ALUNO = "Vicente do Nascimento Seabra"

# ---------- dados ----------
b = pd.read_csv(os.path.join(SAIDA, "basico_posicao.csv"))
t1 = pd.read_csv(os.path.join(SAIDA, "tabela1_dbscan.csv"))
t2 = pd.read_csv(os.path.join(SAIDA, "tabela2_kmeans.csv"))
v = carregar_vitimas().merge(pd.read_csv(os.path.join(SAIDA, "rotulos_clusters.csv")), on="id")
k_cot = int(b.loc[b.dist_reta.idxmax(), "K"])
melhor = t2.loc[t2.score_final.idxmax()]
f = lambda x, d=3: f"{x:.{d}f}".replace(".", ",")

# figura combinada K x SSE e K x silhueta
fig, ax = plt.subplots(1, 2, figsize=(9, 2.9))
ax[0].plot(b.K, b.raiz_SSE, "o-"); ax[0].axvline(k_cot, ls="--", c="gray")
ax[0].set_title("K x raiz(SSE)"); ax[1].plot(b.K, b.silhueta, "o-"); ax[1].set_title("K x coef. de silhueta")
for a in ax:
    a.set_xlabel("K"); a.set_xticks(range(2, 13)); a.grid(alpha=.3)
ax[0].annotate(f"cotovelo K={k_cot}", (k_cot, b.loc[b.K == k_cot, "raiz_SSE"].iloc[0]), xytext=(8, 8), textcoords="offset points")
plt.tight_layout(); plt.savefig(os.path.join(SAIDA, "basico_k_combinado.png"), dpi=150); plt.close()

# ---------- estilos ----------
AZUL = colors.HexColor("#1F3A5F")
corpo = ParagraphStyle("c", fontName="Helvetica", fontSize=11, leading=15, alignment=TA_JUSTIFY, spaceAfter=6)
item = ParagraphStyle("item", parent=corpo, leftIndent=16, bulletIndent=4, spaceAfter=4)
h1 = ParagraphStyle("h1", parent=corpo, fontName="Helvetica-Bold", fontSize=13, leading=16, textColor=AZUL,
                    spaceBefore=12, spaceAfter=3, alignment=0, keepWithNext=1)
h2 = ParagraphStyle("h2", parent=corpo, fontName="Helvetica-Bold", spaceBefore=6, spaceAfter=4, alignment=0, keepWithNext=1)
leg = ParagraphStyle("leg", parent=corpo, fontName="Helvetica-Oblique", leading=13.5, alignment=0, spaceBefore=3, spaceAfter=10)
titulo = ParagraphStyle("t", parent=corpo, fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=AZUL, alignment=0, spaceAfter=2)
P = lambda s, st=corpo: Paragraph(s, st)
LI = lambda s: Paragraph(s, item, bulletText="•")


def H1(txt):
    return [P(txt, h1), HRFlowable(width="100%", thickness=0.8, color=AZUL, spaceBefore=0, spaceAfter=7)]


def tabela(dados, larguras):
    t = Table(dados, colWidths=larguras, hAlign="CENTER")
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Helvetica", 11), ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 11),
                           ("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE6F2")),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F7FA")]),
                           ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
                           ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]))
    return t


def img(path, largura):
    from PIL import Image as PI
    w, h = PI.open(path).size
    return Image(path, width=largura, height=largura * h / w)


def bloco(conteudo, legenda):
    """tabela/figura + legenda sempre na mesma página"""
    return KeepTogether([conteudo, P(legenda, leg)])


S = []
S.append(P("Tarefa 3: Clustering", titulo))
S.append(P(f"UTFPR - Curitiba - Sistemas Inteligentes - {NOME_ALUNO}", ParagraphStyle("sub", parent=corpo, alignment=0, spaceAfter=4)))
S.append(P("Cenário 75x75_410v, base (30,40), 5 socorristas, 410 vítimas do map.csv. Os valores de tri e sobr foram obtidos a partir dos "
           "sinais vitais com o CART da Tarefa 1 (tri) e o CART da Tarefa 2 (sobr).", corpo))

# ---------- 1. Básico ----------
S += H1("1. Básico: K-Means usando apenas a posição (x_rel, y_rel)")
cab = ["K"] + [str(int(k)) for k in b.K]
dados = [cab, ["SSE"] + [f(x, 1) for x in b.raiz_SSE], ["Silh."] + [f(x) for x in b.silhueta]]
S.append(bloco(tabela(dados, [1.5 * cm] + [1.4 * cm] * 11),
               "Tabela 1.1: SSE = raiz quadrada do erro quadrático (raiz da inércia); silhueta = média sobre os 410 pontos."))
S.append(bloco(img(os.path.join(SAIDA, "basico_k_combinado.png"), 15.5 * cm),
               "Figuras 1.2 e 1.3: K por SSE (esquerda) e K por coeficiente de silhueta (direita)."))
S.append(P("<b>1.4 Escolha de K.</b>", h2))
S.append(P(f"A curva K x SSE cai rapidamente até K=4 e passa a cair de forma suave a partir de K=5. Pelo método do cotovelo "
           f"(ponto de maior distância à reta que liga K=2 a K=12) obtém-se K={k_cot}, e a silhueta também é máxima em K={int(b.K[b.silhueta.idxmax()])} "
           f"({f(b.silhueta.max())}); K=4 empata quase ({f(b.silhueta[b.K == 4].iloc[0])}). Escolhe-se K={k_cot}, que coincide com o número de "
           "socorristas. Com as coordenadas padronizadas o resultado é o mesmo."))

# ---------- 2.1 ----------
S += H1("2. Estratégia de socorro")
S.append(P("2.1.1 Agrupamento", h2))
S.append(LI("<b>Critério:</b> x_rel, y_rel e sobr (sobrevivência estimada), padronizados (média 0, desvio 1) para que nenhuma característica domine a "
            "distância euclidiana. tri não entra no critério por ser quase redundante com sobr (correlação -0,96); serve para interpretar e plotar os clusters."))
S.append(LI("<b>Intuição:</b> a posição reduz o deslocamento de cada socorrista; sobr agrupa vítimas de gravidade parecida, de modo que cada cluster "
            "tem uma urgência própria, usada como prioridade."))
S.append(LI("<b>Número de clusters:</b> fixo, K=7 (melhor parametrização, seção 2.5), independente dos 5 socorristas. O mapa é conhecido; "
            "se mudar, basta repetir a escolha de K."))
S.append(Spacer(1, 6))
ag = {1: "A3", 7: "A4", 5: "A5", 2: "A1", 4: "A1", 3: "A2", 6: "A2"}
ordem = v.groupby("cluster").sobr.mean().sort_values().index.tolist()
linhas = [["Cluster", "Vítimas", "Idade<=12", "tri G/Y/R/B", "sobr méd.", "Agente"]]
for c in ordem:
    d = v[v.cluster == c]
    linhas.append([str(c), str(len(d)), str(int((d.idade <= 12).sum())), "/".join(str(int((d.tri == k).sum())) for k in range(4)), f(d.sobr.mean()), ag[c]])
S.append(bloco(tabela(linhas, [1.9 * cm, 2 * cm, 2.5 * cm, 3.4 * cm, 2.5 * cm, 2 * cm]),
               "Tabela 2.1: clusters (K=7) em ordem de prioridade (sobr média crescente) e agente responsável (A1 a A5 = socorristas 1 a 5)."))
S.append(P("2.1.2 Atribuição e coordenação", h2))
S.append(LI("<b>Restrição de idade:</b> os socorristas 1 e 2 salvam qualquer idade; 3, 4 e 5 só maiores de 12 anos. Das 410 vítimas, 106 têm até 12 anos."))
S.append(LI("<b>Prioridade:</b> clusters em ordem de sobr média crescente (1, 7, 5, 3, 2, 4, 6); dentro de cada cluster, por sobr crescente, "
            "com a distância como desempate."))
S.append(LI("<b>Socorristas 3, 4 e 5:</b> ficam com os clusters críticos 1, 7 e 5 (só classes R e B), que têm poucas crianças, e atendem os maiores de 12 anos deles."))
S.append(LI("<b>Socorristas 1 e 2:</b> ficam com dois clusters cada (1: clusters 2 e 4; 2: clusters 3 e 6), onde estão 85 das crianças. Para não inverter "
            "a prioridade, antes disso resgatam as 21 crianças dos clusters críticos (2: clusters 1 e 7; 1: cluster 5), ficando com 136 e 137 vítimas."))
S.append(LI("<b>Coordenação:</b> o socorro é <b>em paralelo</b>; cada vítima está em um só cluster, então não há disputa. Quem termina antes ajuda nos "
            "maiores de 12 anos do cluster mais atrasado."))

# ---------- 2.2 ----------
S += H1("2.2 Forma do espaço das entradas (x_rel, y_rel, sobr)")
S.append(bloco(img(os.path.join(SAIDA, "nuvem_pontos_3d.png"), 15.5 * cm),
               "Figura 2.2a: nuvem de pontos das 3 características (esquerda: originais; direita: padronizadas)."))
S.append(bloco(img(os.path.join(SAIDA, "forma_espaco.png"), 17 * cm),
               "Figura 2.2b: gráfico k-distância (padronizado), densidade espacial e distribuição de sobr."))
S.append(P("Em sobr os pontos formam quatro faixas quase horizontais, uma por classe de tri (histograma multimodal), espalhadas por todo o mapa."))
S.append(P("No plano x-y há regiões densas (até 10 vítimas em blocos de 5x5 células, concentradas em poucos blocos) e regiões esparsas (68 dos 225 blocos "
           "vazios; mediana de 2 vítimas por bloco ocupado). As vítimas tendem a se alinhar em corredores, o que é localmente não convexo. Mas não há regiões "
           "separadas por vazios: o gráfico k-distância cresce de modo contínuo, sem joelho, e portanto não há um eps que separe regiões densas de ruído."))

# ---------- 2.3 ----------
S += H1("2.3 Escolha do algoritmo")
S.append(P("Escolhe-se o <b>K-Means</b>, pelos motivos a seguir."))
S.append(LI("Sem joelho no gráfico k-distância e com densidade moderada e contínua, o DBSCAN gera muito ruído, silhueta baixa ou um cluster único "
            "(Tabela 2.4a): o score final máximo é " + f(t1.score_final.max()) + ", contra " + f(melhor.score_final) + " do K-Means."))
S.append(LI("Todas as vítimas precisam ser socorridas: o K-Means particiona os 410 pontos (cobertura 1), enquanto o DBSCAN descartaria vítimas reais como ruído."))
S.append(LI("O K-Means permite fixar o número de grupos e produz grupos de tamanho relativamente equilibrado (41 a 78 vítimas), adequados para distribuir entre socorristas."))
S.append(P("A limitação é que os filamentos espaciais não são convexos e o K-Means os corta."))

# ---------- 2.4 ----------
S += H1("2.4 Três parametrizações do K-Means")
dados = [["PAR", "K", "SSE (raiz)", "Silhueta (Sg)", "Cobertura", "Score final"]]
for _, r in t2.iterrows():
    dados.append([str(int(r.PAR)), str(int(r.K)), f(r.raiz_SSE, 2), f(r.silhueta), f(r.cobertura, 2), f(r.score_final)])
S.append(bloco(tabela(dados, [1.6 * cm, 1.6 * cm, 3 * cm, 3.4 * cm, 2.8 * cm, 2.8 * cm]),
               "Tabela 2.4: K-Means (SSE = raiz do erro quadrático; score final = Sg x cobertura; nenhum ponto removido, cobertura 1). "
               "PAR 1: K igual ao número de socorristas; PAR 2: cotovelo e máxima silhueta da varredura K=2..12 sobre as 3 características; "
               "PAR 3: K maior (referência de sobre-segmentação)."))
dados = [["PAR", "eps", "min_samples", "Clusters", "Ruído", "Cobertura", "Silh. global", "Score final"]]
for _, r in t1.iterrows():
    nd = pd.isna(r.silhueta_global)
    dados.append([str(int(r.PAR)), f(r.eps, 1), str(int(r.min_samples)), str(int(r.clusters)), str(int(r.ruido)), f(r.cobertura, 2),
                  "n/d" if nd else f(r.silhueta_global), "n/d" if nd else f(r.score_final)])
S.append(bloco(tabela(dados, [1.4 * cm, 1.6 * cm, 2.7 * cm, 2.1 * cm, 1.9 * cm, 2.4 * cm, 2.7 * cm, 2.4 * cm]),
               "Tabela 2.4a (apoio à seção 2.3): DBSCAN, silhueta sem os pontos de ruído; n/d = silhueta indefinida com apenas 1 cluster."))

# ---------- 2.5 / 2.6 ----------
S += H1("2.5 Melhor parametrização")
S.append(P(f"A melhor é o <b>PAR {int(melhor.PAR)} (K={int(melhor.K)})</b>, com a maior silhueta global ({f(melhor.silhueta)}) e, como a cobertura é 1, o maior "
           f"score final ({f(melhor.score_final)}), contra {f(t2.score_final.iloc[0])} (K=5) e {f(t2.score_final.iloc[2])} (K=10)."))
S.append(P("O SSE sempre diminui com K (o PAR 3 tem o menor SSE), por isso não serve sozinho para escolher; a silhueta penaliza a perda de "
           "coesão/separação ao aumentar K e fornece o critério de decisão."))
S += H1("2.6 Clusters no grid")
S.append(bloco(img(os.path.join(SAIDA, "clusters_tri.png"), 11.5 * cm),
               "Figura 2.6: clusters (retângulos e linhas coloridos; número no canto) e classe de tri de cada vítima (verde = G, amarelo = Y, vermelho = R, "
               "preto = B). Os clusters 1, 5 e 7 reúnem as vítimas R/B; 2, 4 e 6, as G/Y; o 3 é misto. Como sobr pesa tanto quanto a posição, os retângulos se sobrepõem no espaço."))

doc = SimpleDocTemplate(PDF, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=1.7 * cm,
                        title="Tarefa 3 - Clustering", author=NOME_ALUNO)
doc.build(S)
import pymupdf
d = pymupdf.open(PDF)
print("páginas:", len(d))
for i, p in enumerate(d):
    p.get_pixmap(dpi=70).save(os.path.join(RAIZ, "relatorio", f"prev_p{i+1}.png"))
