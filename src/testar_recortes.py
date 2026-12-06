"""Etapa 3: testa os recortes de config.py e mede o impacto de cada decisão.

Para as duas definições de franquia (amplo e estrito) mostra:
  - o funil do recorte de séries de TV;
  - quantas franquias de TV têm 2+ séries de TV;
  - o efeito de cada parâmetro de sensibilidade;
  - testes automáticos das regras de posição.
Saída: data/analysis/recortes.md

Uso (a partir da raiz do repositório):
    python src/testar_recortes.py
"""
import os

import pandas as pd

import config as cfg
import recortes as rc

linhas_md = []


def md(t=""):
    linhas_md.append(t)


def fm(x):
    return f"{int(x):,}".replace(",", ".")


def pct(a, b):
    return f"{100 * a / b:.1f}%".replace(".", ",") if b else "–"


def tabela(df):
    cab = [str(c) for c in df.columns]
    md("| " + " | ".join(cab) + " |")
    md("|" + "|".join("---" for _ in cab) + "|")
    for _, r in df.iterrows():
        md("| " + " | ".join(fm(v) if isinstance(v, (int, float)) and not isinstance(v, bool)
                             and float(v).is_integer() else str(v) for v in r) + " |")
    md()


def funil(nos):
    """Quantas séries sobram a cada filtro estrutural."""
    tv = nos[nos.tipo == cfg.TIPO_PRINCIPAL]
    dur_ok = tv.duracao_min >= cfg.DURACAO_MIN
    sem_dur_ok = tv.duracao_min.isna() & (tv.episodios >= cfg.EPISODIOS_MIN_SEM_DURACAO)
    t2 = tv[dur_ok | sem_dur_ok]
    t3 = t2[rc.data_ordenavel(t2.data_inicio).notna()]
    t4 = rc.marcar_series_tv(nos)
    return [
        ("entradas tipo TV", len(tv)),
        (f"duração >= {cfg.DURACAO_MIN} min (ou sem duração e >= {cfg.EPISODIOS_MIN_SEM_DURACAO} ep.)", len(t2)),
        ("com data_inicio (podem ser ordenadas)", len(t3)),
        (f"após política de conteúdo adulto (excluir_nsfw={cfg.EXCLUIR_NSFW})", len(t4)),
    ], tv, t2, t3


def resumo_cenario(nome, **kw):
    """Uma linha da tabela de sensibilidade."""
    nota_kw = {k: kw.pop(k) for k in ("scored_by_min",) if k in kw}
    versao = kw.pop("versao", "amplo")
    tv = rc.recorte_tv(versao, **kw)
    n_fr = tv.franquia_id.nunique()
    n2 = int((tv.groupby("franquia_id").size() >= 2).sum())
    tn = rc.com_nota(tv, **nota_kw)
    f, p = rc.pares_com_nota(tn)
    return {"cenário": nome, "séries TV": len(tv), "franquias TV": n_fr,
            "franquias com 2+ séries": n2, "séries com nota": len(tn),
            "franquias comparáveis": f, "pares (sequência vs 1ª)": p}


def testes(tv, versao):
    """Regras que o recorte precisa cumprir."""
    res = []
    g = tv.groupby("franquia_id")
    res.append(("posição 1 aparece uma vez por franquia", int((tv.posicao == 1).sum()) == g.ngroups))
    res.append(("posições consecutivas (1..n) em cada franquia",
                bool((g.posicao.max() == g.size()).all())))
    ordem_ok = all(
        list(x.data_ord) == sorted(x.data_ord)
        for _, x in tv.sort_values("posicao").groupby("franquia_id"))
    res.append(("datas não decrescentes ao longo da posição", ordem_ok))
    res.append(("n_tv bate com o nº de linhas da franquia", bool((tv.n_tv == tv.groupby("franquia_id").mal_id.transform("size")).all())))
    res.append(("todas são do tipo configurado", bool((tv.tipo == cfg.TIPO_PRINCIPAL).all())))
    res.append(("nenhum mal_id repetido", tv.mal_id.is_unique))
    # a posição não muda ao filtrar por nota
    tn = rc.com_nota(tv)
    comp = tv.set_index("mal_id").posicao.reindex(tn.mal_id).values
    res.append(("filtrar por nota não altera a posição", bool((comp == tn.posicao.values).all())))
    # toda nota usada é de fato maior que o corte
    res.append((f"toda nota usada tem scored_by >= {cfg.SCORED_BY_MIN}", bool((tn.scored_by >= cfg.SCORED_BY_MIN).all())))
    return [(nome, "OK" if ok else "**FALHA**") for nome, ok in res]


