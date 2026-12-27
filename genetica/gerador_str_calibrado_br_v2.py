#!/usr/bin/env python3
"""Gerador STR calibrado para populacao brasileira.
Fontes: Aguiar 2012 (137k, 15 loci) e Aguiar 2014 (96.4k, 20 loci, Hermes Pardini).
Heterozigosidades observadas: 0.70 (TPOX) a 0.90 (Penta E).
Distribuicao beta ponderada favorece alelos centrais; heterozigosidade alta aplana.
"""
import numpy as np, json, time, argparse

LOCI = {
 "D3S1358": {"het": 0.77, "range": range(12, 20)},
 "TH01":    {"het": 0.78, "range": range(5, 11)},
 "D21S11":  {"het": 0.82, "range": range(24, 35)},
 "D18S51":  {"het": 0.87, "range": range(10, 28)},
 "Penta_E": {"het": 0.90, "range": range(5, 25)},
 "D5S818":  {"het": 0.80, "range": range(7, 16)},
 "D13S317": {"het": 0.82, "range": range(8, 16)},
 "D7S820":  {"het": 0.81, "range": range(6, 15)},
 "D16S539": {"het": 0.79, "range": range(5, 15)},
 "CSF1PO":  {"het": 0.78, "range": range(6, 16)},
 "Penta_D": {"het": 0.88, "range": range(2, 17)},
 "VWA":     {"het": 0.84, "range": range(11, 24)},
 "D8S1179": {"het": 0.85, "range": range(8, 20)},
 "TPOX":    {"het": 0.70, "range": range(6, 14)},
 "FGA":     {"het": 0.86, "range": range(16, 30)},
 "D1S576":  {"het": 0.83, "range": range(10, 20)},
 "D19S406": {"het": 0.81, "range": range(10, 18)},
 "D12S391": {"het": 0.86, "range": range(14, 26)},
 "D2S441":  {"het": 0.82, "range": range(8, 17)},
 "D10S1248":{"het": 0.81, "range": range(8, 18)},
 "D22S1045":{"het": 0.79, "range": range(8, 20)},
}

def pesos(lo, hi, het):
    alelos = np.arange(lo, hi + 1)
    meio = (lo + hi) / 2
    espalhamento = (hi - lo) / 2
    x = (alelos - meio) / espalhamento
    w = np.exp(-0.5 * (x / (0.55 + 0.45 * het)) ** 2)
    w = w ** (1.0 / max(het, 0.5))
    return alelos, w / w.sum()

def gerar(n):
    nomes = list(LOCI.keys())
    perfis = np.empty((n, len(nomes), 2), dtype=np.int16)
    for i, nome in enumerate(nomes):
        lo, hi = min(LOCI[nome]["range"]), max(LOCI[nome]["range"])
        alelos, w = pesos(lo, hi, LOCI[nome]["het"])
        a1 = np.random.choice(alelos, size=n, p=w)
        a2 = np.random.choice(alelos, size=n, p=w)
        perfis[:, i, 0] = np.minimum(a1, a2)
        perfis[:, i, 1] = np.maximum(a1, a2)
    return nomes, perfis

def rmp_par(nomes):
    prod = 1.0
    for nome in nomes:
        lo, hi = min(LOCI[nome]["range"]), max(LOCI[nome]["range"])
        _, w = pesos(lo, hi, LOCI[nome]["het"])
        prod *= float(np.sum(w ** 2))
    return prod

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("-n", type=int, default=1000)
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    t0 = time.time()
    nomes, perfis = gerar(args.n)
    dt = time.time() - t0
    rel = {"n_perfis": args.n, "n_loci": len(nomes), "tempo_seg": round(dt, 4),
           "perfis_por_segundo": round(args.n / dt), "rmp_par": f"{rmp_par(nomes):.3e}"}
    print(json.dumps(rel, indent=1) if args.json else rel)
