#!/usr/bin/env python3
"""Gera figs/latency-sessions.pdf e figs/probes-latency.pdf (requer matplotlib).
Uso: scripts/figuras.py dados-experimento-2026-10-24"""
import csv, os, sys, datetime as dt
from collections import defaultdict
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates as md
D = sys.argv[1]; os.makedirs("figs", exist_ok=True); ROXO = "#5b3a8c"
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 8, "axes.linewidth": .5,
                     "xtick.major.width": .5, "ytick.major.width": .5, "pdf.fonttype": 42})
g = defaultdict(list)
for r in csv.DictReader(open(f"{D}/sessoes/pagamentos.csv")): g[r["sessao"]].append(float(r["latencia_ms"]))
cfg = [("1salto-sinc", "1 hop, sequential", "#ffffff"), ("1salto-conc", "1 hop, concurrent", "#cfc3e2"),
       ("2saltos-sinc", "2 hops, sequential", "#d9d9d9"), ("2saltos-conc", "2 hops, concurrent", "#8f78b8")]
fig, ax = plt.subplots(figsize=(5.6, 2.6)); h = []
for i, (k, n, c) in enumerate(cfg):
    dados = [g[f"{k}-{j}"] for j in (1, 2, 3)]; assert all(len(d) == 1000 for d in dados)
    b = ax.boxplot(dados, positions=[4*i+j for j in range(3)], widths=.65, whis=(1, 99), showfliers=False, patch_artist=True,
                   medianprops=dict(color="black", lw=1), boxprops=dict(facecolor=c, lw=.6), whiskerprops=dict(lw=.6), capprops=dict(lw=.6))
    h.append(b["boxes"][0])
ax.set_xticks([4*i+j for i in range(4) for j in range(3)], ["1", "2", "3"]*4); ax.set_xlabel("Session (repetition)")
ax.set_ylabel("Latency (ms)"); ax.set_ylim(0); ax.grid(axis="y", color=".8", lw=.25); ax.set_axisbelow(True)
ax.legend(h, [c[1] for c in cfg], fontsize=7, frameon=False, loc="upper left"); fig.tight_layout(); fig.savefig("figs/latency-sessions.pdf")
P = list(csv.DictReader(open(f"{D}/sondagens/sondagens.csv"))); assert len(P) == 10080
fuso = dt.timezone(dt.timedelta(hours=-3)); t = lambda ns: dt.datetime.fromtimestamp(int(ns) / 1e9, fuso)
fig, ax = plt.subplots(figsize=(5.6, 2.5))
sem = [t(r["unix_ns"]) for r in csv.DictReader(open(f"{D}/sondagens/saude.csv")) if r["canais_ativos"] == "0"]
print("amostras sem canal ativo:", [str(x)[:16] for x in sem])
for x in sem: ax.axvspan(x - dt.timedelta(minutes=12), x + dt.timedelta(minutes=12), color=".75", lw=0)
ax.scatter([t(r["inicio_unix_ns"]) for r in P], [float(r["latencia_ms"]) / 1000 for r in P], s=[14 if float(r["latencia_ms"]) > 6000 else 2 for r in P], color=ROXO, lw=0, zorder=3, rasterized=True)
for y, n in ((6, "6 s"), (10, "10 s")): ax.axhline(y, color="black", lw=.6, ls="--"); ax.text(t(P[-1]["inicio_unix_ns"]), y*1.05, n, ha="right", va="bottom", fontsize=7)
ax.set_yscale("log"); ax.set_ylabel("Latency (s)"); ax.set_xlabel("Day of October 2026 (UTC-3)")
ax.xaxis.set_major_locator(md.DayLocator(tz=fuso)); ax.xaxis.set_major_formatter(md.DateFormatter("%d", tz=fuso))
ax.grid(axis="y", color=".8", lw=.25); ax.set_axisbelow(True); fig.tight_layout(); fig.savefig("figs/probes-latency.pdf", dpi=600)
