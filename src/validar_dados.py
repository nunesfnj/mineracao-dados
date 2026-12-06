"""Etapa 2: validação dos dados derivados (data/processed/).

Lê só data/processed/ (e data/aod/nos.csv, a semente da coleta). Não toca em
data/raw/ e não altera nenhum dado: apenas mede e relata.
Saída: data/analysis/validacao.md

Uso (a partir da raiz do repositório):
    python src/validar_dados.py
"""
import os
import re

import numpy as np
import pandas as pd

SEMENTE = "data/aod/nos.csv"

import config as cfg

MIN_SCORED_BY = cfg.SCORED_BY_VALIDACAO
ANO_MAX_PLAUSIVEL = cfg.ANO_MAX_PLAUSIVEL  # acima disso é anúncio futuro
ANO_MIN_PLAUSIVEL = cfg.ANO_MIN_PLAUSIVEL  # primeiros animes japoneses
PROCESSED = cfg.DIR_AMPLO
SAIDA = f"{cfg.DIR_ANALISE}/validacao.md"
TIPOS_NAO_NARRATIVOS = ["music", "cm", "pv"]
TIPOS_CURTOS = ["music", "cm", "pv", "special", "tv_special", "unknown"]

# Tipo de relação esperado no sentido contrário (convenção do MAL). Conferido nos
# dados: spin_off é quase sempre devolvido como spin_off (466 de 732) e só às vezes
# como parent_story (163), por isso os dois valem.
INVERSO = {
    "sequel": {"prequel"},
    "prequel": {"sequel"},
    "side_story": {"parent_story"},
    "spin_off": {"spin_off", "parent_story"},
    "parent_story": {"side_story", "spin_off"},
    "full_story": {"summary"},
    "summary": {"full_story"},
    "alternative_version": {"alternative_version"},
    "alternative_setting": {"alternative_setting"},
    "character": {"character"},
    "other": {"other"},
}

linhas_md = []


def md(texto=""):
    linhas_md.append(texto)


