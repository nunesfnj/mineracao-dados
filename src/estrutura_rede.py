"""Etapa 4 (Parte 2 do trabalho): estrutura da rede de franquias.

Para quatro grafos:
    amplo, estrito            (definições de franquia, ver config.py)
    amplo_tv, estrito_tv      (subgrafo induzido pelas séries de TV do recorte)
cada um em duas versões: "inteira" (com isolados) e "sem isolados".

Calcula: grau e lei de potência, componentes, modularidade, clusterização,
distâncias, centralidade, assortatividade e comparação com modelos nulos.

Saídas: data/analysis/estrutura_rede.{md,json}, vários .csv, figuras/*.png e
um GEXF para o Gephi sem o valor -1 enganoso (numéricos ausentes são omitidos).

Uso (a partir da raiz do repositório):
    python src/estrutura_rede.py
"""
import json
import os
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
import powerlaw
from matplotlib.ticker import FuncFormatter

import config as cfg
import recortes as rc

warnings.filterwarnings("ignore")
RNG_SEED = cfg.SEMENTE
N_REPLICAS_NULOS = 10      # réplicas por modelo nulo
LIMITE_EXATO = 600         # componentes maiores que isso: distância por amostra
N_FONTES_AMOSTRA = 150     # fontes de BFS na amostragem

COLUNAS_NO = ["titulo", "tipo", "fonte", "estudio_principal", "score", "ano", "members",
              "franquia_id"]
linhas_md = []
RES = {}


# ----------------------------------------------------------------- utilidades
def md(t=""):
    linhas_md.append(t)


def fm(x):
    return f"{int(x):,}".replace(",", ".")


def ff(x, casas=3):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "–"
    return f"{x:.{casas}f}".replace(".", ",")


def pct(a, b):
    return f"{100 * a / b:.1f}%".replace(".", ",") if b else "–"


def tabela(df):
    cab = [str(c) for c in df.columns]
    md("| " + " | ".join(cab) + " |")
    md("|" + "|".join("---" for _ in cab) + "|")
    for _, r in df.iterrows():
        md("| " + " | ".join(str(v).replace("|", "/") for v in r) + " |")
    md()


def fmt_eixo(ax, eixo="y"):
    f = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
    (ax.yaxis if eixo == "y" else ax.xaxis).set_major_formatter(f)


# -------------------------------------------------------------- construção
def construir(versao):
    nos = rc.carregar_nos(versao)
    nos["estudio_principal"] = nos.estudios.str.split("|").str[0]
    ar = pd.read_csv(f"{cfg.VERSOES[versao]}/arestas_franquia.csv")
    G = nx.Graph()
    G.add_nodes_from(nos.mal_id)
    G.add_edges_from(zip(ar.no_a, ar.no_b))
    attrs = nos.set_index("mal_id")
    for col in COLUNAS_NO:
        nx.set_node_attributes(G, attrs[col].to_dict(), col)
    tv_ids = set(rc.marcar_series_tv(nos.drop(columns="estudio_principal")).mal_id)
    return G, G.subgraph(tv_ids).copy(), nos


def sem_isolados(G):
    return G.subgraph([n for n, d in G.degree() if d > 0]).copy()


# ------------------------------------------------------------------ métricas
def distancias_gigante(G, rng):
    """(caminho médio, diâmetro, método) da maior componente.
    Exato se a componente tem até LIMITE_EXATO nós; senão estimado por amostra
    de fontes (o diâmetro amostrado é um limite inferior)."""
    if G.number_of_edges() == 0:
        return np.nan, np.nan, "–"
    gig = G.subgraph(max(nx.connected_components(G), key=len))
    if len(gig) <= LIMITE_EXATO:
        return nx.average_shortest_path_length(gig), nx.diameter(gig), "exato"
    nodes = list(gig)
    fontes = rng.choice(len(nodes), size=min(N_FONTES_AMOSTRA, len(nodes)), replace=False)
    tot = cnt = ecc = 0
    for i in fontes:
        d = nx.single_source_shortest_path_length(gig, nodes[i])
        v = [x for x in d.values() if x > 0]
        tot += sum(v)
        cnt += len(v)
        ecc = max(ecc, max(v, default=0))
    return tot / cnt, ecc, "amostra"


def metricas(G, rng):
    n, m = G.number_of_nodes(), G.number_of_edges()
    graus = np.array([d for _, d in G.degree()])
    comps = sorted(nx.connected_components(G), key=len, reverse=True)
    apl, diam, metodo = distancias_gigante(G, rng)
    tri = sum(nx.triangles(G).values()) / 3
    try:
        ass = nx.degree_assortativity_coefficient(G) if m > 0 else np.nan
    except Exception:
        ass = np.nan
    return {
        "nos": n, "arestas": m, "grau_medio": 2 * m / n if n else np.nan,
        "grau_max": int(graus.max()) if n else 0,
        "componentes": len(comps), "isolados": int((graus == 0).sum()),
        "maior_componente": len(comps[0]) if comps else 0,
        "fracao_maior": len(comps[0]) / n if n else np.nan,
        "clusterizacao_media": nx.average_clustering(G) if n else np.nan,
        "transitividade": nx.transitivity(G) if m else np.nan,
        "triangulos": int(round(tri)),
        "assortatividade_grau": ass,
        "caminho_medio_maior": apl, "diametro_maior": diam, "metodo_distancia": metodo,
    }


