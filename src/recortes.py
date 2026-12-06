"""Aplica os recortes definidos em config.py. Usado pelas etapas 4 e 5.

Nenhum número é decidido aqui: tudo vem de config.py (ou de argumentos que
sobrescrevem o config nos testes de sensibilidade).
"""
import numpy as np
import pandas as pd

import config as cfg


def carregar_nos(versao="amplo"):
    """nos.csv da versão de franquia pedida ('amplo' ou 'estrito')."""
    return pd.read_csv(f"{cfg.VERSOES[versao]}/nos.csv")


def data_ordenavel(s):
    """'2020' -> '2020-01-01'; '2020-04' -> '2020-04-01'; ausente -> NaN."""
    s = s.astype("string")
    n = s.str.len()
    out = s.copy()
    out[n == 4] = s[n == 4] + "-01-01"
    out[n == 7] = s[n == 7] + "-01"
    return out


def marcar_series_tv(nos, duracao_min=None, episodios_sem_duracao=None,
                     min_episodios=None, excluir_nsfw=None):
    """Filtro ESTRUTURAL do recorte de TV (define quem ocupa uma posição).

    Devolve só as séries de TV que entram, com a coluna `data_ord`.
    min_episodios (opcional): descarta séries com menos episódios (sensibilidade).
    """
    duracao_min = cfg.DURACAO_MIN if duracao_min is None else duracao_min
    episodios_sem_duracao = (cfg.EPISODIOS_MIN_SEM_DURACAO
                             if episodios_sem_duracao is None else episodios_sem_duracao)
    excluir_nsfw = cfg.EXCLUIR_NSFW if excluir_nsfw is None else excluir_nsfw

    tv = nos[nos.tipo == cfg.TIPO_PRINCIPAL].copy()
    dur_ok = tv.duracao_min >= duracao_min
    sem_dur_ok = tv.duracao_min.isna() & (tv.episodios >= episodios_sem_duracao)
    tv = tv[dur_ok | sem_dur_ok]
    tv["data_ord"] = data_ordenavel(tv.data_inicio)
    tv = tv[tv.data_ord.notna()]
    if min_episodios:
        tv = tv[tv.episodios >= min_episodios]
    if excluir_nsfw:
        adulto = tv.nsfw.isin(cfg.NSFW_EXCLUIR) | tv.classificacao.isin(cfg.CLASSIFICACAO_ADULTA)
        tv = tv[~adulto]
    return tv


def posicao_na_franquia(tv):
    """Acrescenta posicao (1 = 1ª série da franquia) e n_tv (séries de TV na franquia)."""
    tv = tv.sort_values(["franquia_id", "data_ord", "mal_id"]).copy()
    tv["posicao"] = tv.groupby("franquia_id").cumcount() + 1
    tv["n_tv"] = tv.groupby("franquia_id").mal_id.transform("size")
    return tv


def recorte_tv(versao="amplo", ano_min_franquia=None, **kw):
    """Séries de TV com posição na franquia. ano_min_franquia: mantém só
    franquias cuja 1ª série de TV estreou nesse ano ou depois."""
    tv = posicao_na_franquia(marcar_series_tv(carregar_nos(versao), **kw))
    if ano_min_franquia:
        ano1 = tv[tv.posicao == 1].set_index("franquia_id").data_ord.str[:4].astype(int)
        validas = ano1[ano1 >= ano_min_franquia].index
        tv = tv[tv.franquia_id.isin(validas)]
    return tv


def com_nota(tv, scored_by_min=None, status=None, exigir_nota=None):
    """Filtro de AVALIAÇÃO, aplicado depois da posição (não a altera)."""
    scored_by_min = cfg.SCORED_BY_MIN if scored_by_min is None else scored_by_min
    status = cfg.STATUS_PARA_NOTA if status is None else status
    exigir_nota = cfg.EXIGIR_NOTA if exigir_nota is None else exigir_nota
    out = tv[tv.scored_by >= scored_by_min]
    if exigir_nota:
        out = out[out.score.notna()]
    if status:
        out = out[out.status.isin(status)]
    return out


def pares_com_nota(tv_nota):
    """Franquias em que a 1ª série e ao menos uma sequência têm nota.
    Devolve (nº de franquias, nº de pares sequência-vs-1ª)."""
    base = tv_nota[tv_nota.posicao == 1].set_index("franquia_id").score
    seq = tv_nota[(tv_nota.posicao > 1) & tv_nota.franquia_id.isin(base.index)]
    return seq.franquia_id.nunique(), len(seq)
