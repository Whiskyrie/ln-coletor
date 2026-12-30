#!/usr/bin/env python3
"""Intervalos de confianca (bootstrap, 1.000 reamostragens, 95%) da mediana e do P99 da latencia
por configuracao, sobre os 3.000 pagamentos agrupados das tres sessoes. Assume pagamentos independentes.
Uso: ic_bootstrap.py <caminho/para/sessoes/pagamentos.csv>   (dados do repositorio ln-coletor)"""
import csv, random, sys
from collections import defaultdict
random.seed(7)
def pct(a, p):
    a = sorted(a); i = (len(a) - 1) * p; lo = int(i); hi = min(lo + 1, len(a) - 1)
    return a[lo] + (a[hi] - a[lo]) * (i - lo)
g = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    g[r["sessao"].rsplit("-", 1)[0]].append(float(r["latencia_ms"]))
for k, a in g.items():
    med, p99 = [], []
    for _ in range(1000):
        b = random.choices(a, k=len(a)); med.append(pct(b, .5)); p99.append(pct(b, .99))
    med.sort(); p99.sort()
    print(k, len(a), "mediana %.0f [%.0f, %.0f]" % (pct(a, .5), med[25], med[974]),
          "P99 %.0f [%.0f, %.0f]" % (pct(a, .99), p99[25], p99[974]))
