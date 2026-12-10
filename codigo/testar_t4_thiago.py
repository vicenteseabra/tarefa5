# -*- coding: utf-8 -*-
"""Fidelidade da T4 do Thiago dentro da T5. Uso: python testar_t4_thiago.py (~4 min)
Com as mesmas entradas da T4 dele (t4_thiago/conferencia/dados_t3: o mapa com tri e sobr preditos, os clusters e o ruído
da T3 dele), a cópia em t4_thiago/ tem de reproduzir, número por número e vítima por vítima, as 14 sequências que ele
entregou (t4_thiago/conferencia/clusters_entregues) e a mesma atribuição de sequências a socorristas. É a mesma ordem de
chamadas que o planejamento da T5 usa (planejamento.sequenciar). Falha com AssertionError se algo diferir."""
import json
import sys
import time
from pathlib import Path
from comum import CODIGO
from t4_thiago.ag import ParametrosAG
from t4_thiago.atribuicao import atribuir, estimar
from t4_thiago.parcelas import carregar_vitimas, ler_clusters_t3, montar_parcelas, problema_da_parcela
from t4_thiago.sequenciamento import sequenciar_parcela

CONFERENCIA = Path(CODIGO) / "t4_thiago" / "conferencia"

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.perf_counter()
    vitimas = carregar_vitimas(CONFERENCIA / "dados_t3" / "map_preenchido.csv")
    parcelas = {p.nome: p for p in montar_parcelas(vitimas, *ler_clusters_t3(CONFERENCIA / "dados_t3"))}
    filas = atribuir([estimar(p.nome, p.tipo, problema_da_parcela(vitimas, p)) for p in parcelas.values()])
    socorrista_entregue = {int(k): v for k, v in json.loads((CONFERENCIA / "socorrista_da_sequencia.json").read_text()).items()}
    numero = 0
    for socorrista, fila in filas.items():
        for estimativa in fila:
            numero += 1
            ids = sequenciar_parcela(vitimas, parcelas[estimativa.nome], ParametrosAG())["ids"]
            entregue = [int(l) for l in (CONFERENCIA / "clusters_entregues" / f"cluster_{numero}.txt").read_text().split()]
            assert socorrista == socorrista_entregue[numero], f"sequência {numero}: socorrista {socorrista}, entregue {socorrista_entregue[numero]}"
            assert ids == entregue, f"sequência {numero} ({estimativa.nome}) diferente da entregue"
            print(f"sequência {numero:2d}: SOC_{socorrista}, {estimativa.nome:12s} {len(ids):3d} vítimas, igual à entregue")
    assert numero == len(socorrista_entregue), f"{numero} sequências, entregues {len(socorrista_entregue)}"
    print(f"OK: as {numero} sequências e a atribuição são idênticas às da T4 do Thiago ({time.perf_counter() - t0:.0f} s)")