def distancias_por_componente(G):
    """Diâmetro e caminho médio de cada componente com 2+ nós (exato)."""
    linhas = []
    for c in nx.connected_components(G):
        if len(c) < 2:
            continue
        H = G.subgraph(c)
        linhas.append({"tamanho": len(c), "diametro": nx.diameter(H),
                       "caminho_medio": nx.average_shortest_path_length(H)})
    return pd.DataFrame(linhas)


def modularidade(G):
    """Q da partição 'componentes' e Louvain nas componentes com 10+ nós."""
    comps = [set(c) for c in nx.connected_components(G)]
    q_comp = nx.community.modularity(G, comps) if G.number_of_edges() else np.nan
    grandes = [c for c in comps if len(c) >= 10]
    if not grandes:
        return {"Q_componentes": q_comp, "n_comp_10mais": 0, "Q_louvain": np.nan,
                "n_comunidades": 0, "nos_nas_grandes": 0}
    H = G.subgraph(set().union(*grandes))
    com = nx.community.louvain_communities(H, seed=RNG_SEED)
    return {"Q_componentes": q_comp, "n_comp_10mais": len(grandes),
            "Q_louvain": nx.community.modularity(H, com), "n_comunidades": len(com),
            "nos_nas_grandes": H.number_of_nodes()}


def louvain_por_componente(G, n_comps=5):
    """Louvain dentro de cada uma das maiores componentes: Q e nº de comunidades."""
    linhas = []
    for rank, c in enumerate(sorted(nx.connected_components(G), key=len, reverse=True)[:n_comps], 1):
        H = G.subgraph(c)
        com = nx.community.louvain_communities(H, seed=RNG_SEED)
        linhas.append({"componente": rank, "tamanho": len(c), "arestas": H.number_of_edges(),
                       "comunidades": len(com), "Q": nx.community.modularity(H, com)})
    return pd.DataFrame(linhas)


def estrutura_local(G):
    """Quão 'árvore' é a rede e onde estão os triângulos."""
    comps = [c for c in nx.connected_components(G) if len(c) >= 2]
    arvores = sum(1 for c in comps if G.subgraph(c).number_of_edges() == len(c) - 1)
    tri = nx.triangles(G)
    return {"comps_2mais": len(comps), "arvores": arvores,
            "nos_em_triangulo": sum(1 for v in tri.values() if v > 0),
            "maior_clique": max((len(q) for q in nx.find_cliques(G)), default=0)}


def ajuste_lei_de_potencia(G):
    """Ajuste de lei de potência discreta ao grau (k >= 1), com testes de razão
    de verossimilhança contra log-normal, exponencial e potência truncada."""
    graus = np.array([d for _, d in G.degree() if d > 0])
    if len(graus) < 50 or graus.max() == graus.min():
        return None
    fit = powerlaw.Fit(graus, discrete=True, verbose=False)
    out = {"n_k_positivo": len(graus), "alpha": fit.power_law.alpha,
           "xmin": float(fit.power_law.xmin), "n_cauda": int((graus >= fit.power_law.xmin).sum()),
           "D_ks": fit.power_law.D}
    for alt in ["lognormal", "exponential", "truncated_power_law"]:
        try:
            R, p = fit.distribution_compare("power_law", alt)
        except Exception:
            R, p = np.nan, np.nan
        out[f"R_{alt}"], out[f"p_{alt}"] = R, p
    return out


def frase_ajuste(a):
    """Interpretação cautelosa do teste de razão de verossimilhança."""
    if a is None:
        return "sem dados suficientes para o ajuste."
    partes = []
    nomes = {"lognormal": "log-normal", "exponential": "exponencial",
             "truncated_power_law": "potência truncada"}
    for alt, nome in nomes.items():
        R, p = a[f"R_{alt}"], a[f"p_{alt}"]
        if np.isnan(R) or np.isnan(p):
            partes.append(f"{nome}: indisponível")
        elif p >= 0.1:
            partes.append(f"{nome}: inconclusivo (R={ff(R, 2)}, p={ff(p, 2)})")
        elif R > 0:
            partes.append(f"{nome}: favorece a potência pura (R={ff(R, 2)}, p={ff(p, 3)})")
        else:
            partes.append(f"{nome}: favorece a alternativa (R={ff(R, 2)}, p={ff(p, 3)})")
    return "; ".join(partes) + "."


