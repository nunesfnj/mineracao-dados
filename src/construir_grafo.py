"""Fase 3: monta a rede de franquias a partir dos dados brutos.

Entradas:  data/raw/anime*.jsonl (saída de coletar_anime.py, API oficial do MAL v2)
Saídas (data/processed/):
    nos.csv              um anime por linha, com atributos e id da franquia
    arestas_brutas.csv   todas as relações anime->anime (dirigidas, todos os tipos)
    arestas_franquia.csv arestas não dirigidas usadas no grafo (tipos filtrados)
    franquias.csv        uma linha por componente conexo (= franquia)
    grafo_franquias.gexf grafo para o Gephi
    resumo.json          números de volume para a documentação

Definição da rede:
    nó    = uma entrada de anime do MyAnimeList
    aresta= relação de franquia entre duas entradas (tipos em TIPOS_FRANQUIA),
            não dirigida e sem duplicatas (A->B Sequel e B->A Prequel viram 1 aresta)
"""
import argparse
import glob
import json
import logging
import os
from collections import Counter

import networkx as nx
import pandas as pd

log = logging.getLogger("grafo")

# Tipos de relação como a API v2 do MAL devolve (relation_type, snake_case).
TIPOS_FRANQUIA = {
    "sequel", "prequel", "side_story", "parent_story", "spin_off",
    "alternative_version", "alternative_setting", "full_story", "summary",
}
# Fora por padrão: "character" (só compartilha personagem, ex.: crossovers) e
# "other" (catch-all: CMs, colaborações). Relações com mangá não aparecem em
# related_anime (a API as separa em related_manga, que não coletamos).


def ler_jsonl(caminho):
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            linha = linha.strip()
            if linha:
                yield json.loads(linha)


def nomes(lista):
    return "|".join(x["name"] for x in (lista or []) if x.get("name"))


def carregar_registros(padrao):
    """Último registro bem-sucedido por mal_id (dados da API v2) e erros por id."""
    ok, erros = {}, {}
    for arq in sorted(glob.glob(padrao)):
        for r in ler_jsonl(arq):
            if r.get("erro") is None:
                ok[r["mal_id"]] = r["dados"]
                erros.pop(r["mal_id"], None)
            elif r["mal_id"] not in ok:
                erros[r["mal_id"]] = r["erro"]
    return ok, erros


