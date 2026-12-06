"""Análise preliminar da pergunta (recorte: séries de TV com episódios >= 15 min).

Uso (depois de rede_preliminar_aod.py):
    python src/analise_preliminar_tv.py caminho/anime-offline-database.jsonl
Saídas em data/aod/: duracao.csv, tv_posicoes.csv, analise_tv.json
"""
import json
import re
import sys

import networkx as nx
import numpy as np
import pandas as pd

MAL_RE = re.compile(r"myanimelist\.net/anime/(\d+)")
ORDEM = {"WINTER": 0, "SPRING": 1, "SUMMER": 2, "FALL": 3, "UNDEFINED": 4}


def main(caminho):
    dur = {}
    with open(caminho, encoding="utf-8") as f:
        f.readline()
        for linha in f:
            a = json.loads(linha)
            ids = [int(m.group(1)) for s in a["sources"] if (m := MAL_RE.search(s))]
            if ids and a.get("duration"):
                dur[min(ids)] = a["duration"]["value"] / 60
    nos = pd.read_csv("data/aod/nos.csv")
    nos["dur_min"] = nos.mal_id.map(dur)
    nos[["mal_id", "dur_min"]].to_csv("data/aod/duracao.csv", index=False)
    arestas = pd.read_csv("data/aod/arestas.csv")

    tv = nos[(nos.tipo == "TV") & (nos.dur_min >= 15)].copy()
    keep = set(tv.mal_id)
    G = nx.Graph()
    G.add_nodes_from(keep)
    G.add_edges_from((a, b) for a, b in arestas.values if a in keep and b in keep)
    fid = {m: i for i, c in enumerate(nx.connected_components(G)) for m in c}
    tv["fr"] = tv.mal_id.map(fid)
    tv["ot"] = tv.temporada.map(ORDEM)
    tv = tv.sort_values(["fr", "ano", "ot", "mal_id"])
    tv["pos"] = tv.groupby("fr").cumcount() + 1
    tv["n_fr"] = tv.groupby("fr").mal_id.transform("size")
    base = tv[tv.pos == 1].set_index("fr").score
    tv["d"] = tv.score - tv.fr.map(base)  # score menos o da 1ª série da franquia
    tv.to_csv("data/aod/tv_posicoes.csv", index=False)

    res = {"tv_nos": len(keep), "tv_arestas": G.number_of_edges()}
    tam = tv.groupby("fr").size()
    res["tv_franq2"] = int((tam >= 2).sum())
    res["tv_isolados"] = int((tam == 1).sum())
    tv["posb"] = tv.pos.clip(upper=5)
    s = tv.dropna(subset=["score"]).groupby("posb").score.agg(["mean", "count", "std"])
    res["score_por_posicao"] = s.reset_index().to_dict("records")
    p = tv[tv.pos > 1].dropna(subset=["d"]).groupby("posb").d.agg(["mean", "count", "std"])
    p["ic95"] = 1.96 * p["std"] / np.sqrt(p["count"])
    res["diferenca_pareada"] = p.reset_index().to_dict("records")
    with open("data/aod/analise_tv.json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=float)
    print(json.dumps(res, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main(sys.argv[1])