# ------------------------------------------------------------ centralidade
def centralidades(G, n_comps=5):
    """Grau, intermediação, proximidade e PageRank nas maiores componentes."""
    comps = sorted(nx.connected_components(G), key=len, reverse=True)[:n_comps]
    linhas = []
    for rank, c in enumerate(comps, 1):
        H = G.subgraph(c)
        medidas = {
            "grau": dict(H.degree()),
            "intermediacao": nx.betweenness_centrality(H),
            "proximidade": nx.closeness_centrality(H),
            "pagerank": nx.pagerank(H),
        }
        fid = next(iter(H.nodes(data=True)))[1]["franquia_id"]
        for medida, vals in medidas.items():
            top = sorted(vals.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
            for pos, (no, v) in enumerate(top, 1):
                d = G.nodes[no]
                linhas.append({"componente": rank, "franquia_id": fid, "tamanho": len(c),
                               "medida": medida, "posicao": pos, "mal_id": no,
                               "titulo": d["titulo"], "tipo": d["tipo"], "valor": v})
    return pd.DataFrame(linhas)


# ------------------------------------------------------------ assortatividade
def assortatividade(G):
    """Por grau, atributos categóricos e atributos numéricos. Devolve também o
    N usado (nós com dado válido e que têm aresta entre nós válidos)."""
    linhas = []

    def registra(nome, valor, H):
        usados = sum(1 for _, d in H.degree() if d > 0)
        linhas.append({"atributo": nome, "coeficiente": valor, "nos_com_dado": H.number_of_nodes(),
                       "nos_em_arestas": usados, "arestas": H.number_of_edges()})

    try:
        registra("grau", nx.degree_assortativity_coefficient(G), G)
    except Exception:
        registra("grau", np.nan, G)
    for attr in ["tipo", "fonte", "estudio_principal"]:
        H = G.subgraph([n for n, d in G.nodes(data=True) if pd.notna(d.get(attr))])
        try:
            v = nx.attribute_assortativity_coefficient(H, attr) if H.number_of_edges() else np.nan
        except Exception:
            v = np.nan
        registra(attr, v, H)
    for attr, valido in [("score", lambda x: pd.notna(x)), ("ano", lambda x: pd.notna(x)),
                         ("members", lambda x: pd.notna(x) and x > 0)]:
        H = G.subgraph([n for n, d in G.nodes(data=True) if valido(d.get(attr))])
        try:
            v = nx.numeric_assortativity_coefficient(H, attr) if H.number_of_edges() else np.nan
        except Exception:
            v = np.nan
        registra(attr, v, H)
    return pd.DataFrame(linhas)


# --------------------------------------------------------------- modelos nulos
def gerar_nulo(G, modelo, semente):
    n, m = G.number_of_nodes(), G.number_of_edges()
    if modelo == "Erdős–Rényi G(n,m)":
        return nx.gnm_random_graph(n, m, seed=semente)
    if modelo == "Configuração (mesmos graus)":
        seq = [d for _, d in G.degree()]
        H = nx.Graph(nx.configuration_model(seq, seed=semente))
        H.remove_edges_from(nx.selfloop_edges(H))
        return H
    if modelo == "Barabási–Albert (m=1)":
        return nx.barabasi_albert_graph(n, 1, seed=semente)
    raise ValueError(modelo)


def comparar_nulos(G, rotulo, modelos):
    rng = np.random.default_rng(RNG_SEED)
    real = metricas(G, rng)
    linhas = [{"grafo": rotulo, "modelo": "Real", "replica": 0, **real}]
    for modelo in modelos:
        for r in range(N_REPLICAS_NULOS):
            H = gerar_nulo(G, modelo, RNG_SEED + r)
            linhas.append({"grafo": rotulo, "modelo": modelo, "replica": r + 1,
                           **metricas(H, rng)})
    return pd.DataFrame(linhas)


# -------------------------------------------------------------------- figuras
def ccdf(valores):
    """P(X >= x) em cada valor distinto de x (um ponto por valor)."""
    v, c = np.unique(np.asarray(valores), return_counts=True)
    y = 1.0 - (np.cumsum(c) - c) / c.sum()
    return v, y


def fm1(x):
    """Número com ponto de milhar e uma casa decimal (formato brasileiro)."""
    return f"{x:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")


def salvar(fig, nome):
    os.makedirs(cfg.DIR_FIGURAS, exist_ok=True)
    caminho = f"{cfg.DIR_FIGURAS}/{nome}"
    fig.savefig(caminho, dpi=cfg.DPI_FIGURAS, bbox_inches="tight")
    plt.close(fig)
    return caminho


