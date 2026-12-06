"""Gráficos da caracterização inicial (base: anime-offline-database, recorte MAL).

Requer data/aod/ gerado por rede_preliminar_aod.py e data/aod/tv_posicoes.csv,
data/aod/duracao.csv (gerados na análise preliminar). Saída: figuras/*.png
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from matplotlib import font_manager

for f in font_manager.findSystemFonts():
    if "Inter" in os.path.basename(f):
        font_manager.fontManager.addfont(f)

BG = "#F5F2EA"
INK = "#16182B"
INK2 = "#55586B"
GRID = "#DDD8CC"
AZUL, LARANJA, AQUA, AMARELO, MAGENTA = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"
plt.rcParams.update({
    "font.family": "Inter", "font.size": 15, "text.color": INK,
    "axes.facecolor": BG, "figure.facecolor": BG, "axes.edgecolor": INK2,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "savefig.dpi": 200,
})
from matplotlib.ticker import FuncFormatter
VIRG = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))
OUT = "figuras"
os.makedirs(OUT, exist_ok=True)

nos = pd.read_csv("data/aod/nos.csv").merge(pd.read_csv("data/aod/duracao.csv"), on="mal_id")
arestas = pd.read_csv("data/aod/arestas.csv")
tv = pd.read_csv("data/aod/tv_posicoes.csv")
G = nx.Graph()
G.add_nodes_from(nos.mal_id)
G.add_edges_from(arestas.values)


def salvar(fig, nome):
    fig.savefig(f"{OUT}/{nome}.png", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# 1. Entradas por ano e tipo
fig, ax = plt.subplots(figsize=(9.6, 5.4))
d = nos[(nos.ano >= 1970) & (nos.ano <= 2025)]
tipos = [("TV", "TV", AZUL), ("SPECIAL", "Especial", LARANJA), ("ONA", "ONA (web)", AQUA),
         ("MOVIE", "Filme", AMARELO), ("OVA", "OVA", MAGENTA)]
desloc = {"TV": 9, "ONA": -9}
for cod, rot, cor in tipos:
    s = d[d.tipo == cod].groupby("ano").size().reindex(range(1970, 2026), fill_value=0)
    ax.plot(s.index, s.values, color=cor, lw=2.2)
    ax.annotate(rot, (2025, s.values[-1]), xytext=(8, desloc.get(cod, 0)), textcoords="offset points",
                va="center", color=INK, fontsize=14, fontweight="semibold")
ax.set_xlim(1970, 2025)
ax.set_ylim(0)
ax.set_ylabel("entradas lançadas no ano")
ax.grid(axis="x", visible=False)
salvar(fig, "entradas_por_ano")

# 2. Distribuição do tamanho das franquias (CCDF)
keep = set(nos[(nos.tipo == "TV") & (nos.dur_min >= 15)].mal_id)
Gtv = G.subgraph(keep)
fig, ax = plt.subplots(figsize=(7.4, 5.4))
for grafo, rot, cor in [(G, "grafo completo", AZUL), (Gtv, "só séries de TV", LARANJA)]:
    tam = np.array(sorted(len(c) for c in nx.connected_components(grafo)))
    x = np.unique(tam)
    y = [(tam >= v).mean() for v in x]
    ax.loglog(x, y, color=cor, lw=2.2, marker="o", ms=4)
    ax.text(*({"grafo completo": (110, 1.1e-3), "só séries de TV": (4.5, 1.6e-4)}[rot]), rot,
            color=INK, fontsize=14, fontweight="semibold")
ax.set_xlabel("tamanho da franquia (nº de entradas)")
ax.set_ylabel("P(tamanho ≥ x)")
salvar(fig, "tamanho_franquias")

# 3. Distribuição de grau
fig, ax = plt.subplots(figsize=(7.4, 5.4))
graus = np.array([g for _, g in G.degree()])
v, c = np.unique(graus[graus > 0], return_counts=True)
ax.loglog(v, c, "o", color=AZUL, ms=6)
ax.set_xlabel("grau (nº de entradas relacionadas)")
ax.set_ylabel("nº de animes")
ax.annotate("Holo no Graffiti\n(grau 272)", (272, 1), xytext=(0, 70), textcoords="offset points",
            ha="center", fontsize=13, color=INK, arrowprops=dict(arrowstyle="-", color=INK2))
salvar(fig, "grau")

# 4. Maiores componentes do grafo completo
comps = sorted(nx.connected_components(G), key=len, reverse=True)[:10]
tit = nos.set_index("mal_id").titulo.to_dict()
nomes = ["One Piece, Gundam, Doraemon… (crossovers)", "Detetive Conan + Lupin III + Precure",
         "Pokémon", "BanG Dream! + Arknights + outros", "Gegege no Kitarou + CoroCoro",
         "Anpanman", "Love Live!", "The iDOLM@STER", "Fate", None]
labels, vals = [], []
for i, comp in enumerate(comps):
    hub = max(G.subgraph(comp).degree(), key=lambda x: x[1])[0]
    labels.append(nomes[i] or tit[hub])
    vals.append(len(comp))
fig, ax = plt.subplots(figsize=(9.6, 5.4))
cores = [LARANJA] + [AZUL] * 9
ax.barh(range(10)[::-1], vals, color=cores, height=0.72)
ax.set_yticks(range(10)[::-1], labels, fontsize=13)
for i, v in enumerate(vals):
    ax.text(v + 15, 9 - i, f"{v:,}".replace(",", "."), va="center", fontsize=13, color=INK)
ax.set_xlabel("nº de entradas no componente")
ax.grid(axis="y", visible=False)
ax.set_xlim(0, max(vals) * 1.12)
salvar(fig, "maiores_componentes")

# 5. Score médio por posição na franquia (séries de TV)
s = tv.dropna(subset=["score"]).copy()
s["grupo"] = np.where((s.pos == 1) & (s.n_fr == 1), "1ª\nisolada",
             np.where(s.pos == 1, "1ª\nteve sequência",
             np.where(s.pos >= 5, "5ª ou\nmais", s.pos.astype(int).astype(str) + "ª")))
ordem = ["1ª\nisolada", "1ª\nteve sequência", "2ª", "3ª", "4ª", "5ª ou\nmais"]
agg = s.groupby("grupo").score.agg(["mean", "std", "count"]).reindex(ordem)
agg["ci"] = 1.96 * agg["std"] / np.sqrt(agg["count"])
fig, ax = plt.subplots(figsize=(9.6, 5.4))
x = np.arange(len(ordem))
cores = [INK2, LARANJA, AZUL, AZUL, AZUL, AZUL]
ax.errorbar(x, agg["mean"], yerr=agg["ci"], fmt="none", ecolor=INK2, capsize=5, lw=1.5)
ax.scatter(x, agg["mean"], s=110, c=cores, zorder=3, edgecolors=BG, linewidths=2)
for i, (m, n) in enumerate(zip(agg["mean"], agg["count"])):
    ax.text(i + 0.12, m, f"{m:.2f}".replace(".", ","), va="center", fontsize=14,
            fontweight="semibold")
    ax.text(i, 6.52, f"n = {n:,}".replace(",", "."), ha="center", fontsize=12, color=INK2)
ax.set_xticks(x, ordem, fontsize=13)
ax.set_ylim(6.45, 7.25)
ax.set_xlim(-0.5, 5.6)
ax.yaxis.set_major_formatter(VIRG)
ax.set_ylabel("score médio (escala 1–10)")
ax.set_xlabel("posição da série de TV na franquia (ordem de estreia)")
ax.grid(axis="x", visible=False)
salvar(fig, "score_por_posicao")

# 6. Diferença pareada: sequência menos a própria 1ª temporada
p = tv[tv.pos > 1].dropna(subset=["d"]).copy()
p["grupo"] = np.where(p.pos >= 5, "5ª ou mais", p.pos.astype(int).astype(str) + "ª")
ordem2 = ["2ª", "3ª", "4ª", "5ª ou mais"]
agg2 = p.groupby("grupo").d.agg(["mean", "std", "count"]).reindex(ordem2)
agg2["ci"] = 1.96 * agg2["std"] / np.sqrt(agg2["count"])
fig, ax = plt.subplots(figsize=(7.4, 5.4))
x = np.arange(4)
ax.axhline(0, color=INK, lw=1.2)
ax.axhspan(-0.0, 0.26, xmin=0, xmax=0, alpha=0)
ax.axhline(0.26, color=LARANJA, lw=1.6, ls="--")
ax.text(3.7, 0.27, "diferença ingênua\n(7,04 − 6,78 = +0,26)", ha="right", va="bottom",
        fontsize=12, color=INK)
ax.errorbar(x, agg2["mean"], yerr=agg2["ci"], fmt="o", color=AZUL, ecolor=INK2,
            capsize=5, ms=10, lw=1.5)
for i, (m, n) in enumerate(zip(agg2["mean"], agg2["count"])):
    sinal = "+" if m >= 0 else "−"
    ax.text(i + 0.12, m, f"{sinal}{abs(m):.2f}".replace(".", ","), va="center",
            fontsize=14, fontweight="semibold")
    ax.text(i, -0.27, f"n = {n}", ha="center", fontsize=12, color=INK2)
ax.set_xticks(x, ordem2, fontsize=13)
ax.set_ylim(-0.3, 0.42)
ax.set_xlim(-0.5, 3.75)
ax.yaxis.set_major_formatter(VIRG)
ax.set_ylabel("score da sequência − score da 1ª temporada")
ax.grid(axis="x", visible=False)
salvar(fig, "diferenca_pareada")

# 7. Chance de ganhar sequência por score da 1ª temporada
f = tv[(tv.pos == 1) & (tv.ano >= 2000) & (tv.ano <= 2021) & (tv.status == "FINISHED")]
f = f.dropna(subset=["score"]).copy()
bins = [0, 6, 6.5, 7, 7.5, 8, 10]
lab = ["< 6", "6–6,5", "6,5–7", "7–7,5", "7,5–8", "≥ 8"]
f["faixa"] = pd.cut(f.score, bins=bins, labels=lab, right=False)
sv = f.groupby("faixa", observed=False).apply(lambda g: pd.Series(
    {"p": (g.n_fr > 1).mean(), "n": len(g)}), include_groups=False)
fig, ax = plt.subplots(figsize=(7.4, 5.4))
ax.bar(range(6), sv.p * 100, color=AZUL, width=0.68)
for i, (pp, n) in enumerate(zip(sv.p, sv.n)):
    ax.text(i, pp * 100 + 1.2, f"{pp * 100:.0f}%", ha="center", fontsize=14,
            fontweight="semibold")
ax.set_xticks(range(6), [f"{l}\nn = {int(n)}" for l, n in zip(lab, sv.n)], fontsize=13)
ax.set_ylim(0, 52)
ax.set_xlabel("score da 1ª temporada")
ax.set_ylabel("% que ganhou outra série de TV")
ax.grid(axis="x", visible=False)
salvar(fig, "chance_sequencia")
print("sobrevivência n =", len(f))

# 8. Exemplo de rede: o componente colado por Isekai Quartet
alvo = nos[nos.titulo == "Isekai Quartet"].franquia_id.iloc[0]
H = G.subgraph(nos[nos.franquia_id == alvo].mal_id).copy()
ponte = {m for m in H if "Isekai Quartet" in tit[m]}
pos = nx.spring_layout(H, seed=7, k=0.35, iterations=300)
fig, ax = plt.subplots(figsize=(9.6, 6.4))
ax.set_axis_off()
nx.draw_networkx_edges(H, pos, ax=ax, edge_color="#B9B3A5", width=1.0)
outros = [m for m in H if m not in ponte]
nx.draw_networkx_nodes(H, pos, nodelist=outros, node_color=AZUL, node_size=70, ax=ax,
                       edgecolors=BG, linewidths=1)
nx.draw_networkx_nodes(H, pos, nodelist=list(ponte), node_color=LARANJA, node_size=220,
                       ax=ax, edgecolors=BG, linewidths=1.5)
grupos = {"Overlord": "Overlord", "Re:Zero": "Re:Zero", "Re:Petit": "Re:Zero",
          "Youjo Senki": "Youjo Senki", "Kono Subarashii": "Konosuba",
          "Tate no Yuusha": "Shield Hero", "Shinchou Yuusha": "Shinchou Yuusha"}
cent = {}
for m in outros:
    for k, g in grupos.items():
        if tit[m].startswith(k):
            cent.setdefault(g, []).append(pos[m])
for g, pts in cent.items():
    cx, cy = np.mean(pts, axis=0)
    ax.text(cx, cy + 0.09, g, ha="center", fontsize=15, fontweight="bold", color=INK,
            bbox=dict(boxstyle="round,pad=0.25", fc=BG, ec="none", alpha=0.85))
salvar(fig, "exemplo_isekai_quartet")
print("isekai quartet comp:", H.number_of_nodes(), H.number_of_edges(), len(ponte))
