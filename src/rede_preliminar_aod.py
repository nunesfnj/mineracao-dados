"""Rede preliminar de franquias a partir da anime-offline-database (manami-project).

Fonte: https://github.com/manami-project/anime-offline-database (release "latest",
arquivo anime-offline-database.jsonl.zst, licença ODbL). A base agrega metadados de
MyAnimeList, AniList, Kitsu, AniDB e outros; cada entrada lista as URLs dos animes
relacionados ("relatedAnime"), sem o tipo da relação.

Aqui usamos só a parte do MyAnimeList:
    nó     = entrada com URL myanimelist.net/anime/<id> em "sources"
    aresta = URL do MAL em "relatedAnime" apontando para outro nó (não dirigida)
    franquia = componente conexo

Uso:
    python src/rede_preliminar_aod.py caminho/anime-offline-database.jsonl
Saídas em data/aod/: nos.csv, arestas.csv, franquias.csv, resumo.json, grafo.gexf
"""
import json
import os
import re
import sys
from collections import Counter

import networkx as nx
import pandas as pd

MAL_RE = re.compile(r"myanimelist\.net/anime/(\d+)")
ORDEM_TEMPORADA = {"WINTER": 0, "SPRING": 1, "SUMMER": 2, "FALL": 3, "UNDEFINED": 4}


def main(caminho, saida="data/aod"):
    os.makedirs(saida, exist_ok=True)
    nos, rel = {}, {}
    with open(caminho, encoding="utf-8") as f:
        meta = json.loads(f.readline())
        for linha in f:
            a = json.loads(linha)
            ids = [int(m.group(1)) for s in a["sources"] if (m := MAL_RE.search(s))]
            if not ids:
                continue
            mid = min(ids)
            sc = a.get("score") or {}
            temp = a.get("animeSeason") or {}
            nos[mid] = {
                "mal_id": mid, "titulo": a["title"], "tipo": a["type"],
                "episodios": a.get("episodes"), "status": a["status"],
                "ano": temp.get("year"), "temporada": temp.get("season", "UNDEFINED"),
                "score": sc.get("arithmeticMean"),
                "n_fontes": len(a["sources"]),
                "estudios": "|".join(a.get("studios", [])),
                "tags": "|".join(a.get("tags", [])),
            }
            rel[mid] = {int(m.group(1)) for u in a.get("relatedAnime", [])
                        if (m := MAL_RE.search(u))}

    G = nx.Graph()
    G.add_nodes_from(nos)
    pares_dirigidos = 0
    fora = 0
    for o, alvos in rel.items():
        for d in alvos:
            if d == o:
                continue
            if d not in nos:
                fora += 1
                continue
            pares_dirigidos += 1
            G.add_edge(o, d)
    reciprocas = sum(1 for o, alvos in rel.items() for d in alvos
                     if d in nos and d != o and o in rel.get(d, ()))

    df = pd.DataFrame(nos.values()).sort_values("mal_id")
    df["ano"] = df["ano"].astype("Int64")
    df["ordem_temp"] = df["temporada"].map(ORDEM_TEMPORADA).fillna(4)

    comps = sorted(nx.connected_components(G), key=len, reverse=True)
    fr = {}
    linhas = []
    info = df.set_index("mal_id")
    for fid, comp in enumerate(comps):
        for m in comp:
            fr[m] = fid
        sub = info.loc[sorted(comp)]
        sub_ord = sub.sort_values(["ano", "ordem_temp"], na_position="last")
        linhas.append({
            "franquia_id": fid, "tamanho": len(comp),
            "n_tv": int((sub["tipo"] == "TV").sum()),
            "primeiro_titulo": sub_ord.iloc[0]["titulo"],
            "primeiro_ano": sub_ord.iloc[0]["ano"],
            "ultimo_ano": sub["ano"].max(),
            "score_medio": sub["score"].mean(),
        })
    franq = pd.DataFrame(linhas)
    df["franquia_id"] = df["mal_id"].map(fr)
    df["tamanho_franquia"] = df["franquia_id"].map(franq.set_index("franquia_id")["tamanho"])
    df["grau"] = df["mal_id"].map(dict(G.degree()))

    df.drop(columns="ordem_temp").to_csv(f"{saida}/nos.csv", index=False)
    pd.DataFrame([(min(a, b), max(a, b)) for a, b in G.edges()],
                 columns=["no_a", "no_b"]).sort_values(["no_a", "no_b"]).to_csv(
        f"{saida}/arestas.csv", index=False)
    franq.to_csv(f"{saida}/franquias.csv", index=False)

    for r in df.itertuples(index=False):
        G.nodes[r.mal_id].update(label=r.titulo, tipo=r.tipo,
                                 ano=int(r.ano) if pd.notna(r.ano) else -1,
                                 score=float(r.score) if pd.notna(r.score) else -1.0,
                                 franquia_id=int(r.franquia_id))
    nx.write_gexf(G, f"{saida}/grafo.gexf")

    tam = franq["tamanho"]
    resumo = {
        "versao_base": meta.get("lastUpdate"),
        "entradas_totais_na_base": None,
        "nos": G.number_of_nodes(), "arestas": G.number_of_edges(),
        "pares_dirigidos": pares_dirigidos, "pares_reciprocos": reciprocas,
        "relacoes_para_fora": fora,
        "grau_medio": 2 * G.number_of_edges() / G.number_of_nodes(),
        "componentes": len(comps),
        "isolados": int((tam == 1).sum()),
        "franquias_2_ou_mais": int((tam >= 2).sum()),
        "nos_em_franquias": int(tam[tam >= 2].sum()),
        "maior_componente": int(tam.iloc[0]),
        "nos_por_tipo": df["tipo"].value_counts().to_dict(),
        "com_score": int(df["score"].notna().sum()),
    }
    with open(f"{saida}/resumo.json", "w", encoding="utf-8") as f:
        json.dump(resumo, f, ensure_ascii=False, indent=2, default=str)
    print(json.dumps(resumo, ensure_ascii=False, indent=2, default=str))
    print(franq.head(15).to_string())


if __name__ == "__main__":
    main(sys.argv[1])