def figura_painel(grafos, ajustes, dist_comp, nulo_graus):
    fig, ax = plt.subplots(2, 3, figsize=(15, 8.5))
    cor = {"amplo": "#1f77b4", "estrito": "#d62728"}
    rot = {"amplo": "Amplo (9 tipos)", "estrito": "Estrito (sequel/prequel)"}

    a = ax[0, 0]  # histograma do grau
    for v in ["amplo", "estrito"]:
        g = np.array([d for _, d in grafos[v].degree() if d > 0])
        a.hist(g, bins=np.arange(0.5, g.max() + 1.5), alpha=0.55, color=cor[v], label=rot[v])
    a.set_yscale("log"); a.set_xlabel("Grau (k ≥ 1)"); a.set_ylabel("Nº de nós")
    a.set_title("(a) Distribuição do grau"); a.legend()

    a = ax[0, 1]  # CCDF do grau + ajuste
    for v in ["amplo", "estrito"]:
        g = np.array([d for _, d in grafos[v].degree() if d > 0])
        x, y = ccdf(g)
        a.loglog(x, y, ".", color=cor[v], label=rot[v], alpha=0.8)
        aj = ajustes.get(v)
        if aj:
            xm = aj["xmin"]; frac = (g >= xm).mean()
            xs = np.linspace(xm, g.max(), 50)
            a.loglog(xs, frac * (xs / xm) ** (-(aj["alpha"] - 1)), "--", color=cor[v], lw=1)
    a.set_xlabel("Grau k"); a.set_ylabel("P(K ≥ k)")
    a.set_title("(b) CCDF do grau e ajuste de potência (tracejado)"); a.legend()

    a = ax[0, 2]  # tamanho das componentes
    for v in ["amplo", "estrito"]:
        t = [len(c) for c in nx.connected_components(grafos[v])]
        x, y = ccdf(t)
        a.loglog(x, y, ".", color=cor[v], label=rot[v])
    a.set_xlabel("Tamanho da franquia (nós)"); a.set_ylabel("P(T ≥ t)")
    a.set_title("(c) Tamanho das componentes (franquias)"); a.legend()

    a = ax[1, 0]  # diâmetro por componente
    for v in ["amplo", "estrito"]:
        d = dist_comp[v].diametro
        a.hist(d, bins=np.arange(0.5, d.max() + 1.5), alpha=0.55, color=cor[v], label=rot[v])
    a.set_yscale("log"); a.set_xlabel("Diâmetro da franquia"); a.set_ylabel("Nº de franquias")
    a.set_title("(d) Diâmetro das componentes (2+ nós)"); a.legend()

    a = ax[1, 1]  # caminho médio por componente
    for v in ["amplo", "estrito"]:
        d = dist_comp[v].caminho_medio
        a.hist(d, bins=30, alpha=0.55, color=cor[v], label=rot[v])
    a.set_yscale("log"); a.set_xlabel("Caminho médio na franquia"); a.set_ylabel("Nº de franquias")
    a.set_title("(e) Caminho médio das componentes"); fmt_eixo(a, "x"); a.legend()

    a = ax[1, 2]  # real vs nulos (amplo sem isolados)
    for rotulo, graus, estilo, c in nulo_graus:
        x, y = ccdf([k for k in graus if k > 0])
        a.loglog(x, y, estilo, color=c, label=rotulo, alpha=0.8, ms=4)
    a.set_xlabel("Grau k"); a.set_ylabel("P(K ≥ k)")
    a.set_title("(f) Real × modelos nulos (amplo, sem isolados)"); a.legend(fontsize=8)
    fig.tight_layout()
    return salvar(fig, "estrutura_painel.png")


def desenhar_franquia(ax, G, fid, titulo):
    nodes = [n for n, d in G.nodes(data=True) if d["franquia_id"] == fid]
    H = G.subgraph(nodes)
    pos = nx.spring_layout(H, seed=RNG_SEED, k=1.2 / np.sqrt(max(len(H), 1)), iterations=200)
    scores = np.array([H.nodes[n]["score"] for n in H], dtype=float)
    mem = np.array([H.nodes[n]["members"] for n in H], dtype=float)
    tam = 25 + 400 * np.sqrt(np.nan_to_num(mem, nan=0) / max(np.nanmax(mem), 1))
    nx.draw_networkx_edges(H, pos, ax=ax, alpha=0.35, width=0.6)
    com = ~np.isnan(scores)
    nl = list(H)
    if (~com).any():
        nx.draw_networkx_nodes(H, pos, nodelist=[n for n, c in zip(nl, com) if not c], ax=ax,
                               node_color="#cccccc", node_size=tam[~com], linewidths=0.3,
                               edgecolors="#888888")
    sc = None
    if com.any():
        sc = nx.draw_networkx_nodes(H, pos, nodelist=[n for n, c in zip(nl, com) if c], ax=ax,
                                    node_color=scores[com], cmap="RdYlGn", vmin=5, vmax=9,
                                    node_size=tam[com], linewidths=0.3, edgecolors="#333333")
    top = sorted(H.nodes, key=lambda n: -(H.nodes[n]["members"] or 0))[:3]
    nx.draw_networkx_labels(H, pos, ax=ax, font_size=6,
                            labels={n: (H.nodes[n]["titulo"] or "")[:22] for n in top})
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    rx = (max(xs) - min(xs)) or 1.0
    ry = (max(ys) - min(ys)) or 1.0
    ax.set_xlim(min(xs) - 0.25 * rx, max(xs) + 0.25 * rx)  # folga para os rótulos
    ax.set_ylim(min(ys) - 0.15 * ry, max(ys) + 0.15 * ry)
    ax.set_title(titulo, fontsize=9); ax.axis("off")
    return sc


def figura_franquias(G, nos, fr):
    maiores = fr.head(6)
    fig, ax = plt.subplots(2, 3, figsize=(15, 10))
    sc = None
    for a, r in zip(ax.ravel(), maiores.itertuples()):
        s = desenhar_franquia(a, G, r.franquia_id, f"{r.raiz_titulo[:34]} ({r.tamanho} nós)")
        sc = s or sc
    if sc is not None:
        fig.colorbar(sc, ax=ax, shrink=0.6, label="Nota média (MAL); cinza = sem nota")
    fig.suptitle("As 6 maiores franquias (amplo): cor = nota, tamanho = nº de membros", y=0.93)
    p1 = salvar(fig, "franquias_maiores.png")

    # exemplos "típicos": para cada tamanho-alvo, a franquia de maior audiência
    alvos = [3, 6, 10]
    ex = []
    for t in alvos:
        c = fr[fr.tamanho == t].sort_values("members_max", ascending=False)
        if len(c):
            ex.append(c.iloc[0])
    fig, ax = plt.subplots(1, len(ex), figsize=(5 * len(ex), 5.2))
    ax = np.atleast_1d(ax)
    sc = None
    for a, r in zip(ax, ex):
        s = desenhar_franquia(a, G, r.franquia_id, f"{r.raiz_titulo[:34]} ({r.tamanho} nós)")
        sc = s or sc
    if sc is not None:
        fig.colorbar(sc, ax=ax, shrink=0.8, label="Nota média (MAL); cinza = sem nota")
    fig.suptitle("Franquias típicas (3, 6 e 10 nós; a de maior audiência de cada tamanho)", y=1.02)
    p2 = salvar(fig, "franquias_tipicas.png")
    return p1, p2, ex


