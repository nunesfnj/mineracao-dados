"""Etapa 5: sequências são mais bem avaliadas? Qualidade ou viés de sobrevivência?

Usa o recorte de séries de TV (config.py / recortes.py) nas duas definições de
franquia (amplo e estrito) e produz:
    1. nota média por posição na franquia (comparação ingênua);
    2. diferença pareada sequência - 1ª série, dentro da mesma franquia;
    3. viés de sobrevivência (parte 1): chance de a 1ª série ganhar sequência segundo a nota;
    4. viés de sobrevivência (parte 2): evolução do público ao longo da cadeia;
    5. sensibilidade, regressão à média, efeito de época e casos de ilustração.

Saídas: data/analysis/resultados.md, resultados.json, sobrevivencia_*.csv e
figuras/sobrev_*.png. Os resultados mostram associações; não provam o mecanismo.

Uso (a partir da raiz do repositório):
    python src/analise_sobrevivencia.py
"""
import json
import os
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from matplotlib.ticker import FuncFormatter
from scipy import stats
from statsmodels.stats.proportion import proportion_confint

import config as cfg
import recortes as rc

warnings.filterwarnings("ignore")
VERSOES = ["amplo", "estrito"]
ROT = {"amplo": "Amplo (9 tipos)", "estrito": "Estrito (sequel/prequel)"}
COR = {"amplo": "#1f77b4", "estrito": "#d62728"}
POS_ROT = {1: "1ª", 2: "2ª", 3: "3ª", 4: "4ª", 5: "5ª ou mais"}
linhas_md = []
RES = {}
CSV = {}


# ------------------------------------------------------------------ utilidades
def md(t=""):
    linhas_md.append(t)


def fm(x):
    return f"{int(x):,}".replace(",", ".")


def ff(x, casas=2, sinal=False):
    if x is None or (isinstance(x, (float, np.floating)) and np.isnan(x)):
        return "–"
    if abs(x) < 0.5 * 10 ** (-casas):  # evita "-0,000"
        x = 0.0
    s = f"{x:+.{casas}f}" if sinal else f"{x:.{casas}f}"
    return s.replace(".", ",")


def ic(lo, hi, casas=2):
    return f"[{ff(lo, casas)}; {ff(hi, casas)}]"


def pval(p):
    if p is None or np.isnan(p):
        return "–"
    return "< 0,001" if p < 0.001 else ff(p, 3)


def ptxt(p):
    """'p < 0,001' ou 'p = 0,123'."""
    v = pval(p)
    return f"p {v}" if v.startswith("<") else f"p = {v}"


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


def salvar(fig, nome):
    os.makedirs(cfg.DIR_FIGURAS, exist_ok=True)
    caminho = f"{cfg.DIR_FIGURAS}/{nome}"
    fig.savefig(caminho, dpi=cfg.DPI_FIGURAS, bbox_inches="tight")
    plt.close(fig)
    return caminho


def sinal_ic(lo, hi):
    """Descreve o IC em relação a zero."""
    if lo > 0:
        return "positiva, IC exclui zero"
    if hi < 0:
        return "negativa, IC exclui zero"
    return "IC inclui zero"


# ----------------------------------------------------------------- estatística
RNG = np.random.default_rng(cfg.SEMENTE)


