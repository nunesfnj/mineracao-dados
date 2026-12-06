"""Coleta metadados e relações de cada anime pela API oficial do MAL (v2).

Chamada: GET /anime/{id}?fields=...   (uma por anime; traz metadados e
related_anime, que já inclui o tipo da relação).

Descoberta de ids: parte de uma lista de ids semente (padrão: data/aod/nos.csv,
da base preliminar) e segue as relações (related_anime) para achar entradas que
não estavam na semente. Cada linha de data/raw/anime.jsonl é:
    {"mal_id": 1, "dados": {...resposta da API...}, "erro": null, "coletado_em": "..."}

Retomada: ids com sucesso ou 404 não são refeitos; falhas transitórias são
tentadas de novo na próxima execução.

Uso (a partir da raiz do repositório):
    python src/coletar_anime.py --limite 50      # teste rápido
    python src/coletar_anime.py                   # coleta completa
"""
import argparse
import csv
import json
import logging
import os
import time
from collections import deque
from datetime import datetime, timezone

from mal_client import MalClient, MalError

log = logging.getLogger("anime")

CAMPOS = ",".join([
    "id", "title", "alternative_titles", "start_date", "end_date", "mean", "rank",
    "popularity", "num_list_users", "num_scoring_users", "nsfw", "media_type",
    "status", "num_episodes", "start_season", "source", "average_episode_duration",
    "rating", "studios", "genres", "related_anime",
])


def ler_sementes(caminho):
    with open(caminho, encoding="utf-8", newline="") as f:
        return [int(r["mal_id"]) for r in csv.DictReader(f)]


def ler_registros(caminho):
    if not os.path.exists(caminho):
        return
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            linha = linha.strip()
            if linha:
                yield json.loads(linha)


def ids_relacionados(dados):
    return [r["node"]["id"] for r in (dados or {}).get("related_anime", [])
            if r.get("node", {}).get("id")]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sementes", default="data/aod/nos.csv")
    ap.add_argument("--saida", default="data/raw/anime.jsonl")
    ap.add_argument("--limite", type=int, default=None, help="máx. de ids (teste)")
    ap.add_argument("--intervalo", type=float, default=1.0,
                    help="segundos mínimos entre requisições")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    os.makedirs(os.path.dirname(args.saida) or ".", exist_ok=True)

    sementes = ler_sementes(args.sementes)
    concluidos, conhecidos = set(), set(sementes)
    for rec in ler_registros(args.saida):
        if rec.get("erro") is None:
            concluidos.add(rec["mal_id"])
            conhecidos.update(ids_relacionados(rec.get("dados")))
        elif rec["erro"] == 404:
            concluidos.add(rec["mal_id"])
    fila = deque(sorted(x for x in conhecidos if x not in concluidos))
    na_fila = set(fila)
    log.info("sementes: %d | conhecidos: %d | concluídos: %d | pendentes: %d",
             len(sementes), len(conhecidos), len(concluidos), len(fila))

    client = MalClient(min_interval=args.intervalo)
    t0 = time.monotonic()
    n_ok = n_err = k = 0
    with open(args.saida, "a", encoding="utf-8") as f:
        while fila and (not args.limite or k < args.limite):
            mal_id = fila.popleft()
            k += 1
            rec = {"mal_id": mal_id, "dados": None, "erro": None}
            try:
                rec["dados"] = client.get(f"/anime/{mal_id}", params={"fields": CAMPOS})
                n_ok += 1
                for novo in ids_relacionados(rec["dados"]):
                    if novo not in concluidos and novo not in na_fila and novo != mal_id:
                        fila.append(novo)
                        na_fila.add(novo)
                    conhecidos.add(novo)
            except MalError as e:
                rec["erro"] = e.status if e.status is not None else "rede"
                n_err += 1
                log.warning("mal_id %d: erro %s", mal_id, rec["erro"])
            if rec["erro"] in (None, 404):
                concluidos.add(mal_id)
            rec["coletado_em"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()

            if k % 200 == 0:
                el = time.monotonic() - t0
                eta_h = el / k * len(fila) / 3600
                log.info("%d feitos (ok=%d, erros=%d) | fila %d | ETA %.1f h",
                         k, n_ok, n_err, len(fila), eta_h)
    log.info("fim: ok=%d, erros=%d, fila restante=%d. Rode de novo para refazer "
             "falhas transitórias.", n_ok, n_err, len(fila))


if __name__ == "__main__":
    main()
