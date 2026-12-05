# -*- coding: utf-8 -*-
"""História 7: plota os clusters no grid, identificando a classe de tri de cada vítima.
Adaptado de tools/plot_2d_grid_with_clusters.py (github.com/tacla/VictimSim), mantendo a leitura dos
arquivos de ambiente e de clusters, o retângulo em volta de cada cluster e as linhas entre as vítimas
na ordem em que aparecem no arquivo. Alterações: (1) caminhos por argumento; (2) as vítimas são
desenhadas com a cor da classe de tri (G verde, Y amarelo, R vermelho, B preto) em vez de todas
vermelhas; (3) legenda; (4) salva PNG (sem esperar o fechamento da janela).
Uso: python plot_clusters_tri.py [pasta_env] [pasta_clusters] [saida.png]"""
import os, sys, random
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")   # sem janela: só gera a imagem
import pygame

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
data_folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, "saida", "plot", "env")
cluster_folder = sys.argv[2] if len(sys.argv) > 2 else os.path.join(RAIZ, "saida", "plot", "clusters")
saida_png = sys.argv[3] if len(sys.argv) > 3 else os.path.join(RAIZ, "saida", "clusters_tri.png")

WHITE, BLACK, GRAY, YEL = (255, 255, 255), (0, 0, 0), (200, 200, 200), (255, 255, 0)
# rótulo do programa (1 crítico ... 4 estável) = 4 - tri  ->  tri = 4 - rótulo
COR_TRI = {0: (0, 160, 0), 1: (255, 215, 0), 2: (230, 0, 0), 3: (0, 0, 0)}
NOME_TRI = {0: "G (tri 0)", 1: "Y (tri 1)", 2: "R (tri 2)", 3: "B (tri 3)"}

random.seed(42)
def generate_random_color():
    return random.randint(50, 205), random.randint(50, 205), random.randint(50, 205)

env = {}
with open(os.path.join(data_folder, "env_size.txt")) as f:
    for line in f:
        k, raw = line.split()
        env[k] = [int(i) for i in raw.split(",")] if k == "BASE" else (float(raw) if k == "DELAY" else int(raw))
base_c, base_r = env["BASE"]
R, C = env["GRID_HEIGHT"], env["GRID_WIDTH"]
WIDTH, HEIGHT = env["WINDOW_WIDTH"], env["WINDOW_HEIGHT"]
CELLW, CELLH = WIDTH / C, HEIGHT / R

cluster_data = {}
for nome in sorted((f for f in os.listdir(cluster_folder) if f.endswith(".txt")), key=lambda s: int(s[8:-4])):
    cl = []
    for line in open(os.path.join(cluster_folder, nome)):
        e = line.strip().split(",")
        cl.append((int(e[0]), int(e[1]), int(e[2]), float(e[3]), int(e[4])))
    cluster_data[nome] = cl

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
screen.fill(WHITE)
for r in range(R):
    for c in range(C):
        pygame.draw.rect(screen, GRAY, (c * CELLW, r * CELLH, CELLW, CELLH), 1)
pygame.draw.rect(screen, YEL, (base_c * CELLW, base_r * CELLH, CELLW, CELLH))
with open(os.path.join(data_folder, "env_walls.txt")) as f:
    for line in f:
        c, r = map(int, line.strip().split(","))
        pygame.draw.rect(screen, (90, 90, 90), (c * CELLW, r * CELLH, CELLW, CELLH))

font = pygame.font.SysFont("Arial", 14, bold=True)
tot_tri = [0] * 4
for nome, cluster in cluster_data.items():
    cor = generate_random_color()
    cs = [c + base_c for _, c, _, _, _ in cluster]; rs = [r + base_r for _, _, r, _, _ in cluster]
    pygame.draw.rect(screen, cor, (min(cs) * CELLW, min(rs) * CELLH, (max(cs) - min(cs) + 1) * CELLW, (max(rs) - min(rs) + 1) * CELLH), 3)
    for i in range(len(cluster) - 1):
        pygame.draw.line(screen, cor, ((cluster[i][1] + base_c) * CELLW + CELLW / 2, (cluster[i][2] + base_r) * CELLH + CELLH / 2),
                         ((cluster[i + 1][1] + base_c) * CELLW + CELLW / 2, (cluster[i + 1][2] + base_r) * CELLH + CELLH / 2), 1)
    cont = [0] * 4
    for _, c, r, _, l in cluster:
        tri = 4 - l; cont[tri] += 1; tot_tri[tri] += 1
        centro = ((c + base_c) * CELLW + CELLW / 2, (r + base_r) * CELLH + CELLH / 2)
        pygame.draw.circle(screen, WHITE, centro, 0.55 * min(CELLW, CELLH))
        pygame.draw.circle(screen, COR_TRI[tri], centro, 0.42 * min(CELLW, CELLH))
    print(f"{nome}: {len(cluster)} vítimas | G={cont[0]} Y={cont[1]} R={cont[2]} B={cont[3]}")
    # número do cluster no canto do retângulo
    screen.blit(font.render(nome[8:-4], True, cor), (min(cs) * CELLW + 4, min(rs) * CELLH + 2))

# legenda
x0, y0 = 6, HEIGHT - 6 - 20 * 4
pygame.draw.rect(screen, WHITE, (x0 - 4, y0 - 4, 130, 88)); pygame.draw.rect(screen, BLACK, (x0 - 4, y0 - 4, 130, 88), 1)
for k in range(4):
    pygame.draw.circle(screen, COR_TRI[k], (x0 + 8, y0 + 8 + 20 * k), 7)
    screen.blit(font.render(NOME_TRI[k], True, BLACK), (x0 + 22, y0 + 1 + 20 * k))
pygame.image.save(screen, saida_png)
print("total por tri: G=%d Y=%d R=%d B=%d" % tuple(tot_tri), "->", saida_png)