def main():
    md("# Recortes de análise")
    md()
    md("Gerado por `src/testar_recortes.py`. Todos os parâmetros vêm de `src/config.py`.")
    md()
    md("Regras: posição na franquia por `data_inicio` (datas incompletas completadas com o "
       "primeiro dia; desempate por `mal_id`), calculada **antes** de filtrar por nota. "
       "Séries de TV sem `data_inicio` ficam de fora porque não dá para ordená-las. "
       "A comparação de nota exige que a 1ª série da franquia tenha nota.")
    md()

    todos_testes = []
    for versao in cfg.VERSOES:
        nos = rc.carregar_nos(versao)
        md(f"## Definição de franquia: {versao}")
        md()
        tipos = cfg.TIPOS_AMPLO if versao == "amplo" else cfg.TIPOS_ESTRITO
        md(f"Tipos de relação: {', '.join(tipos)}. Nós: {fm(len(nos))}; "
           f"franquias: {fm(nos.franquia_id.nunique())}.")
        md()
        passos, tv0, t2, t3 = funil(nos)
        md("**Funil do recorte de séries de TV**")
        md()
        tabela(pd.DataFrame(passos, columns=["Passo", "Séries"]))
        tv = rc.recorte_tv(versao)

        md("**Adulto e status no recorte** (política atual: manter)")
        md()
        a = tv.nsfw.value_counts(dropna=False)
        s = tv.status.value_counts(dropna=False)
        md("- `nsfw`: " + ", ".join(f"{k}: {fm(v)}" for k, v in a.items()))
        c = tv.classificacao.value_counts(dropna=False)
        md("- `classificacao`: " + ", ".join(f"{k}: {fm(v)}" for k, v in c.items()))
        md("- `status`: " + ", ".join(f"{k}: {fm(v)}" for k, v in s.items()))
        md()

        md("**Franquias de TV por nº de séries de TV**")
        md()
        dist = tv.groupby("franquia_id").size().value_counts().sort_index()
        n_fr = int(dist.sum())
        faixas = {"1": int(dist.get(1, 0)), "2": int(dist.get(2, 0)), "3": int(dist.get(3, 0)),
                  "4": int(dist.get(4, 0)), "5 a 9": int(dist[(dist.index >= 5) & (dist.index <= 9)].sum()),
                  "10 ou mais": int(dist[dist.index >= 10].sum())}
        tabela(pd.DataFrame([(k, fm(v), pct(v, n_fr)) for k, v in faixas.items()],
                            columns=["Séries de TV na franquia", "Franquias", "%"]))
        n2 = n_fr - faixas["1"]
        md(f"Franquias de TV: {fm(n_fr)}; **com 2+ séries de TV: {fm(n2)}** "
           f"({pct(n2, n_fr)}); maior cadeia de TV: {int(dist.index.max())} séries.")
        md()
        md("Séries por posição (posição 5 em diante agrupada):")
        md()
        pos = tv.posicao.clip(upper=5).value_counts().sort_index()
        tabela(pd.DataFrame({"Posição": ["1", "2", "3", "4", "5+"],
                             "Séries": [fm(v) for v in pos.values],
                             "Com nota": [fm(((rc.com_nota(tv).posicao.clip(upper=5)) == p).sum())
                                          for p in pos.index]}))

        md("**Sensibilidade** (cada linha muda só um parâmetro em relação ao principal)")
        md()
        cen = [resumo_cenario("principal", versao=versao)]
        for sb in cfg.SENSIBILIDADE_SCORED_BY:
            cen.append(resumo_cenario(f"scored_by >= {sb}", versao=versao, scored_by_min=sb))
        cen.append(resumo_cenario(f"sem séries com < {cfg.MIN_EPISODIOS_SENSIB} episódios",
                                  versao=versao, min_episodios=cfg.MIN_EPISODIOS_SENSIB))
        cen.append(resumo_cenario(f"só franquias estreadas a partir de {cfg.ANO_MIN_FRANQUIA_SENSIB}",
                                  versao=versao, ano_min_franquia=cfg.ANO_MIN_FRANQUIA_SENSIB))
        cen.append(resumo_cenario("sem conteúdo adulto (classificação rx e r+)", versao=versao,
                                  excluir_nsfw=True))
        tabela(pd.DataFrame(cen))

        md("**Testes automáticos**")
        md()
        t = testes(tv, versao)
        tabela(pd.DataFrame(t, columns=["Regra", "Resultado"]))
        todos_testes += [r for _, r in t]

    os.makedirs(cfg.DIR_ANALISE, exist_ok=True)
    with open(f"{cfg.DIR_ANALISE}/recortes.md", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(linhas_md) + "\n")
    falhas = sum(1 for r in todos_testes if "FALHA" in r)
    print(f"gravado: {cfg.DIR_ANALISE}/recortes.md | testes: {len(todos_testes) - falhas} OK, {falhas} falhas")


if __name__ == "__main__":
    main()