def exportar_gephi(G):
    """GEXF sem isolados; numéricos ausentes são omitidos (não viram -1)."""
    H = nx.Graph()
    for n, d in G.nodes(data=True):
        at = {"label": d["titulo"] or str(n), "franquia_id": int(d["franquia_id"])}
        for k in ["tipo", "fonte"]:
            if pd.notna(d.get(k)):
                at[k] = str(d[k])
        if pd.notna(d.get("score")):
            at["score"] = float(d["score"])
        if pd.notna(d.get("ano")):
            at["ano"] = int(d["ano"])
        if pd.notna(d.get("members")) and d["members"] > 0:
            at["members"] = int(d["members"])
        H.add_node(n, **at)
    H.add_edges_from(G.edges())
    caminho = f"{cfg.DIR_ANALISE}/grafo_gephi_sem_isolados.gexf"
    nx.write_gexf(H, caminho)
    return caminho, H.number_of_nodes(), H.number_of_edges()


# ----------------------------------------------------------------------- main
def main():
    os.makedirs(cfg.DIR_ANALISE, exist_ok=True)
    rng = np.random.default_rng(RNG_SEED)
    G, TV, nos_por_versao = {}, {}, {}
    for v in cfg.VERSOES:
        G[v], TV[v], nos_por_versao[v] = construir(v)
    variantes = {}
    for v in cfg.VERSOES:
        variantes[v] = G[v]
        variantes[f"{v}_tv"] = TV[v]
    rotulos = {"amplo": "amplo", "estrito": "estrito",
               "amplo_tv": "amplo, só TV", "estrito_tv": "estrito, só TV"}

    md("# Estrutura da rede de franquias")
    md()
    md("Gerado por `src/estrutura_rede.py` (semente fixa = "
       f"{RNG_SEED}). Quatro grafos: **amplo** (9 tipos de relação), **estrito** "
       "(só sequel/prequel) e, para cada um, o **subgrafo induzido pelas séries de TV** do "
       "recorte de `config.py`. \"Inteira\" inclui os nós isolados; \"sem isolados\" só os nós com grau ≥ 1. "
       "Distâncias e centralidades dos grafos reais são **exatas** (todas as componentes têm no máximo "
       "131 nós).")
    md()

    # ---------------------------------------------------------------- métricas
    base = {}
    for nome, g in variantes.items():
        base[nome] = {"inteira": metricas(g, rng), "sem_isolados": metricas(sem_isolados(g), rng)}
    RES["metricas"] = base

    md("## 1. Visão geral e métricas básicas")
    md()
    linhas = [
        ("Nós", "nos"), ("Arestas", "arestas"), ("Grau médio", "grau_medio"), ("Grau máximo", "grau_max"),
        ("Componentes", "componentes"), ("Nós isolados", "isolados"),
        ("Maior componente (nós)", "maior_componente"), ("Fração na maior componente", "fracao_maior"),
        ("Clusterização média (local)", "clusterizacao_media"), ("Transitividade (global)", "transitividade"),
        ("Triângulos", "triangulos"), ("Assortatividade de grau", "assortatividade_grau"),
        ("Caminho médio (maior componente)", "caminho_medio_maior"),
        ("Diâmetro (maior componente)", "diametro_maior"),
    ]
    for versao_g in ["inteira", "sem_isolados"]:
        md(f"**Rede {'inteira (com isolados)' if versao_g == 'inteira' else 'sem isolados'}**")
        md()
        tab = []
        for rot, chave in linhas:
            lin = [rot]
            for nome in variantes:
                v = base[nome][versao_g][chave]
                if chave in ("nos", "arestas", "grau_max", "componentes", "isolados",
                             "maior_componente", "triangulos", "diametro_maior"):
                    lin.append("–" if (isinstance(v, float) and np.isnan(v)) else fm(v))
                elif chave == "fracao_maior":
                    lin.append(pct(v, 1))
                else:
                    lin.append(ff(v, 3))
            tab.append(lin)
        tabela(pd.DataFrame(tab, columns=["Métrica"] + [rotulos[n] for n in variantes]))
    md("A clusterização média sobre a rede inteira conta os isolados como 0. "
       "Valores baixos de clusterização são esperados: a rede é quase uma coleção de cadeias e árvores.")
    md()

    # ------------------------------------------------ grau e lei de potência
    md("## 2. Grau e lei de potência")
    md()
    ajustes, top15 = {}, []
    for nome, g in variantes.items():
        ajustes[nome] = ajuste_lei_de_potencia(g)
    RES["lei_de_potencia"] = ajustes
    linhas = []
    for nome, a in ajustes.items():
        if a is None:
            linhas.append([rotulos[nome], "–", "–", "–", "–", "–"])
            continue
        linhas.append([rotulos[nome], fm(a["n_k_positivo"]), ff(a["alpha"], 2), fm(a["xmin"]),
                       fm(a["n_cauda"]), ff(a["D_ks"], 3)])
    tabela(pd.DataFrame(linhas, columns=["Grafo", "Nós com k ≥ 1", "α", "k_min", "Nós na cauda", "D (KS)"]))
    md("Ajuste de lei de potência **discreta** (pacote `powerlaw`, k_min estimado por mínimo KS) "
       "e razão de verossimilhança contra alternativas (R > 0 favorece a potência pura; "
       "só se interpreta com p < 0,1):")
    md()
    for nome, a in ajustes.items():
        md(f"- **{rotulos[nome]}**: {frase_ajuste(a)}")
    md()
    md("Não se afirma que a rede é \"livre de escala\" sem que a potência vença as alternativas; "
       "com grau máximo pequeno (dezenas), o intervalo de ajuste é curto.")
    md()
    for nome in ["amplo", "estrito"]:
        g = variantes[nome]
        t = sorted(g.nodes(data=True), key=lambda x: (-g.degree(x[0]), x[0]))[:15]
        tt = pd.DataFrame([{"versao": nome, "mal_id": n, "titulo": d["titulo"], "tipo": d["tipo"],
                            "grau": g.degree(n), "franquia_id": d["franquia_id"]} for n, d in t])
        top15.append(tt)
        md(f"**15 maiores graus ({rotulos[nome]})**")
        md()
        tabela(tt.drop(columns=["versao"]).assign(titulo=lambda d: d.titulo.str[:45]))
    pd.concat(top15).to_csv(f"{cfg.DIR_ANALISE}/grau_top15.csv", index=False)

    # -------------------------------------------------------------- componentes
    md("## 3. Componentes (= franquias)")
    md()
    tab, tam_rows = [], []
    for nome, g in variantes.items():
        t = np.array(sorted((len(c) for c in nx.connected_components(g)), reverse=True))
        tab.append([rotulos[nome], fm(len(t)), fm((t == 1).sum()), fm((t >= 2).sum()),
                    fm(t.max()), pct(t.max(), t.sum()), ff(np.median(t[t >= 2]), 1), ff(t[t >= 2].mean(), 2)])
        for k in sorted(set(t)):
            tam_rows.append({"grafo": nome, "tamanho": int(k), "n_componentes": int((t == k).sum())})
    tabela(pd.DataFrame(tab, columns=["Grafo", "Componentes", "Isolados", "Com 2+ nós", "Maior",
                                      "Fração na maior", "Mediana (2+)", "Média (2+)"]))
    pd.DataFrame(tam_rows).to_csv(f"{cfg.DIR_ANALISE}/componentes_tamanhos.csv", index=False)
    md("Aqui **componente = franquia**. A distribuição de tamanhos está na figura "
       "`estrutura_painel.png` (c).")
    md()

    # -------------------------------------------------------------- modularidade
    md("## 4. Modularidade")
    md()
    mods = {nome: modularidade(g) for nome, g in variantes.items()}
    RES["modularidade"] = mods
    tabela(pd.DataFrame([[rotulos[n], ff(m["Q_componentes"], 3), fm(m["n_comp_10mais"]),
                          fm(m["nos_nas_grandes"]), fm(m["n_comunidades"]), ff(m["Q_louvain"], 3)]
                         for n, m in mods.items()],
                        columns=["Grafo", "Q da partição em componentes", "Componentes com 10+ nós",
                                 "Nós nelas", "Comunidades (Louvain)", "Q Louvain (10+ nós)"]))
    md("A modularidade da partição em componentes é muito alta porque **não há arestas entre franquias**: "
       "a divisão em franquias já é a estrutura de comunidades. O Q do Louvain no conjunto das "
       "componentes com 10+ nós também é inflado por essa separação (o nº de comunidades fica quase igual "
       "ao de componentes), então ele **não** mede a estrutura interna das franquias. "
       "A tabela abaixo roda o Louvain (semente fixa) **dentro** de cada uma das 5 maiores componentes.")
    md()
    louv = {}
    for nome in ["amplo", "estrito"]:
        lv = louvain_por_componente(variantes[nome])
        louv[nome] = lv
        md(f"**{rotulos[nome]}**")
        md()
        tabela(pd.DataFrame([[r.componente, fm(r.tamanho), fm(r.arestas), fm(r.comunidades), ff(r.Q, 3)]
                             for r in lv.itertuples()],
                            columns=["Componente", "Nós", "Arestas", "Comunidades", "Q (dentro da franquia)"]))
        lv.assign(grafo=nome).to_csv(f"{cfg.DIR_ANALISE}/louvain_{nome}.csv", index=False)
    RES["louvain_por_componente"] = {k: v.to_dict("records") for k, v in louv.items()}

    # ------------------------------------------------------------ clusterização
    md("## 5. Clusterização")
    md()
    md("Clusterização média local, transitividade global e nº de triângulos estão na tabela da seção 1. "
       "Para entender os valores, a tabela abaixo mede o quanto as franquias são árvores "
       "(componente com arestas = nós − 1, ou seja, sem nenhum ciclo) e o maior clique.")
    md()
    loc = {nome: estrutura_local(g) for nome, g in variantes.items()}
    RES["estrutura_local"] = loc
    tabela(pd.DataFrame([[rotulos[n], fm(v["comps_2mais"]), fm(v["arvores"]),
                          pct(v["arvores"], v["comps_2mais"]), fm(v["nos_em_triangulo"]),
                          fm(v["maior_clique"])] for n, v in loc.items()],
                        columns=["Grafo", "Componentes (2+ nós)", "São árvores", "% árvores",
                                 "Nós em algum triângulo", "Maior clique (nós)"]))
    md("Um clique grande indica várias entradas ligadas todas entre si (com transitividade alta e "
       "poucos nós, a clusterização global fica alta mesmo com clusterização média baixa).")
    md()

    # ---------------------------------------------------------------- distâncias
    md("## 6. Distâncias")
    md()
    dist_comp, tab = {}, []
    for nome, g in variantes.items():
        d = distancias_por_componente(g)
        dist_comp[nome] = d
        d.assign(grafo=nome).to_csv(f"{cfg.DIR_ANALISE}/distancias_{nome}.csv", index=False)
        tab.append([rotulos[nome], fm(len(d)), ff(d.diametro.mean(), 2), ff(d.diametro.median(), 1),
                    fm(d.diametro.max()), ff(d.caminho_medio.mean(), 2), ff(d.caminho_medio.max(), 2)])
    tabela(pd.DataFrame(tab, columns=["Grafo", "Componentes (2+ nós)", "Diâmetro médio",
                                      "Diâmetro mediano", "Diâmetro máximo", "Caminho médio (média)",
                                      "Caminho médio (máx.)"]))
    md("Cada componente é tratada separadamente (não há caminho entre franquias). "
       "Valores exatos; o detalhe por componente está em `distancias_*.csv`.")
    md()

    # -------------------------------------------------------------- centralidade
    md("## 7. Centralidade")
    md()
    md("Grau, intermediação, proximidade e PageRank nas 5 maiores componentes de cada grafo "
       "(tabela completa em `centralidade_top10.csv`). Abaixo, a maior componente.")
    md()
    cent_todas = []
    for nome, g in variantes.items():
        c = centralidades(g)
        cent_todas.append(c.assign(grafo=nome))
        if nome in ("amplo", "estrito"):
            c1 = c[c.componente == 1]
            md(f"**Maior componente, {rotulos[nome]}** "
               f"(franquia {int(c1.franquia_id.iloc[0])}, {int(c1.tamanho.iloc[0])} nós)")
            md()
            tab = pd.DataFrame({"#": range(1, 11)})
            for medida in ["grau", "intermediacao", "proximidade", "pagerank"]:
                s = c1[c1.medida == medida].sort_values("posicao")
                tab[medida] = [f"{t[:26]} ({tp})" for t, tp in zip(s.titulo, s.tipo)]
            tabela(tab)
            ponte = c1[(c1.medida == "intermediacao")]
            por_tipo = ponte.tipo.value_counts()
            md("Tipos dos 10 de maior intermediação: "
               + ", ".join(f"{k}: {v}" for k, v in por_tipo.items()) + ". "
               "Alta intermediação significa estar no caminho mais curto entre muitos pares de "
               "entradas da mesma franquia.")
            md()
    pd.concat(cent_todas).to_csv(f"{cfg.DIR_ANALISE}/centralidade_top10.csv", index=False)

    # ------------------------------------------------------------ assortatividade
    md("## 8. Assortatividade")
    md()
    ass_todas = []
    for nome in ["amplo", "estrito", "amplo_tv", "estrito_tv"]:
        a = assortatividade(variantes[nome])
        ass_todas.append(a.assign(grafo=nome))
        md(f"**{rotulos[nome]}**")
        md()
        tabela(pd.DataFrame([[r.atributo, ff(r.coeficiente, 3), fm(r.nos_com_dado),
                              fm(r.nos_em_arestas), fm(r.arestas)] for r in a.itertuples()],
                            columns=["Atributo", "Coeficiente", "Nós com dado válido",
                                     "Nós usados (com aresta)", "Arestas usadas"]))
    pd.concat(ass_todas).to_csv(f"{cfg.DIR_ANALISE}/assortatividade.csv", index=False)
    md("Atributos categóricos: `attribute_assortativity_coefficient`; numéricos (nota, ano, "
       "membros): `numeric_assortativity_coefficient`, só nos nós com dado válido "
       "(`members` > 0). O \"N usado\" é a coluna de arestas. Coeficiente próximo de 1 = obras "
       "ligadas tendem a ter o mesmo valor.")
    md()

    # --------------------------------------------------------------- nulos
    md("## 9. Comparação com redes típicas (modelos nulos)")
    md()
    md(f"Modelos com o mesmo número de nós e arestas, {N_REPLICAS_NULOS} réplicas cada "
       f"(semente fixa). Erdős–Rényi G(n,m); configuração com a mesma sequência de graus "
       "(laços e arestas paralelas removidos); Barabási–Albert com m=1 (aproximado, só para a "
       "rede sem isolados, pois com isolados não há como fixar m). Média ± desvio-padrão. "
       "Nos nulos que formam componente gigante, caminho médio e diâmetro são "
       "**estimados por amostra** de fontes (o diâmetro é limite inferior).")
    md()
    nulos_df = []
    nulo_graus = []
    chaves = [("clusterizacao_media", "Clusterização média"), ("transitividade", "Transitividade"),
              ("componentes", "Componentes"), ("isolados", "Isolados"),
              ("maior_componente", "Maior componente (nós)"), ("fracao_maior", "Fração na maior"),
              ("grau_max", "Grau máximo"), ("assortatividade_grau", "Assortatividade de grau"),
              ("caminho_medio_maior", "Caminho médio (maior comp.)"), ("diametro_maior", "Diâmetro (maior comp.)")]
    for nome in ["amplo", "estrito"]:
        for versao_g in ["inteira", "sem_isolados"]:
            g = variantes[nome] if versao_g == "inteira" else sem_isolados(variantes[nome])
            modelos = ["Erdős–Rényi G(n,m)", "Configuração (mesmos graus)"]
            if versao_g == "sem_isolados":
                modelos.append("Barabási–Albert (m=1)")
            df = comparar_nulos(g, f"{nome}, {versao_g}", modelos)
            nulos_df.append(df)
            md(f"**{rotulos[nome]}, {'inteira' if versao_g == 'inteira' else 'sem isolados'}** "
               f"(real: {fm(g.number_of_nodes())} nós, {fm(g.number_of_edges())} arestas)")
            md()
            tab = []
            for col, rot in chaves:
                lin = [rot]
                for modelo in ["Real"] + modelos:
                    v = df[df.modelo == modelo][col].astype(float)
                    if modelo == "Real":
                        lin.append(fm(v.iloc[0]) if col in ("componentes", "isolados", "maior_componente", "grau_max", "diametro_maior") and not np.isnan(v.iloc[0]) else ff(v.iloc[0], 3))
                    elif col in ("clusterizacao_media", "transitividade"):
                        lin.append(f"{ff(v.mean(), 5)} ± {ff(v.std(), 5)}")
                    elif col in ("componentes", "isolados", "maior_componente", "grau_max"):
                        lin.append(f"{fm1(v.mean())} ± {fm1(v.std())}")
                    else:
                        lin.append(f"{ff(v.mean(), 3)} ± {ff(v.std(), 3)}")
                tab.append(lin)
            tabela(pd.DataFrame(tab, columns=["Métrica", "Real"] + modelos))
            if nome == "amplo" and versao_g == "sem_isolados":
                nulo_graus.append(("Real", [d for _, d in g.degree()], ".", "black"))
                for modelo, c in zip(modelos, ["#1f77b4", "#2ca02c", "#d62728"]):
                    H = gerar_nulo(g, modelo, RNG_SEED)
                    nulo_graus.append((modelo, [d for _, d in H.degree()], "x", c))
    pd.concat(nulos_df).to_csv(f"{cfg.DIR_ANALISE}/modelos_nulos.csv", index=False)
    md("**Leitura.** Se o real tiver muito mais componentes, muito menos nós na maior componente, "
       "grau máximo muito acima do esperado e clusterização acima dos nulos, isso indica uma rede "
       "formada por franquias isoladas com um núcleo (hub) por franquia, e não por um processo "
       "aleatório global. Os números acima sustentam a comparação; a interpretação final fica "
       "para o artigo.")
    md()

    # ---------------------------------------------------------------- visualização
    md("## 10. Visualização")
    md()
    p_painel = figura_painel({"amplo": G["amplo"], "estrito": G["estrito"]},
                             {"amplo": ajustes["amplo"], "estrito": ajustes["estrito"]},
                             {"amplo": dist_comp["amplo"], "estrito": dist_comp["estrito"]}, nulo_graus)
    fr = pd.read_csv(f"{cfg.DIR_AMPLO}/franquias.csv")
    p1, p2, ex = figura_franquias(G["amplo"], nos_por_versao["amplo"], fr)
    gx, gn, ge = exportar_gephi(sem_isolados(G["amplo"]))
    md(f"- Painel de distribuições: `{p_painel}`")
    md(f"- 6 maiores franquias: `{p1}`")
    md(f"- Franquias típicas (maior audiência com 3, 6 e 10 nós: "
       + ", ".join(f"{r.raiz_titulo} ({r.tamanho})" for r in ex) + f"): `{p2}`")
    md(f"- GEXF para o Gephi (amplo, sem isolados; {fm(gn)} nós, {fm(ge)} arestas): `{gx}`. "
       "Numéricos ausentes foram **omitidos** (nota, ano e membros); o `data/processed/grafo_franquias.gexf` "
       "usa -1 para ausente, então não o use para colorir por nota sem filtrar.")
    md()

    with open(f"{cfg.DIR_ANALISE}/estrutura_rede.md", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(linhas_md) + "\n")
    with open(f"{cfg.DIR_ANALISE}/estrutura_rede.json", "w", encoding="utf-8") as f:
        json.dump(RES, f, ensure_ascii=False, indent=1, default=float)
    print("ok:", f"{cfg.DIR_ANALISE}/estrutura_rede.md")


if __name__ == "__main__":
    main()
