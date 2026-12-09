# -*- coding: utf-8 -*-
"""Algoritmo Genético para o sequenciamento do socorro de UM socorrista.

Modelagem
 - Indivíduo: permutação das vítimas do socorrista (ordem de socorro). A rota é base -> v[p0] -> ... -> v[pn-1] -> base.
 - Aptidão (custo, a minimizar):  custo = D + lam * L
     D = distância euclidiana total da rota (sai da base e retorna a ela, sem considerar obstáculos);
     L = (1/n) * soma_k  w_k * c_k , w_k = 1 - sobr_k (urgência) e c_k = distância percorrida desde a base até a vítima k
         (latência ponderada: atrasar vítimas com menor sobr custa mais; é o critério de soma ponderada de tempos de
         conclusão da teoria de escalonamento).
 - Seleção por torneio; cruzamento de ordem (OX) com probabilidade pc; mutação com probabilidade pm por indivíduo
   (troca de duas posições ou inversão de um trecho, escolhida com 50%); elitismo.
 - Infactibilidade: toda permutação é válida (OX e mutação a preservam). A única restrição é de fase: as vítimas de
   fase 1 (crianças dos clusters críticos) devem vir antes das de fase 2; um indivíduo que viola isso é reparado
   por ordenação estável por fase (mantém a ordem relativa dentro de cada fase)."""
import numpy as np


def _custo_pop(C, w, perms, lam):
    """C: (n,2) coordenadas relativas à base (base = origem). perms: (P,n). Devolve custo, D, L por indivíduo."""
    pts = C[perms]                                                   # (P,n,2)
    seg = np.hypot(*np.diff(pts, axis=1).transpose(2, 0, 1)) if pts.shape[1] > 1 else np.zeros((len(perms), 0))
    d0 = np.hypot(pts[:, 0, 0], pts[:, 0, 1])
    cum = d0[:, None] + np.concatenate([np.zeros((len(perms), 1)), np.cumsum(seg, axis=1)], axis=1)   # c_k
    volta = np.hypot(pts[:, -1, 0], pts[:, -1, 1])
    D = cum[:, -1] + volta
    L = (w[perms] * cum).sum(axis=1) / C.shape[0]
    return D + lam * L, D, L


def avaliar_rota(C, sobr, perm, lam=1.0):
    custo, D, L = _custo_pop(C, 1.0 - sobr, np.asarray(perm)[None, :], lam)
    return float(custo[0]), float(D[0]), float(L[0])


def _reparar(perm, fase):
    return perm[np.argsort(fase[perm], kind="stable")]


def _oX(p1, p2, rng):
    n = len(p1)
    a, b = sorted(rng.choice(n + 1, 2, replace=False))
    if a == b:
        return p1.copy()
    seg = p1[a:b]
    p2r = np.roll(p2, -b)
    resto = p2r[~np.isin(p2r, seg)]
    filho = np.empty(n, dtype=p1.dtype)
    filho[a:b] = seg
    filho[b:] = resto[:n - b]
    filho[:a] = resto[n - b:]
    return filho


def _mutar(p, rng):
    p = p.copy()
    i, j = sorted(rng.choice(len(p), 2, replace=False))
    if rng.random() < 0.5:
        p[i], p[j] = p[j], p[i]                  # troca
    else:
        p[i:j + 1] = p[i:j + 1][::-1]            # inversão
    return p


def vizinho_mais_proximo(C, fase):
    """Heurística gulosa: a partir da base, vai sempre à vítima mais próxima, respeitando a ordem das fases."""
    n = len(C)
    rota, atual, livres = [], np.zeros(2), set(range(n))
    for f in sorted(set(fase.tolist())):
        grupo = {i for i in livres if fase[i] == f}
        while grupo:
            prox = min(grupo, key=lambda i: np.hypot(*(C[i] - atual)))
            rota.append(prox); grupo.remove(prox); livres.remove(prox); atual = C[prox]
    return np.array(rota)


def executar_ag(C, sobr, fase, lam=1.0, pop=100, pc=0.9, pm=0.2, geracoes=500, seed=42, elite=2, torneio=3,
                semente_gulosa=True, paciencia=150):
    rng = np.random.default_rng(seed)
    n, w = len(C), 1.0 - sobr
    P = np.array([_reparar(rng.permutation(n), fase) for _ in range(pop)])
    if semente_gulosa:
        P[0] = vizinho_mais_proximo(C, fase)
    custo, _, _ = _custo_pop(C, w, P, lam)
    hist, sem_melhora, melhor = [custo.min()], 0, custo.min()
    for g in range(geracoes):
        ordem = np.argsort(custo)
        nova = [P[i].copy() for i in ordem[:elite]]
        while len(nova) < pop:
            pais = []
            for _ in range(2):
                cand = rng.choice(pop, torneio, replace=False)
                pais.append(P[cand[np.argmin(custo[cand])]])
            filho = _oX(pais[0], pais[1], rng) if rng.random() < pc else pais[0].copy()
            if rng.random() < pm:
                filho = _mutar(filho, rng)
            nova.append(_reparar(filho, fase))
        P = np.array(nova)
        custo, _, _ = _custo_pop(C, w, P, lam)
        hist.append(custo.min())
        if custo.min() < melhor - 1e-9:
            melhor, sem_melhora = custo.min(), 0
        else:
            sem_melhora += 1
            if paciencia and sem_melhora >= paciencia:
                break
    k = int(np.argmin(custo))
    _, D, L = _custo_pop(C, w, P[k][None, :], lam)
    return {"perm": P[k], "custo": float(custo[k]), "D": float(D[0]), "L": float(L[0]), "hist": np.array(hist), "geracoes": len(hist) - 1}
