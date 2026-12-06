"""Configuração central das análises: TODAS as decisões de filtro ficam aqui.

Para mudar um recorte, edite este arquivo e rode de novo os scripts
(run_all). Nenhum outro arquivo deve ter filtro "escondido".
"""

# ----------------------------------------------------------------- pastas
DIR_AMPLO = "data/processed"            # grafo com os 9 tipos de relação
DIR_ESTRITO = "data/processed_estrito"  # grafo só com sequel/prequel
DIR_ANALISE = "data/analysis"           # tabelas e relatórios (.csv, .json, .md)
DIR_FIGURAS = "figuras"                 # figuras (.png, 200 dpi)
DPI_FIGURAS = 200

# ------------------------------------------------- definição de franquia
# Franquia = componente conexo. Duas definições (análise de sensibilidade):
#   amplo   : os 9 tipos abaixo (data/processed/)
#   estrito : só cadeias de continuação (data/processed_estrito/)
# O estrito é gerado por: python src/construir_grafo.py --tipos sequel,prequel \
#                                   --saida data/processed_estrito
TIPOS_AMPLO = ["sequel", "prequel", "side_story", "parent_story", "spin_off",
               "alternative_version", "alternative_setting", "full_story", "summary"]
TIPOS_ESTRITO = ["sequel", "prequel"]
# Fora das duas: "character" (só compartilha personagem) e "other" (genérico).
VERSOES = {"amplo": DIR_AMPLO, "estrito": DIR_ESTRITO}

# ---------------------------------------------- recorte "séries de TV"
TIPO_PRINCIPAL = "tv"
# Entra quem tem duração de episódio >= DURACAO_MIN. Se a duração faltar,
# entra quem tem pelo menos EPISODIOS_MIN_SEM_DURACAO episódios (episodios=0
# significa "desconhecido" na API e fica de fora).
DURACAO_MIN = 15
EPISODIOS_MIN_SEM_DURACAO = 6
# Sem data_inicio não dá para ordenar na franquia: essas séries ficam de fora.

# Ordem na franquia: por data_inicio; datas incompletas são completadas com
# o primeiro dia ("2020" -> 2020-01-01, "2020-04" -> 2020-04-01); desempate
# por mal_id. Posição 1 = "1ª temporada".
# A posição é calculada ANTES de filtrar por nota: uma temporada sem nota
# continua ocupando o seu lugar na cadeia.

# Conteúdo adulto: padrão é manter, e registrar quantos são. Nesta coleta o campo
# `nsfw` só vem como white/gray (nunca black), então o critério que de fato filtra
# é a classificação etária: "rx" (hentai) e "r+" (nudez leve). No recorte de TV
# há 251 séries r+ e nenhuma rx.
EXCLUIR_NSFW = False       # True = aplica os dois critérios abaixo
NSFW_EXCLUIR = ["black"]   # valores de `nsfw` a excluir (hoje não há nenhum)
CLASSIFICACAO_ADULTA = ["rx", "r+"]  # valores de `classificacao` a excluir

# ---------------------------------------------- recorte de nota (avaliação)
# A API só devolve a nota (mean) com mais de 100 avaliadores, então toda nota
# existente já tem scored_by >= 101. Os cortes acima disso é que restringem.
SCORED_BY_MIN = 100
SENSIBILIDADE_SCORED_BY = [50, 100, 500, 1000]
EXIGIR_NOTA = True
# Séries ainda em exibição (ou não estreadas) não têm nota estável.
STATUS_PARA_NOTA = ["finished_airing"]

# ------------------------------------------ análise de sobrevivência (Etapa 5)
# "Ganhar sequência" = a franquia tem 2+ séries de TV. Séries estreadas depois
# deste ano ficam de fora dessa análise: ainda não tiveram tempo de ganhar uma.
ANO_MAX_PARA_SEQUENCIA = 2022
N_ESTUDIOS_TOP = 15          # estúdios mais frequentes viram categorias; o resto = "outro"
N_FONTES_TOP = 6             # idem para o material de origem (fonte)
CASOS_MIN_MEMBERS = 200000   # "franquias famosas": 1ª série com pelo menos tantos membros
N_CASOS = 3                  # quantos casos "melhor" e "pior" mostrar

# --------------------------------------------- testes de sensibilidade
MIN_EPISODIOS_SENSIB = 8   # "sem entradas curtas": exclui séries com < 8 episódios
ANO_MIN_FRANQUIA_SENSIB = 2000  # "só franquias estreadas a partir de" (ano da 1ª série de TV)

# ---------------------------------------------------- validação de dados
SCORED_BY_VALIDACAO = 50   # limiar usado em validar_dados.py (ver validacao.md)
ANO_MAX_PLAUSIVEL = 2026   # ano da coleta; acima disso é anúncio futuro
ANO_MIN_PLAUSIVEL = 1917

# -------------------------------------------------------- reprodutibilidade
SEMENTE = 42
N_BOOTSTRAP = 10000
NIVEL_CONFIANCA = 0.95