def montar_nos(regs):
    linhas = []
    for mid, a in regs.items():
        inicio = a.get("start_date")  # pode vir só "2020" ou "2020-04"
        sea = a.get("start_season") or {}
        ano = sea.get("year") or (int(inicio[:4]) if inicio else None)
        dur = a.get("average_episode_duration")
        linhas.append({
            "mal_id": mid,
            "titulo": a.get("title"),
            "titulo_ingles": (a.get("alternative_titles") or {}).get("en") or None,
            "tipo": a.get("media_type"),
            "fonte": a.get("source"),
            "episodios": a.get("num_episodes"),
            "duracao_min": round(dur / 60, 1) if dur else None,
            "status": a.get("status"),
            "classificacao": a.get("rating"),
            "data_inicio": inicio,
            "ano": ano,
            "temporada": sea.get("season"),
            "score": a.get("mean"),
            "scored_by": a.get("num_scoring_users"),
            "members": a.get("num_list_users"),
            "favorites": None,  # a API v2 não expõe
            "rank": a.get("rank"),
            "popularity": a.get("popularity"),
            "nsfw": a.get("nsfw"),
            "estudios": nomes(a.get("studios")),
            "generos": nomes(a.get("genres")),  # na v2, gêneros/temas/demografia vêm juntos
            "temas": "",
            "demografia": "",
        })
    df = pd.DataFrame(linhas).sort_values("mal_id").reset_index(drop=True)
    df["ano"] = df["ano"].astype("Int64")
    return df


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--anime", default="data/raw/anime*.jsonl",
                    help="saída(s) de coletar_anime.py")
    ap.add_argument("--saida", default="data/processed")
    ap.add_argument("--tipos", default=None,
                    help="tipos de relação separados por vírgula, em snake_case "
                         "(padrão: TIPOS_FRANQUIA)")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    os.makedirs(args.saida, exist_ok=True)
    tipos = ({t.strip().lower().replace(" ", "_").replace("-", "_")
              for t in args.tipos.split(",")}
             if args.tipos else TIPOS_FRANQUIA)

    regs, erros = carregar_registros(args.anime)
    if not regs:
        raise SystemExit(f"Nenhum anime coletado em {args.anime}. Rode coletar_anime.py antes.")
    nos = montar_nos(regs)
    ids_cat = set(nos["mal_id"])
    rels = {mid: a.get("related_anime") or [] for mid, a in regs.items()}
    log.info("animes coletados: %d | erros definitivos: %d", len(nos), len(erros))

    # --- arestas brutas (dirigidas, todos os tipos, só anime->anime) ---
    brutas = []
    n_para_manga = 0  # a API v2 separa related_manga; não é coletado
    for origem, lista in rels.items():
        for rel in lista:
            tipo = (rel.get("relation_type") or "").strip()
            destino = (rel.get("node") or {}).get("id")
            if destino is None:
                continue
            brutas.append({
                "origem": origem, "destino": destino, "relacao": tipo,
                "destino_no_catalogo": destino in ids_cat,
            })
    brutas = pd.DataFrame(brutas, columns=["origem", "destino", "relacao",
                                           "destino_no_catalogo"])
    brutas.to_csv(f"{args.saida}/arestas_brutas.csv", index=False)

    # --- grafo de franquias (não dirigido) ---
    G = nx.Graph()
    G.add_nodes_from(nos["mal_id"])  # inclui animes isolados (franquia de 1)
    sel = brutas[brutas["relacao"].str.lower().isin(tipos)
                 & brutas["origem"].isin(ids_cat) & brutas["destino_no_catalogo"]]
    for o, d, tipo in sel[["origem", "destino", "relacao"]].itertuples(index=False):
        if o == d:
            continue
        if G.has_edge(o, d):
            G[o][d]["tipos"].add(tipo)
        else:
            G.add_edge(o, d, tipos={tipo})
    for _, _, dat in G.edges(data=True):
        dat["relacoes"] = "|".join(sorted(dat.pop("tipos")))

    arestas = pd.DataFrame(
        [(min(o, d), max(o, d), dat["relacoes"]) for o, d, dat in G.edges(data=True)],
        columns=["no_a", "no_b", "relacoes"],
    ).sort_values(["no_a", "no_b"])
    arestas.to_csv(f"{args.saida}/arestas_franquia.csv", index=False)

    # --- componentes = franquias ---
    info = nos.set_index("mal_id")
    comps = sorted(nx.connected_components(G), key=len, reverse=True)
    fr_linhas, fr_de = [], {}
    for fid, comp in enumerate(comps):
        sub = info.loc[sorted(comp)]
        datas = sub["data_inicio"].dropna()
        raiz = datas.idxmin() if len(datas) else sub.index[0]
        mais_pop = sub["members"].idxmax() if sub["members"].notna().any() else raiz
        fr_linhas.append({
            "franquia_id": fid, "tamanho": len(comp),
            "raiz_mal_id": raiz, "raiz_titulo": info.at[raiz, "titulo"],
            "mais_popular_titulo": info.at[mais_pop, "titulo"],
            "primeiro_lancamento": info.at[raiz, "data_inicio"],
            "ultimo_lancamento": datas.max() if len(datas) else None,
            "members_max": sub["members"].max(),
            "score_medio": round(sub["score"].mean(), 3) if sub["score"].notna().any() else None,
        })
        for m in comp:
            fr_de[m] = fid
    franquias = pd.DataFrame(fr_linhas)
    franquias.to_csv(f"{args.saida}/franquias.csv", index=False)

    nos["franquia_id"] = nos["mal_id"].map(fr_de)
    nos["tamanho_franquia"] = nos["franquia_id"].map(franquias.set_index("franquia_id")["tamanho"])
    nos["grau"] = nos["mal_id"].map(dict(G.degree()))
    nos.to_csv(f"{args.saida}/nos.csv", index=False)

    # --- GEXF (Gephi não aceita None: numéricos ausentes viram -1) ---
    for r in nos.itertuples(index=False):
        attrs = G.nodes[r.mal_id]
        attrs["label"] = r.titulo or str(r.mal_id)
        for campo in ("tipo", "fonte", "estudios", "generos", "temas", "data_inicio"):
            v = getattr(r, campo)
            attrs[campo] = str(v) if pd.notna(v) and v else ""
        for campo in ("score", "members", "ano", "episodios"):
            v = getattr(r, campo)
            attrs[campo] = float(v) if pd.notna(v) else -1.0
        attrs["franquia_id"] = int(r.franquia_id)
    nx.write_gexf(G, f"{args.saida}/grafo_franquias.gexf")

    # --- resumo de volume ---
    tam = franquias["tamanho"]
    resumo = {
        "animes_no_catalogo": int(len(nos)),
        "animes_com_relacoes_coletadas": int(len(rels)),
        "animes_com_erro_definitivo": int(len(erros)),
        "erros_por_status": dict(Counter(str(v) for v in erros.values())),
        "relacoes_anime_anime_brutas": int(len(brutas)),
        "relacoes_para_manga_descartadas": int(n_para_manga),
        "relacoes_brutas_por_tipo": brutas["relacao"].value_counts().to_dict(),
        "destinos_fora_do_catalogo": int((~brutas["destino_no_catalogo"]).sum()),
        "tipos_usados_no_grafo": sorted(tipos),
        "nos": G.number_of_nodes(),
        "arestas": G.number_of_edges(),
        "componentes": int(len(comps)),
        "componentes_tamanho_1": int((tam == 1).sum()),
        "componentes_tamanho_2_ou_mais": int((tam >= 2).sum()),
        "animes_em_franquias_2_ou_mais": int(tam[tam >= 2].sum()),
        "maior_componente": {
            "tamanho": int(tam.iloc[0]) if len(tam) else 0,
            "raiz": franquias.iloc[0]["raiz_titulo"] if len(tam) else None,
        },
        "top10_franquias": franquias.head(10)[["tamanho", "raiz_titulo"]].to_dict("records"),
        "grau_medio": round(2 * G.number_of_edges() / max(G.number_of_nodes(), 1), 4),
        "animes_por_tipo": nos["tipo"].value_counts(dropna=False).to_dict(),
    }
    with open(f"{args.saida}/resumo.json", "w", encoding="utf-8") as f:
        json.dump(resumo, f, ensure_ascii=False, indent=2, default=str)
    print(json.dumps(resumo, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