def tabela(df, indice=False):
    """DataFrame -> tabela markdown (sem depender de tabulate)."""
    if indice:
        df = df.reset_index()
    cab = [str(c) for c in df.columns]
    md("| " + " | ".join(cab) + " |")
    md("|" + "|".join("---" for _ in cab) + "|")
    for _, r in df.iterrows():
        cel = []
        for v in r:
            if isinstance(v, (float, np.floating)):
                cel.append("–" if pd.isna(v) else f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            else:
                cel.append(str(v).replace("|", "/"))
        md("| " + " | ".join(cel) + " |")
    md()


def pct(a, b):
    return f"{100 * a / b:.1f}%".replace(".", ",") if b else "–"


def fm(x):
    """Inteiro com ponto de milhar (formato brasileiro)."""
    return f"{int(x):,}".replace(",", ".")


def ok(cond):
    return "OK" if cond else "**FALHA**"


def main():
    nos = pd.read_csv(f"{PROCESSED}/nos.csv")
    ar = pd.read_csv(f"{PROCESSED}/arestas_franquia.csv")
    br = pd.read_csv(f"{PROCESSED}/arestas_brutas.csv")
    fr = pd.read_csv(f"{PROCESSED}/franquias.csv")
    semente = pd.read_csv(SEMENTE)
    N = len(nos)

    md("# Validação dos dados")
    md()
    md("Gerado por `src/validar_dados.py` a partir de `data/processed/`. "
       "Nada foi corrigido ou filtrado aqui: o script só mede.")
    md()
    md(f"- Nós: {fm(N)}; arestas do grafo: {fm(len(ar))}; relações brutas: {fm(len(br))}; "
       f"franquias: {fm(len(fr))}")
    md()

    # ------------------------------------------------------------------ 1
    md("## 1. Integridade do grafo")
    md()
    ids = set(nos.mal_id)
    grau_rec = (pd.concat([ar.no_a, ar.no_b]).value_counts()
                .reindex(nos.mal_id).fillna(0).astype(int).values)
    tam_rec = nos.groupby("franquia_id").size()
    tam_decl = fr.set_index("franquia_id").tamanho
    checks = [
        ("ids de nó únicos", nos.mal_id.is_unique),
        ("sem laços (aresta de um nó para ele mesmo)", int((ar.no_a == ar.no_b).sum()) == 0),
        ("sem arestas duplicadas", int(ar.duplicated(["no_a", "no_b"]).sum()) == 0),
        ("arestas gravadas com no_a < no_b (sem par invertido duplicado)", bool((ar.no_a < ar.no_b).all())),
        ("toda aresta tem os dois nós em nos.csv", bool(ar.no_a.isin(ids).all() and ar.no_b.isin(ids).all())),
        ("soma dos tamanhos das franquias = nº de nós", int(fr.tamanho.sum()) == N),
        ("tamanho_franquia de nos.csv bate com franquias.csv",
         bool((tam_rec.reindex(tam_decl.index) == tam_decl).all())),
        ("grau de nos.csv = grau recalculado pelas arestas", bool((grau_rec == nos.grau.values).all())),
        ("destinos das relações brutas todos presentes em nos.csv", bool(br.destino.isin(ids).all())),
    ]
    tabela(pd.DataFrame([(d, ok(c)) for d, c in checks], columns=["Checagem", "Resultado"]))

    # ------------------------------------------------------------------ 2
    md("## 2. Simetria das relações brutas")
    md()
    md("Para cada relação A→B, procura-se B→A. \"Qualquer tipo\" aceita qualquer relação de volta; "
       "\"tipo esperado\" exige o inverso da convenção do MAL (sequel↔prequel, "
       "side_story/spin_off↔parent_story, full_story↔summary; os demais são simétricos).")
    md()
    pares = {}
    for o, d, r in br[["origem", "destino", "relacao"]].itertuples(index=False):
        pares.setdefault((o, d), set()).add(r)
    linhas = []
    for tipo, g in br.groupby("relacao"):
        n = len(g)
        sem_volta = com_inverso = 0
        for o, d in zip(g.origem, g.destino):
            volta = pares.get((d, o), set())
            if not volta:
                sem_volta += 1
            if volta & INVERSO.get(tipo, set()):
                com_inverso += 1
        linhas.append({"relacao": tipo, "n": n, "sem_volta": sem_volta,
                       "assimetria_qualquer_tipo": pct(sem_volta, n),
                       "sem_tipo_esperado": n - com_inverso,
                       "assimetria_tipo_esperado": pct(n - com_inverso, n)})
    sim = pd.DataFrame(linhas).sort_values("n", ascending=False)
    tabela(sim)
    tot = len(br)
    tot_sem = int(sim.sem_volta.sum())
    md(f"Total: {fm(tot_sem)} de {fm(tot)} relações ({pct(tot_sem, tot)}) não têm volta em nenhum tipo.")
    md()
    # no grafo (não dirigido) a assimetria some, porque A→B ou B→A já cria a aresta
    sel = br[br.relacao.isin(["sequel", "prequel", "side_story", "parent_story", "spin_off",
                              "alternative_version", "alternative_setting", "full_story", "summary"])]
    so_uma_direcao = sum(1 for o, d in zip(sel.origem, sel.destino) if (d, o) not in pares)
    md(f"Entre as relações de franquia (9 tipos), {fm(so_uma_direcao)} existem em uma só direção; "
       "no grafo não dirigido elas viram aresta mesmo assim, o que é o comportamento desejado. "
       "Isso vai para as limitações (relações curadas manualmente).")
    md()

    # ------------------------------------------------------------------ 3
    md("## 3. Valores faltantes")
    md()
    md("Atenção: `episodios`, `scored_by`, `members` e `popularity` vêm como inteiros, "
       "e o valor **0 significa \"sem dado\"** (a API devolve 0). Aqui o 0 é contado como faltante.")
    md()
    falt = {
        "score (sem nota)": nos.score.isna(),
        "data_inicio ausente": nos.data_inicio.isna(),
        "duracao_min ausente": nos.duracao_min.isna(),
        "tipo ausente": nos.tipo.isna(),
        "ano ausente": nos.ano.isna(),
        "episodios = 0 (desconhecido)": nos.episodios == 0,
        "scored_by = 0": nos.scored_by == 0,
        "members = 0": nos.members == 0,
        "fonte ausente": nos.fonte.isna(),
        "classificacao ausente": nos.classificacao.isna(),
        "estudios vazio": nos.estudios.isna(),
    }
    tabela(pd.DataFrame([(k, int(v.sum()), pct(v.sum(), N)) for k, v in falt.items()],
                        columns=["Campo", "N", "% dos nós"]))
    pouco = nos.scored_by < MIN_SCORED_BY
    md(f"- Nós com `scored_by < {MIN_SCORED_BY}`: **{fm(pouco.sum())}** "
       f"({pct(pouco.sum(), N)}). Esses nós **não devem entrar** nas comparações de nota.")
    com_nota = nos.score.notna()
    sem_nota_sb = nos[~com_nota]
    min_sb = int(nos[com_nota].scored_by.min())
    md(f"- Nós com nota mas `scored_by < {MIN_SCORED_BY}`: {fm((com_nota & pouco).sum())}. "
       f"**A menor `scored_by` entre os nós com nota é {min_sb}**: a API só devolve a nota média "
       "(`mean`) quando há mais de 100 avaliadores. Logo, o corte `scored_by >= 50` não elimina "
       "nenhum nó que já tenha nota; o que restringe de fato são os cortes mais altos (500, 1000).")
    md(f"- Nós sem nota: {fm(len(sem_nota_sb))}; destes, {fm((sem_nota_sb.scored_by >= MIN_SCORED_BY).sum())} "
       f"têm `scored_by >= {MIN_SCORED_BY}` e {fm((sem_nota_sb.scored_by > 100).sum())} têm `scored_by > 100` "
       "mesmo assim sem `mean` (a API omite a nota por critério próprio). Para as comparações de nota, "
       "vale `score` não nulo.")
    md()
    md("Faltantes por tipo (recorte de interesse, séries de TV):")
    md()
    tv = nos[nos.tipo == "tv"]
    tabela(pd.DataFrame([
        ("séries de TV", len(tv)),
        ("sem nota", int(tv.score.isna().sum())),
        (f"scored_by < {MIN_SCORED_BY}", int((tv.scored_by < MIN_SCORED_BY).sum())),
        ("sem duracao_min", int(tv.duracao_min.isna().sum())),
        ("sem data_inicio", int(tv.data_inicio.isna().sum())),
        ("episodios = 0", int((tv.episodios == 0).sum())),
    ], columns=["TV", "N"]))
    md("Campos sempre vazios na API v2: " + ", ".join(
        f"`{c}`" for c in ["favorites", "temas", "demografia"] if nos[c].isna().all()) + ".")
    md()

    # ------------------------------------------------------------------ 4
    md("## 4. Entradas que não são anime narrativo")
    md()
    por_tipo = nos.tipo.value_counts(dropna=False)
    iso = nos[nos.tamanho_franquia == 1].tipo.value_counts(dropna=False)
    t = pd.DataFrame({"n": por_tipo, "pct": [pct(v, N) for v in por_tipo],
                      "isolados": iso.reindex(por_tipo.index).fillna(0).astype(int)})
    t["% isolados do tipo"] = [pct(a, b) for a, b in zip(t.isolados, t.n)]
    tabela(t, indice=True)
    n_iso = int((nos.tamanho_franquia == 1).sum())
    nn = int(nos[nos.tamanho_franquia == 1].tipo.isin(TIPOS_NAO_NARRATIVOS).sum())
    cur = int(nos[nos.tamanho_franquia == 1].tipo.isin(TIPOS_CURTOS).sum())
    md(f"Dos {fm(n_iso)} nós isolados, {fm(nn)} ({pct(nn, n_iso)}) são `music`/`cm`/`pv` e {fm(cur)} "
       f"({pct(cur, n_iso)}) são de algum tipo curto/auxiliar ({', '.join(TIPOS_CURTOS)}). "
       "Esses tipos inflam o número de franquias de tamanho 1.")
    md()

    # ------------------------------------------------------------------ 5
    md("## 5. Franquias gigantes")
    md()
    top = fr.head(10).copy()
    comp = nos.groupby(["franquia_id", "tipo"]).size().unstack(fill_value=0)
    top = top.join(comp[[c for c in ["tv", "movie", "ova", "ona", "special", "tv_special", "music", "cm", "pv"]
                         if c in comp.columns]], on="franquia_id")
    top["%_TV"] = [pct(a, b) for a, b in zip(top.get("tv", 0), top.tamanho)]
    tabela(top[["franquia_id", "tamanho", "raiz_titulo", "primeiro_lancamento", "ultimo_lancamento"]
               + [c for c in top.columns if c in comp.columns] + ["%_TV"]])

    empat = fr[fr.tamanho == fr.tamanho.iloc[0]]
    md(f"Componentes com o tamanho máximo ({int(fr.tamanho.iloc[0])}): "
       + ", ".join(f"id {r.franquia_id} ({r.raiz_titulo})" for r in empat.itertuples()) + ".")
    if len(empat) >= 2:
        a, b = empat.franquia_id.iloc[0], empat.franquia_id.iloc[1]
        ma = set(nos[nos.franquia_id == a].mal_id)
        mb = set(nos[nos.franquia_id == b].mal_id)
        ta = set(nos[nos.franquia_id == a].titulo)
        tb = set(nos[nos.franquia_id == b].titulo)
        md(f"Conferência: os dois componentes têm {len(ma & mb)} ids em comum e "
           f"{len(ta & tb)} títulos em comum (se ambos forem 0, é coincidência de tamanho, "
           "não duplicação).")
    md()
    gig = fr[fr.tamanho >= 50].franquia_id
    sub = nos[nos.franquia_id.isin(gig)]
    md(f"Franquias com 50+ nós: {len(gig)}; elas têm {fm(len(sub))} nós, dos quais "
       f"{pct((sub.tipo == 'tv').sum(), len(sub))} são TV e "
       f"{pct(sub.tipo.isin(['movie', 'special', 'tv_special', 'ova']).sum(), len(sub))} são filme/especial/OVA.")
    md("Franquias longas de crianças (Doraemon, Anpanman, Pokémon, Precure) são grandes por "
       "acumularem muitos filmes e especiais ligados por `parent_story`/`side_story`; isso não é erro, "
       "mas pesa em análises por posição na cadeia.")
    md()

    # ------------------------------------------------------------------ 6
    md("## 6. Datas")
    md()
    ano = nos.ano
    fut = nos[ano > ANO_MAX_PLAUSIVEL]
    md(f"- `ano` > {ANO_MAX_PLAUSIVEL}: {len(fut)} nós. Por status: "
       + ", ".join(f"{k}: {v}" for k, v in fut.status.value_counts(dropna=False).items()) + ".")
    if len(fut):
        md(f"  Anos presentes: {', '.join(str(int(a)) for a in sorted(fut.ano.unique()))}; "
           "são anúncios futuros (`not_yet_aired`), não erro.")
    md(f"- `ano` < {ANO_MIN_PLAUSIVEL}: {int((ano < ANO_MIN_PLAUSIVEL).sum())}.")
    md(f"- `data_inicio` ausente: {fm(nos.data_inicio.isna().sum())} ({pct(nos.data_inicio.isna().sum(), N)}).")
    comp_len = nos.data_inicio.dropna().str.len()
    md(f"- `data_inicio` incompleta: só ano ({fm((comp_len == 4).sum())}) ou ano-mês "
       f"({fm((comp_len == 7).sum())}); a ordem dentro da franquia fica ambígua nesses casos.")
    md()

    # empates na data dentro de uma franquia (ordem da "1ª temporada")
    md("Ambiguidade da ordem na franquia (ordenação por `data_inicio`):")
    md()
    linhas = []
    for nome, base in [("todas as entradas", nos),
                       ("só séries de TV", nos[nos.tipo == "tv"])]:
        b = base.dropna(subset=["data_inicio"])
        tam = b.groupby("franquia_id").size()
        b = b[b.franquia_id.isin(tam[tam >= 2].index)]  # só onde a ordem importa
        primeira = b.groupby("franquia_id").data_inicio.transform("min")
        empate = b[b.data_inicio == primeira].groupby("franquia_id").size()
        parcial = b[(b.data_inicio == primeira) & (b.data_inicio.str.len() < 10)]
        linhas.append({"recorte": nome, "franquias com 2+ entradas datadas": b.franquia_id.nunique(),
                       "empate na 1ª data": int((empate > 1).sum()),
                       "1ª data incompleta": int(parcial.franquia_id.nunique())})
    tabela(pd.DataFrame(linhas))
    md("Empates e datas incompletas exigem desempate (ex.: `mal_id`); a Etapa 3 registra a regra. "
       "Além disso, o MAL pode dividir uma temporada em \"Part 1/Part 2\" e cadastrar recaps, "
       "o que também desloca a posição.")
    md()

    # ------------------------------------------------------------------ 7
    md("## 7. Cobertura da coleta")
    md()
    s = set(semente.mal_id)
    novos = ids - s
    perdidos = s - ids
    md(f"- Semente (anime-offline-database, versão de 04/07/2026): {fm(len(s))} ids.")
    md(f"- Coletados: {fm(N)} ids; descobertos pelas relações (fora da semente): "
       f"**{fm(len(novos))}**; ids da semente sem dado (erro 404): **{fm(len(perdidos))}**.")
    md("- Esses ids sem dado são, em geral, entradas removidas do MAL desde a versão da base "
       "preliminar; a lista abaixo permite conferir à mão.")
    md()
    if perdidos:
        ap = semente[semente.mal_id.isin(perdidos)].sort_values("mal_id")
        md(f"IDs sem dado ({len(ap)}): " + ", ".join(str(i) for i in ap.mal_id))
        md()
        md("Tipos desses ids na base preliminar: " + ", ".join(
            f"{k}: {v}" for k, v in ap.tipo.value_counts().items()) + ".")
        md()
    if novos:
        nn_ = nos[nos.mal_id.isin(novos)]
        md(f"Animes descobertos pelas relações ({len(nn_)}): por tipo, "
           + ", ".join(f"{k}: {v}" for k, v in nn_.tipo.value_counts().items())
           + f"; ano mínimo/máximo: {int(nn_.ano.min())}/{int(nn_.ano.max())}.")
        md()

    # ------------------------------------------------------------------ 8
    md("## 8. Retrato do dia")
    md()
    md("`score`, `scored_by` e `members` são os valores do dia da coleta (08–09/11/2026), "
       "não da época do lançamento. Consequências para a análise:")
    md()
    md("- obras antigas tiveram mais tempo para acumular membros e avaliadores;")
    md("- obras em exibição (`currently_airing`) ainda não estabilizaram;")
    md("- `members` inclui quem só marcou \"planeja assistir\".")
    md()
    st = nos.status.value_counts(dropna=False)
    tabela(pd.DataFrame({"n": st, "pct": [pct(v, N) for v in st]}), indice=True)
    airing = nos[(nos.status == "currently_airing")]
    md(f"Entradas em exibição na coleta: {fm(len(airing))}. A Etapa 3 deve decidir se as exclui "
       "das comparações de nota.")
    md()

    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    with open(SAIDA, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(linhas_md) + "\n")
    print(f"gravado: {SAIDA} ({len(linhas_md)} linhas)")


if __name__ == "__main__":
    main()