def boot_ci(x, stat=np.mean, n=None, nivel=None):
    """IC percentil por bootstrap (semente fixa em RNG, avançando a cada chamada)."""
    x = np.asarray(x, dtype=float)
    n = n or cfg.N_BOOTSTRAP
    nivel = nivel or cfg.NIVEL_CONFIANCA
    if len(x) < 2:
        return np.nan, np.nan
    vals = np.empty(n)
    bloco = max(1, int(2_000_000 // len(x)))  # limita a memória
    i = 0
    while i < n:
        k = min(bloco, n - i)
        idx = RNG.integers(0, len(x), size=(k, len(x)))
        vals[i:i + k] = stat(x[idx], axis=1)
        i += k
    a = (1 - nivel) / 2
    return float(np.quantile(vals, a)), float(np.quantile(vals, 1 - a))


def wilcoxon_p(x):
    x = np.asarray(x, dtype=float)
    x = x[~np.isnan(x)]
    if len(x) < 10 or np.all(x == 0):
        return np.nan
    try:
        return float(stats.wilcoxon(x, zero_method="wilcox").pvalue)
    except Exception:
        return np.nan


# ------------------------------------------------------------------ montagem
def cenario(versao, scored_by_min=None, min_episodios=None, excluir_nsfw=None,
            ano_min_franquia=None):
    """Séries de TV com posição (tv) e as que têm nota válida (tn)."""
    tv = rc.recorte_tv(versao, ano_min_franquia=ano_min_franquia,
                       min_episodios=min_episodios, excluir_nsfw=excluir_nsfw)
    tn = rc.com_nota(tv, scored_by_min=scored_by_min)
    return tv, tn


def pares(tn):
    """Cada sequência (posição > 1) com nota, ao lado da 1ª série da franquia (com nota)."""
    base = tn[tn.posicao == 1].set_index("franquia_id")[["mal_id", "titulo", "score", "members", "scored_by", "ano"]]
    seq = tn[tn.posicao > 1].join(base, on="franquia_id", rsuffix="_1", how="inner")
    seq["dif"] = seq.score - seq.score_1
    seq["pos_b"] = seq.posicao.clip(upper=5)
    return seq


def resumo_dif(x):
    x = np.asarray(x, dtype=float)
    lo, hi = boot_ci(x)
    return {"n": len(x), "media": float(np.mean(x)), "ic_lo": lo, "ic_hi": hi,
            "mediana": float(np.median(x)), "p_wilcoxon": wilcoxon_p(x),
            "prop_positiva": float(np.mean(x > 0))}


def dif_por_posicao(par):
    """Diferença pareada por posição. Na posição 5+ há várias séries por franquia:
    usa-se a média dentro da franquia para manter as observações independentes."""
    out = []
    for pb in [2, 3, 4, 5]:
        g = par[par.pos_b == pb]
        x = g.dif.values if pb < 5 else g.groupby("franquia_id").dif.mean().values
        if len(x) >= 2:
            out.append({"posicao": pb, **resumo_dif(x)})
    return pd.DataFrame(out)


# ----------------------------------------------------- (3) chance de sequência
def agrupa_top(s, k, vazio):
    s = s.fillna(vazio)
    top = s.value_counts().index[:k]
    return s.where(s.isin(top), "outro")


def base_sequencia(tv, scored_by_min=None):
    sb = cfg.SCORED_BY_MIN if scored_by_min is None else scored_by_min
    p = tv[tv.posicao == 1].copy()
    p = p[p.score.notna() & (p.scored_by >= sb) & p.status.isin(cfg.STATUS_PARA_NOTA)
          & (p.ano <= cfg.ANO_MAX_PARA_SEQUENCIA) & (p.members > 0)]
    p["y"] = (p.n_tv >= 2).astype(int)
    p["ano_c"] = p.ano - 2000
    p["log_membros"] = np.log10(p.members)
    p["fonte_g"] = agrupa_top(p.fonte, cfg.N_FONTES_TOP, "desconhecida")
    est = p.estudios.str.split("|").str[0] if "estudios" in p else pd.Series(index=p.index, dtype=str)
    p["estudio_g"] = agrupa_top(est, cfg.N_ESTUDIOS_TOP, "desconhecido")
    return p


def logit_sequencia(p):
    """Regressão logística: ganhar sequência ~ nota + controles. M1 sem membros
    (membros é posterior à decisão de fazer a sequência); M2 acrescenta log10(membros)."""
    out = {"n": len(p), "eventos": int(p.y.sum())}
    for nome, formula in [("M1", "y ~ score + ano_c + C(fonte_g) + C(estudio_g)"),
                          ("M2", "y ~ score + log_membros + ano_c + C(fonte_g) + C(estudio_g)")]:
        try:
            r = smf.logit(formula, data=p).fit(disp=0, maxiter=300)
            ci = r.conf_int()
            out[nome] = {"or_score": float(np.exp(r.params["score"])),
                         "lo": float(np.exp(ci.loc["score", 0])), "hi": float(np.exp(ci.loc["score", 1])),
                         "p": float(r.pvalues["score"]), "ok": bool(r.mle_retvals.get("converged", True))}
            if nome == "M2":
                out[nome].update({"or_membros": float(np.exp(r.params["log_membros"])),
                                  "lo_m": float(np.exp(ci.loc["log_membros", 0])),
                                  "hi_m": float(np.exp(ci.loc["log_membros", 1])),
                                  "p_m": float(r.pvalues["log_membros"])})
        except Exception as e:
            out[nome] = {"erro": str(e)[:80]}
    return out


FAIXAS = [(0, 6.0, "< 6,0"), (6.0, 6.5, "6,0–6,5"), (6.5, 7.0, "6,5–7,0"), (7.0, 7.5, "7,0–7,5"),
          (7.5, 8.0, "7,5–8,0"), (8.0, 99, "≥ 8,0")]


def chance_por_faixa(p):
    linhas = []
    for lo, hi, rot in FAIXAS:
        g = p[(p.score >= lo) & (p.score < hi)]
        if len(g) == 0:
            continue
        k, n = int(g.y.sum()), len(g)
        a, b = proportion_confint(k, n, method="wilson")
        linhas.append({"faixa": rot, "n": n, "com_sequencia": k, "prop": k / n, "lo": a, "hi": b})
    return pd.DataFrame(linhas)


# ------------------------------------------------------------- (4) audiência
def transicoes_audiencia(tv):
    """Pares de séries consecutivas na cadeia (posição k e k+1), só séries encerradas
    com membros e avaliadores. Não exige nota."""
    t = tv[tv.status.isin(cfg.STATUS_PARA_NOTA) & (tv.members > 0) & (tv.scored_by > 0)].copy()
    t["taxa"] = t.scored_by / t.members
    prox = t[["franquia_id", "posicao", "members", "scored_by", "taxa"]].copy()
    prox["posicao"] -= 1
    m = t.merge(prox, on=["franquia_id", "posicao"], suffixes=("", "_n"))
    m["r_membros"] = m.members_n / m.members
    m["r_avaliadores"] = m.scored_by_n / m.scored_by
    m["r_taxa"] = m.taxa_n / m.taxa
    m["trans"] = m.posicao.clip(upper=4)
    return t, m


def resumo_audiencia(m):
    linhas = []
    rot = {1: "1ª → 2ª", 2: "2ª → 3ª", 3: "3ª → 4ª", 4: "4ª em diante"}
    for k in [1, 2, 3, 4]:
        g = m[m.trans == k]
        if k == 4:  # várias transições por franquia: mediana dentro da franquia
            agg = g.groupby("franquia_id")[["r_membros", "r_avaliadores", "r_taxa"]].median()
        else:
            agg = g.set_index("franquia_id")[["r_membros", "r_avaliadores", "r_taxa"]]
        if len(agg) < 5:
            continue
        lin = {"transicao": rot[k], "n": len(agg)}
        for c, nome in [("r_membros", "membros"), ("r_avaliadores", "avaliadores"), ("r_taxa", "taxa")]:
            lo, hi = boot_ci(agg[c].values, np.median)
            lin[f"{nome}_med"], lin[f"{nome}_lo"], lin[f"{nome}_hi"] = float(agg[c].median()), lo, hi
        lin["prop_membros_menor"] = float((agg.r_membros < 1).mean())
        linhas.append(lin)
    return pd.DataFrame(linhas)


def taxa_por_posicao(t):
    linhas = []
    for pb in [1, 2, 3, 4, 5]:
        g = t[t.posicao.clip(upper=5) == pb]
        x = g.taxa.values
        lo, hi = boot_ci(x, np.median)
        linhas.append({"posicao": pb, "n": len(x), "mediana": float(np.median(x)), "lo": lo, "hi": hi})
    return pd.DataFrame(linhas)


# --------------------------------------------------------- viés e confusões
def regressao_a_media(par2):
    """Diferença (2ª − 1ª) por quartil da nota da 1ª série, e inclinações."""
    q = pd.qcut(par2.score_1, 4, labels=False, duplicates="drop")
    linhas = []
    for k in sorted(q.unique()):
        g = par2[q == k]
        lo, hi = boot_ci(g.dif.values)
        linhas.append({"quartil": int(k) + 1, "nota_1a_min": g.score_1.min(), "nota_1a_max": g.score_1.max(),
                       "n": len(g), "dif_media": g.dif.mean(), "lo": lo, "hi": hi})
    r1 = smf.ols("dif ~ score_1", data=par2).fit()
    r2 = smf.ols("score ~ score_1", data=par2).fit()
    inc = {"dif_sobre_nota1": float(r1.params["score_1"]), "dif_p": float(r1.pvalues["score_1"]),
           "dif_lo": float(r1.conf_int().loc["score_1", 0]), "dif_hi": float(r1.conf_int().loc["score_1", 1]),
           "inclinacao_nota2_sobre_nota1": float(r2.params["score_1"]),
           "incl_lo": float(r2.conf_int().loc["score_1", 0]), "incl_hi": float(r2.conf_int().loc["score_1", 1])}
    return pd.DataFrame(linhas), inc


def por_epoca(par2, trans1):
    """Efeito de época: diferença pareada e razão de membros por faixa de ano da 1ª série."""
    cortes = [(0, 2005, "até 2005"), (2006, 2012, "2006–2012"), (2013, 2019, "2013–2019"), (2020, 9999, "2020 em diante")]
    linhas = []
    for lo, hi, rot in cortes:
        g = par2[(par2.ano_1 >= lo) & (par2.ano_1 <= hi)]
        h = trans1.merge(par2[["franquia_id"]], on="franquia_id") if False else trans1
        h = h[(h.ano >= lo) & (h.ano <= hi)]
        d = resumo_dif(g.dif.values) if len(g) >= 5 else None
        rm = float(h.r_membros.median()) if len(h) else np.nan
        linhas.append({"epoca": rot, "n_pares_nota": len(g), "dif_media": d["media"] if d else np.nan,
                       "lo": d["ic_lo"] if d else np.nan, "hi": d["ic_hi"] if d else np.nan,
                       "n_pares_publico": len(h), "razao_membros_med": rm})
    return pd.DataFrame(linhas)


def casos(par2, versao):
    """Franquias famosas (1ª série com muitos membros) em que a 2ª é melhor/pior."""
    g = par2[par2.members_1 >= cfg.CASOS_MIN_MEMBERS].sort_values("dif")
    cols = ["titulo_1", "score_1", "members_1", "titulo", "score", "members", "dif"]
    melhores = g.tail(cfg.N_CASOS).iloc[::-1][cols]
    piores = g.head(cfg.N_CASOS)[cols]
    return melhores, piores, len(g)


# ---------------------------------------------------------------- execução
def sensibilidade(versao):
    """Estatísticas-chave para cada cenário (muda um parâmetro por vez)."""
    cen = [("principal", {})]
    for sb in cfg.SENSIBILIDADE_SCORED_BY:
        cen.append((f"scored_by >= {sb}", {"scored_by_min": sb}))
    cen += [(f"sem séries com < {cfg.MIN_EPISODIOS_SENSIB} episódios", {"min_episodios": cfg.MIN_EPISODIOS_SENSIB}),
            ("sem conteúdo adulto (rx e r+)", {"excluir_nsfw": True}),
            (f"só franquias estreadas a partir de {cfg.ANO_MIN_FRANQUIA_SENSIB}",
             {"ano_min_franquia": cfg.ANO_MIN_FRANQUIA_SENSIB})]
    linhas = []
    for nome, kw in cen:
        tv, tn = cenario(versao, **kw)
        par = pares(tn)
        p2 = par[par.posicao == 2]
        d = resumo_dif(p2.dif.values) if len(p2) >= 5 else None
        lg = logit_sequencia(base_sequencia(tv, kw.get("scored_by_min")))
        _, m = transicoes_audiencia(tv)
        g1 = m[m.posicao == 1]
        lo, hi = boot_ci(g1.r_membros.values, np.median) if len(g1) >= 5 else (np.nan, np.nan)
        m1 = lg.get("M1", {})
        linhas.append({"cenario": nome, "n_pares_2a": len(p2),
                       "dif_mediana": d["mediana"] if d else np.nan,
                       "dif_media": d["media"] if d else np.nan, "dif_lo": d["ic_lo"] if d else np.nan,
                       "dif_hi": d["ic_hi"] if d else np.nan, "dif_p": d["p_wilcoxon"] if d else np.nan,
                       "n_logit": lg["n"], "or_nota": m1.get("or_score", np.nan), "or_lo": m1.get("lo", np.nan),
                       "or_hi": m1.get("hi", np.nan), "razao_membros_med": float(g1.r_membros.median()) if len(g1) else np.nan,
                       "razao_lo": lo, "razao_hi": hi})
    return pd.DataFrame(linhas)


def figuras(R):
    # 1. nota por posição
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    for i, v in enumerate(VERSOES):
        t = R[v]["naive"]
        x = t.posicao.values + (i - 0.5) * 0.12
        ax.errorbar(x, t.media, yerr=[t.media - t.lo, t.hi - t.media], fmt="o", color=COR[v],
                    capsize=3, label=ROT[v])
    ax.set_xticks([1, 2, 3, 4, 5]); ax.set_xticklabels([POS_ROT[i] for i in range(1, 6)])
    ax.set_xlabel("Posição da série de TV na franquia (por data de estreia)")
    ax.set_ylabel("Nota média (MAL) com IC de 95%"); ax.set_title("Nota média por posição na franquia")
    fmt_eixo(ax); ax.legend(); ax.grid(alpha=0.3)
    f1 = salvar(fig, "sobrev_score_por_posicao.png")
    # 2. diferença pareada
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    for i, v in enumerate(VERSOES):
        t = R[v]["dif"]
        x = t.posicao.values + (i - 0.5) * 0.12
        ax.errorbar(x, t.media, yerr=[t.media - t.ic_lo, t.ic_hi - t.media], fmt="o", color=COR[v],
                    capsize=3, label=ROT[v])
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xticks([2, 3, 4, 5]); ax.set_xticklabels([POS_ROT[i] for i in range(2, 6)])
    ax.set_xlabel("Posição da sequência"); ax.set_ylabel("Nota da sequência − nota da 1ª (pontos)")
    ax.set_title("Diferença pareada dentro da mesma franquia (IC 95%)"); fmt_eixo(ax); ax.legend(); ax.grid(alpha=0.3)
    f2 = salvar(fig, "sobrev_diferenca_pareada.png")
    # 3. chance de sequência
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
    for a, v in zip(ax, VERSOES):
        t = R[v]["faixas"]
        a.errorbar(range(len(t)), 100 * t.prop, yerr=[100 * (t.prop - t.lo), 100 * (t.hi - t.prop)],
                   fmt="o-", color=COR[v], capsize=3)
        for i, (n, k) in enumerate(zip(t.n, t.com_sequencia)):
            a.annotate(f"{k}/{n}", (i, 100 * t.prop.iloc[i]), textcoords="offset points", xytext=(0, 9),
                       ha="center", fontsize=7)
        a.set_xticks(range(len(t))); a.set_xticklabels(t.faixa, fontsize=8)
        a.set_xlabel("Nota da 1ª série"); a.set_title(ROT[v]); a.grid(alpha=0.3)
    ax[0].set_ylabel("% de 1ªs séries que ganharam sequência (IC 95%)")
    fig.suptitle(f"Chance de ganhar sequência segundo a nota (1ªs séries estreadas até {cfg.ANO_MAX_PARA_SEQUENCIA})")
    f3 = salvar(fig, "sobrev_chance_sequencia.png")
    # 4. audiência
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
    for i, v in enumerate(VERSOES):
        t = R[v]["audiencia"]
        x = np.arange(len(t)) + (i - 0.5) * 0.15
        ax[0].errorbar(x, t.membros_med, yerr=[t.membros_med - t.membros_lo, t.membros_hi - t.membros_med],
                       fmt="o", color=COR[v], capsize=3, label=ROT[v])
        tp = R[v]["taxa"]
        ax[1].errorbar(tp.posicao + (i - 0.5) * 0.12, 100 * tp.mediana,
                       yerr=[100 * (tp.mediana - tp.lo), 100 * (tp.hi - tp.mediana)], fmt="o", color=COR[v],
                       capsize=3, label=ROT[v])
    t0 = R["estrito"]["audiencia"]
    ax[0].axhline(1, color="k", lw=0.8); ax[0].set_xticks(range(len(t0))); ax[0].set_xticklabels(t0.transicao, fontsize=8)
    ax[0].set_ylabel("Razão de membros (posição seguinte ÷ anterior), mediana"); ax[0].set_title("O público encolhe ao longo da cadeia?")
    fmt_eixo(ax[0]); ax[0].legend(); ax[0].grid(alpha=0.3)
    ax[1].set_xticks([1, 2, 3, 4, 5]); ax[1].set_xticklabels([POS_ROT[i] for i in range(1, 6)])
    ax[1].set_ylabel("Avaliadores ÷ membros (%), mediana"); ax[1].set_xlabel("Posição na franquia")
    ax[1].set_title("Quem avalia entre quem adicionou à lista"); fmt_eixo(ax[1]); ax[1].grid(alpha=0.3)
    f4 = salvar(fig, "sobrev_audiencia.png")
    # 5. regressão à média
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    for i, v in enumerate(VERSOES):
        t = R[v]["regmedia"]
        x = t.quartil.values + (i - 0.5) * 0.12
        ax.errorbar(x, t.dif_media, yerr=[t.dif_media - t.lo, t.hi - t.dif_media], fmt="o", color=COR[v],
                    capsize=3, label=ROT[v])
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xticks([1, 2, 3, 4]); ax.set_xlabel("Quartil da nota da 1ª série (1 = piores, 4 = melhores)")
    ax.set_ylabel("Nota da 2ª − nota da 1ª (pontos)"); ax.set_title("Regressão à média: a 2ª série vs. a nota da 1ª")
    fmt_eixo(ax); ax.legend(); ax.grid(alpha=0.3)
    f5 = salvar(fig, "sobrev_regressao_media.png")
    # 6. sensibilidade (forest)
    fig, ax = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
    for a, v in zip(ax, VERSOES):
        s = R[v]["sens"]
        y = np.arange(len(s))[::-1]
        a.errorbar(s.dif_media, y, xerr=[s.dif_media - s.dif_lo, s.dif_hi - s.dif_media], fmt="o", color=COR[v], capsize=3)
        a.axvline(0, color="k", lw=0.8); a.set_yticks(y); a.set_yticklabels(s.cenario, fontsize=8)
        a.set_xlabel("Diferença média 2ª − 1ª (pontos, IC 95%)"); a.set_title(ROT[v]); a.grid(alpha=0.3)
        fmt_eixo(a, "x")
    fig.suptitle("O resultado muda? Diferença pareada da 2ª série em cada cenário")
    f6 = salvar(fig, "sobrev_sensibilidade.png")
    return [f1, f2, f3, f4, f5, f6]


def frase_dif(d):
    return (f"média {ff(d['media'], 3, True)} pontos (IC 95% {ic(d['ic_lo'], d['ic_hi'], 3)}), "
            f"mediana {ff(d['mediana'], 2, True)}, {ff(100 * d['prop_positiva'], 1)}% das sequências com nota maior, "
            f"n = {fm(d['n'])}, Wilcoxon {ptxt(d['p_wilcoxon'])}")


def main():
    os.makedirs(cfg.DIR_ANALISE, exist_ok=True)
    R = {}
    for v in VERSOES:
        tv, tn = cenario(v)
        par = pares(tn)
        p2 = par[par.posicao == 2]
        # (1) ingênua
        nv = []
        for pb in [1, 2, 3, 4, 5]:
            x = tn[tn.posicao.clip(upper=5) == pb].score.values
            lo, hi = boot_ci(x)
            nv.append({"posicao": pb, "n": len(x), "media": float(x.mean()), "lo": lo, "hi": hi})
        # (3) sequência
        base = base_sequencia(tv)
        tv_aud, trans = transicoes_audiencia(tv)
        rg, incl = regressao_a_media(p2)
        # spearman: queda de público x diferença de nota (1ª→2ª)
        j = trans[trans.posicao == 1][["franquia_id", "r_membros", "r_taxa"]].merge(
            p2[["franquia_id", "dif"]], on="franquia_id")
        rho, p_rho = stats.spearmanr(j.r_membros, j.dif) if len(j) > 10 else (np.nan, np.nan)
        rho2, p_rho2 = stats.spearmanr(j.r_taxa, j.dif) if len(j) > 10 else (np.nan, np.nan)
        t1 = trans[trans.posicao == 1]
        mel, pio, n_fam = casos(p2, v)
        R[v] = {"tv": tv, "tn": tn, "par": par, "p2": p2, "naive": pd.DataFrame(nv),
                "dif": dif_por_posicao(par), "base": base, "logit": logit_sequencia(base),
                "faixas": chance_por_faixa(base), "audiencia": resumo_audiencia(trans),
                "taxa": taxa_por_posicao(tv_aud), "regmedia": rg, "incl": incl,
                "spearman": {"rho_membros": rho, "p_membros": p_rho, "rho_taxa": rho2, "p_taxa": p_rho2, "n": len(j)},
                "epoca": por_epoca(p2, t1), "melhores": mel, "piores": pio, "n_famosas": n_fam,
                "sens": sensibilidade(v)}

    # ======================================================================== md
    md("# Resultados: sequências, qualidade e viés de sobrevivência")
    md()
    md("Gerado por `src/analise_sobrevivencia.py` (semente fixa = "
       f"{cfg.SEMENTE}; {fm(cfg.N_BOOTSTRAP)} reamostragens bootstrap; IC de {int(100 * cfg.NIVEL_CONFIANCA)}%). "
       "Recorte: séries de TV com 15 min ou mais (ver `recortes.md`), nas duas definições de franquia: "
       "**amplo** (9 tipos de relação) e **estrito** (só sequel/prequel). Posição = ordem de estreia dentro da "
       "franquia. Nota = média do MAL no dia da coleta (08–09/11/2026), só de séries encerradas e com mais de "
       f"{cfg.SCORED_BY_MIN} avaliadores. A comparação pareada exige nota na 1ª série **e** na sequência.")
    md()
    md("**Como ler.** Em cada seção, \"O que os dados mostram\" descreve o número; \"Hipótese\" é interpretação "
       "que os dados não testam. São associações observacionais: nenhuma delas prova o mecanismo.")
    md()

    # ---- 1
    md("## 1. Comparação ingênua: nota média por posição")
    md()
    for v in VERSOES:
        md(f"**{ROT[v]}**")
        md()
        t = R[v]["naive"]
        tabela(pd.DataFrame([[POS_ROT[r.posicao], fm(r.n), ff(r.media, 2), ic(r.lo, r.hi)] for r in t.itertuples()],
                            columns=["Posição", "Séries com nota", "Nota média", "IC 95%"]))
        CSV[f"naive_{v}"] = t
    n = R["estrito"]["naive"]
    md(f"**O que os dados mostram:** a nota média da 1ª série é {ff(n.media.iloc[0], 2)} e a da 2ª é "
       f"{ff(n.media.iloc[1], 2)} (estrito; amplo: {ff(R['amplo']['naive'].media.iloc[0], 2)} e "
       f"{ff(R['amplo']['naive'].media.iloc[1], 2)}). Essa comparação mistura franquias diferentes: "
       "as séries que têm 2ª temporada não são as mesmas que só têm a 1ª.")
    md()
    md("**Hipótese:** a diferença entre posições reflete em parte *quais* franquias chegam a ter sequência "
       "(sobrevivência), e não a qualidade da sequência. A seção 2 remove esse efeito.")
    md()

    # ---- 2
    md("## 2. Comparação pareada: sequência − 1ª série na mesma franquia")
    md()
    for v in VERSOES:
        md(f"**{ROT[v]}**")
        md()
        t = R[v]["dif"]
        tabela(pd.DataFrame([[POS_ROT[r.posicao], fm(r.n), ff(r.media, 3, True), ic(r.ic_lo, r.ic_hi, 3),
                              ff(r.mediana, 2, True), pct_(r.prop_positiva), pval(r.p_wilcoxon)] for r in t.itertuples()],
                            columns=["Sequência", "Pares", "Diferença média", "IC 95%", "Mediana",
                                     "% com nota maior", "Wilcoxon (p)"]))
        CSV[f"dif_{v}"] = t
    md("Na posição 5 em diante a observação é a média da diferença dentro de cada franquia.")
    md()
    d_e = R["estrito"]["dif"].iloc[0]
    d_a = R["amplo"]["dif"].iloc[0]
    pe, pa = R["estrito"]["p2"], R["amplo"]["p2"]
    gap_e = R["estrito"]["naive"].media.iloc[1] - R["estrito"]["naive"].media.iloc[0]
    gap_a = R["amplo"]["naive"].media.iloc[1] - R["amplo"]["naive"].media.iloc[0]
    md(f"**O que os dados mostram:** para a 2ª série, no estrito: {frase_dif(d_e)}. No amplo: {frase_dif(d_a)}. "
       f"A diferença ingênua da seção 1 era {ff(gap_e, 2, True)} (estrito) e {ff(gap_a, 2, True)} (amplo), "
       f"ou seja, bem maior que a diferença média pareada ({ff(d_e['media'], 2, True)} e {ff(d_a['media'], 2, True)}).")
    md()
    md(f"A média e a mediana divergem: no estrito, {fm((pe.dif >= 1).sum())} sequências são pelo menos 1 ponto melhores "
       f"que a 1ª série e {fm((pe.dif <= -1).sum())} são pelo menos 1 ponto piores (amplo: {fm((pa.dif >= 1).sum())} e "
       f"{fm((pa.dif <= -1).sum())}); a maior queda é de {ff(pe.dif.min(), 2)} pontos. A mediana é positiva e a maioria das "
       "sequências é um pouco melhor, mas poucas quedas grandes puxam a média para baixo. "
       "O IC da **média** inclui (ou quase toca) zero; o teste de Wilcoxon, que olha o sinal típico, rejeita zero na 2ª série.")
    md()
    md("**Hipótese:** a maior parte do ganho aparente da seção 1 vem da seleção de franquias (quais ganham sequência), "
       "e não de a sequência ser melhor; o pequeno avanço da sequência típica pode refletir qualidade ou também a "
       "autosseleção do público que continua (seção 4). Os dados são compatíveis com as duas leituras e não as separam.")
    md()

    # ---- 3
    md("## 3. Viés de sobrevivência (parte 1): quem ganha sequência?")
    md()
    md(f"População: 1ªs séries de TV estreadas até {cfg.ANO_MAX_PARA_SEQUENCIA} (para dar tempo de ter uma sequência), "
       "encerradas, com nota e membros. \"Ganhou sequência\" = a franquia tem 2+ séries de TV. "
       "Controles: ano, material de origem (fonte) e estúdio principal.")
    md()
    for v in VERSOES:
        md(f"**{ROT[v]}**")
        md()
        t = R[v]["faixas"]
        tabela(pd.DataFrame([[r.faixa, fm(r.n), fm(r.com_sequencia), ff(100 * r.prop, 1) + "%",
                              f"[{ff(100 * r.lo, 1)}%; {ff(100 * r.hi, 1)}%]"] for r in t.itertuples()],
                            columns=["Nota da 1ª série", "1ªs séries", "Ganharam sequência", "%", "IC 95% (Wilson)"]))
        CSV[f"faixas_{v}"] = t
    md("Regressão logística (razão de chances, OR). M1: nota + ano + fonte + estúdio. "
       "M2: acrescenta log10(membros); como o nº de membros também cresce *por causa* da sequência, "
       "M2 é só uma checagem, e M1 é a estimativa principal.")
    md()
    linhas = []
    for v in VERSOES:
        lg = R[v]["logit"]
        for mod in ["M1", "M2"]:
            m = lg.get(mod, {})
            if "erro" in m:
                linhas.append([ROT[v], mod, fm(lg["n"]), fm(lg["eventos"]), "–", "–", "–", m["erro"]])
                continue
            linhas.append([ROT[v], mod, fm(lg["n"]), fm(lg["eventos"]), ff(m["or_score"], 2),
                           ic(m["lo"], m["hi"]), pval(m["p"]),
                           ("OR por ×10 membros: " + ff(m["or_membros"], 2) + " " + ic(m["lo_m"], m["hi_m"])) if mod == "M2" else "–"])
    tabela(pd.DataFrame(linhas, columns=["Franquia", "Modelo", "Séries", "Com sequência", "OR por +1 ponto de nota",
                                         "IC 95%", "p", "Membros"]))
    m1 = R["estrito"]["logit"].get("M1", {})
    if "or_score" in m1:
        f_ = R["estrito"]["faixas"]
        md(f"**O que os dados mostram:** no estrito (M1), cada +1 ponto de nota da 1ª série multiplica a chance de ganhar "
           f"sequência por {ff(m1['or_score'], 2)} (IC 95% {ic(m1['lo'], m1['hi'])}, {ptxt(m1['p'])}). "
           f"Na tabela, {ff(100 * f_.prop.iloc[0], 1)}% das séries com nota abaixo de 6,0 ganharam sequência, contra "
           f"{ff(100 * f_.prop.iloc[-1], 1)}% das de nota 8,0 ou mais. A associação continua depois de controlar "
           f"ano, fonte e estúdio, e também ao incluir o nº de membros (M2: OR {ff(R['estrito']['logit']['M2'].get('or_score', np.nan), 2)}).")
    md()
    md("**Hipótese:** séries mais bem avaliadas têm mais chance de continuar, o que filtra as franquias antes "
       "de a sequência existir (viés de sobrevivência). Os dados mostram a associação; a causa (decisão de "
       "produção, vendas, fonte) não está neles.")
    md()

    # ---- 4
    md("## 4. Viés de sobrevivência (parte 2): o público ao longo da cadeia")
    md()
    md("Razão entre a série seguinte e a anterior, mediana por transição (séries encerradas, não exige nota). "
       "\"Taxa\" = avaliadores ÷ membros, ou seja, quem avalia entre quem adicionou à lista.")
    md()
    for v in VERSOES:
        md(f"**{ROT[v]}**")
        md()
        t = R[v]["audiencia"]
        tabela(pd.DataFrame([[r.transicao, fm(r.n), ff(r.membros_med, 2), ic(r.membros_lo, r.membros_hi),
                              ff(100 * r.prop_membros_menor, 0) + "%", ff(r.avaliadores_med, 2),
                              ff(r.taxa_med, 2), ic(r.taxa_lo, r.taxa_hi)] for r in t.itertuples()],
                            columns=["Transição", "Franquias", "Razão de membros", "IC 95%", "% com menos membros",
                                     "Razão de avaliadores", "Razão da taxa", "IC 95% (taxa)"]))
        CSV[f"audiencia_{v}"] = t
        tp = R[v]["taxa"]
        md("Taxa (avaliadores ÷ membros) por posição:")
        md()
        tabela(pd.DataFrame([[POS_ROT[r.posicao], fm(r.n), ff(100 * r.mediana, 1) + "%",
                              f"[{ff(100 * r.lo, 1)}%; {ff(100 * r.hi, 1)}%]"] for r in tp.itertuples()],
                            columns=["Posição", "Séries", "Taxa mediana", "IC 95%"]))
    a = R["estrito"]["audiencia"].iloc[0]
    md(f"**O que os dados mostram:** na passagem 1ª → 2ª (estrito), a mediana da razão de membros é {ff(a.membros_med, 2)} "
       f"(IC 95% {ic(a.membros_lo, a.membros_hi)}); {ff(100 * a.prop_membros_menor, 0)}% das franquias têm menos membros na 2ª "
       f"série. A razão da taxa de avaliação é {ff(a.taxa_med, 2)} (IC {ic(a.taxa_lo, a.taxa_hi)}).")
    md()
    s = R["estrito"]["spearman"]
    md(f"Associação entre a queda de público e a diferença de nota (1ª → 2ª, estrito, n = {fm(s['n'])}): "
       f"Spearman ρ = {ff(s['rho_membros'], 3)} ({ptxt(s['p_membros'])}) com a razão de membros e "
       f"ρ = {ff(s['rho_taxa'], 3)} ({ptxt(s['p_taxa'])}) com a razão da taxa de avaliação. "
       "Sequências que retêm mais público, ou cujo público avalia mais, tendem a ter diferença de nota maior; "
       "a associação é fraca a moderada.")
    md()
    md("**Hipótese:** o público que continua é o que gostou da anterior (autosseleção), então a nota da sequência "
       "tenderia a subir sem que a obra seja melhor. Isso é compatível com uma razão de membros abaixo de 1 e uma taxa "
       "de avaliação que muda, mas os dados não separam esse efeito do da qualidade. Também vale lembrar que "
       "`members` inclui quem só marcou \"planeja assistir\".")
    md()

    # ---- 5
    md("## 5. Cuidados metodológicos")
    md()
    md("### 5.1 Regressão à média")
    md()
    md("Notas extremas tendem a se aproximar da média na medição seguinte. Abaixo, a diferença 2ª − 1ª por "
       "quartil da nota da 1ª série.")
    md()
    for v in VERSOES:
        md(f"**{ROT[v]}**")
        md()
        t = R[v]["regmedia"]
        tabela(pd.DataFrame([[r.quartil, f"{ff(r.nota_1a_min, 2)} a {ff(r.nota_1a_max, 2)}", fm(r.n),
                              ff(r.dif_media, 3, True), ic(r.lo, r.hi, 3)] for r in t.itertuples()],
                            columns=["Quartil", "Nota da 1ª", "Pares", "Diferença média", "IC 95%"]))
        CSV[f"regmedia_{v}"] = t
        i = R[v]["incl"]
        md(f"Inclinação da diferença sobre a nota da 1ª: {ff(i['dif_sobre_nota1'], 3)} {ic(i['dif_lo'], i['dif_hi'], 3)}; "
           f"inclinação da nota da 2ª sobre a da 1ª: {ff(i['inclinacao_nota2_sobre_nota1'], 3)} {ic(i['incl_lo'], i['incl_hi'], 3)} "
           "(abaixo de 1 indica regressão à média).")
        md()
    for v in VERSOES:
        t, i = R[v]["regmedia"], R[v]["incl"]
        md(f"**O que os dados mostram ({ROT[v]}):** entre as 1ªs séries de pior nota (quartil 1), a 2ª é em média "
           f"{ff(t.dif_media.iloc[0], 3, True)} pontos {'melhor' if t.dif_media.iloc[0] > 0 else 'pior'}; entre as de melhor nota "
           f"(quartil 4), {ff(t.dif_media.iloc[-1], 3, True)}. A nota da 2ª cresce menos que um-para-um com a da 1ª "
           f"(inclinação {ff(i['inclinacao_nota2_sobre_nota1'], 2)}, IC {ic(i['incl_lo'], i['incl_hi'])}"
           f"{'; o IC exclui 1' if i['incl_hi'] < 1 else ''}), padrão típico de regressão à média.")
        md()
    md("**Hipótese:** parte da diferença pareada de cada franquia vem de a nota da 1ª já conter um componente "
       "de acaso, que não se repete na sequência. Por isso a diferença é positiva para quem começou mal e negativa "
       "para quem começou muito bem, e a média geral fica perto de zero.")
    md()
    md("### 5.2 Efeito de época")
    md()
    for v in VERSOES:
        md(f"**{ROT[v]}**")
        md()
        t = R[v]["epoca"]
        tabela(pd.DataFrame([[r.epoca, fm(r.n_pares_nota), ff(r.dif_media, 3, True), ic(r.lo, r.hi, 3),
                              fm(r.n_pares_publico), ff(r.razao_membros_med, 2)] for r in t.itertuples()],
                            columns=["Ano da 1ª série", "Pares (nota)", "Diferença média", "IC 95%",
                                     "Pares (público)", "Razão de membros (mediana)"]))
        CSV[f"epoca_{v}"] = t
    ep = R["estrito"]["epoca"]
    partes = []
    for r in ep.itertuples():
        if np.isnan(r.dif_media):
            continue
        partes.append(f"{r.epoca}: {ff(r.dif_media, 3, True)} ({sinal_ic(r.lo, r.hi)})")
    md("**O que os dados mostram (estrito):** " + "; ".join(partes) + ". "
       "A razão de membros 1ª → 2ª também varia com a época: "
       + ", ".join(f"{r.epoca} {ff(r.razao_membros_med, 2)}" for r in ep.itertuples()) + ".")
    md()
    md("O resultado **depende da época**: a média pareada geral (perto de zero) mistura grupos de sinais "
       "opostos. **Hipótese:** sequências de obras mais antigas foram avaliadas por um público diferente do "
       "de hoje, e as recentes ainda não estabilizaram a nota e a base de membros; os dados não permitem "
       "separar essas explicações. Obras antigas acumularam mais membros e avaliadores; obras recentes "
       "ainda estão mudando.")
    md()
    md("### 5.3 Outros cuidados")
    md()
    for t in ["`score` é o retrato do dia da coleta, não a recepção na estreia.",
              "`members` inclui quem só marcou \"planeja assistir\".",
              "A posição por data de estreia pode errar quando o MAL divide partes e cadastra recaps; o cenário "
              f"\"sem séries com menos de {cfg.MIN_EPISODIOS_SENSIB} episódios\" testa isso.",
              "A 1ª série precisa ter nota; franquias cuja 1ª série tem poucos avaliadores ficam fora da comparação pareada.",
              "Correlação não prova causa: os resultados mostram associações compatíveis (ou não) com sobrevivência, "
              "sem identificar o mecanismo."]:
        md(f"- {t}")
    md()

    # ---- 6 sensibilidade
    md("## 6. Sensibilidade: o resultado muda?")
    md()
    md("Cada linha muda um parâmetro em relação ao principal. Diferença da 2ª série (pareada), OR da nota na "
       "chance de ganhar sequência (M1) e razão mediana de membros 1ª → 2ª.")
    md()
    for v in VERSOES:
        md(f"**{ROT[v]}**")
        md()
        s = R[v]["sens"]
        tabela(pd.DataFrame([[r.cenario, fm(r.n_pares_2a), ff(r.dif_media, 3, True), ic(r.dif_lo, r.dif_hi, 3),
                              ff(r.dif_mediana, 2, True), pval(r.dif_p), fm(r.n_logit), ff(r.or_nota, 2),
                              ic(r.or_lo, r.or_hi), ff(r.razao_membros_med, 2)] for r in s.itertuples()],
                            columns=["Cenário", "Pares 2ª", "Dif. média", "IC 95%", "Mediana", "Wilcoxon p",
                                     "n (logit)", "OR nota", "IC 95%", "Razão membros"]))
        CSV[f"sens_{v}"] = s
    md("Nota: com `scored_by` mínimo de 50 e de 100 o resultado é idêntico, porque a API só entrega nota "
       "acima de 100 avaliadores; os cortes de 500 e 1000 é que restringem de fato.")
    md()
    muda = []
    for v in VERSOES:
        s = R[v]["sens"]
        incl_zero = ((s.dif_lo <= 0) & (s.dif_hi >= 0))
        orm = s.or_nota
        muda.append(f"{ROT[v]}: em {int(incl_zero.sum())} de {len(s)} cenários o IC da diferença média inclui zero "
                    f"(média entre {ff(s.dif_media.min(), 3, True)} e {ff(s.dif_media.max(), 3, True)}; mediana sempre "
                    f"{'positiva' if (s.dif_mediana > 0).all() else 'de sinal variável'}); a OR da nota fica entre "
                    f"{ff(orm.min(), 2)} e {ff(orm.max(), 2)}")
    md("**O que os dados mostram:** " + "; ".join(muda) + ". "
       "A diferença média é pequena e instável (depende do cenário, sobretudo de restringir às franquias recentes), "
       "enquanto a associação entre nota e chance de ganhar sequência é estável em todos os cenários.")
    md()

    # ---- 7 casos
    md("## 7. Casos de ilustração (estrito)")
    md()
    md(f"1ª série com pelo menos {fm(cfg.CASOS_MIN_MEMBERS)} membros ({fm(R['estrito']['n_famosas'])} pares), "
       "diferença entre a 2ª e a 1ª série. Dados reais de `nos.csv`; são exemplos, não evidência.")
    md()
    for rot, df in [("A 2ª série é melhor", R["estrito"]["melhores"]), ("A 2ª série é pior", R["estrito"]["piores"])]:
        md(f"**{rot}**")
        md()
        tabela(pd.DataFrame([[r.titulo_1[:40], ff(r.score_1, 2), fm(r.members_1), r.titulo[:40], ff(r.score, 2),
                              fm(r.members), ff(r.dif, 2, True)] for r in df.itertuples()],
                            columns=["1ª série", "Nota", "Membros", "2ª série", "Nota", "Membros", "Diferença"]))

    # ---- 8 figuras
    figs = figuras(R)
    md("## 8. Figuras")
    md()
    for f in figs:
        md(f"- `{f}`")
    md()

    with open(f"{cfg.DIR_ANALISE}/resultados.md", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(linhas_md) + "\n")
    for nome, df in CSV.items():
        df.to_csv(f"{cfg.DIR_ANALISE}/sobrevivencia_{nome}.csv", index=False)
    resumo = {v: {"dif_2a": R[v]["dif"].iloc[0].to_dict(), "logit": R[v]["logit"],
                  "audiencia_1_2": R[v]["audiencia"].iloc[0].to_dict(), "inclinacao": R[v]["incl"],
                  "spearman": R[v]["spearman"]} for v in VERSOES}
    with open(f"{cfg.DIR_ANALISE}/resultados.json", "w", encoding="utf-8") as f:
        json.dump(resumo, f, ensure_ascii=False, indent=1, default=float)
    print("ok: resultados.md")


def pct_(x):
    return ff(100 * x, 1) + "%"


if __name__ == "__main__":
    main()
