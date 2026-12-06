# A maldição da segunda temporada: rede de franquias do MyAnimeList

Projeto da disciplina CCF427 – Técnicas para Análise de Mídias Sociais (UFV).
Este repositório contém o coletor e o extrator usados na **Parte I (coleta de dados)**.

**Pergunta de pesquisa.** Sequências de anime são mais bem avaliadas que a primeira
temporada da franquia? Se forem, isso reflete qualidade ou viés de sobrevivência
(só ganha continuação o que deu certo, e só quem gostou continua assistindo)?
Complementarmente: em que ponto da cadeia de uma franquia o público se perde?

---

## 1. Fonte de dados e justificativa

O **MyAnimeList (MAL)** é a maior base colaborativa de catalogação de anime, com
milhões de usuários que mantêm listas pessoais (assistindo, completo, abandonado,
planejado) e atribuem notas de 1 a 10. Além dos metadados, cada entrada tem
**relações** curadas pela comunidade com outras entradas (sequência, prequela,
história paralela, spin-off, versão alternativa etc.). Essas relações formam uma
rede complexa entre obras, e é ela que analisamos: cada franquia aparece como um
componente conexo, e os sinais de engajamento (`num_list_users`, `mean`) dos usuários
ficam nos nós.

## 2. API utilizada

Usamos a **API oficial do MyAnimeList, v2** (<https://myanimelist.net/apiconfig/references/api/v2>).

| Característica | Valor |
|---|---|
| URL base | `https://api.myanimelist.net/v2` |
| Autenticação | **Client ID** no header `X-MAL-CLIENT-ID` (dados públicos; sem OAuth de usuário) |
| Limite | não documentado; usamos 1 requisição por segundo |
| Erros relevantes | 404 (entrada inexistente), 403 (acesso negado), 429 e 5xx (limite ou instabilidade) |
| Licença | MAL API License and Developer Agreement (uso não comercial, pesquisa) |

**Por que não a Jikan?** A Jikan v4 (API não oficial que raspa o site do MAL) era a
primeira escolha. Ela passou a não responder durante o projeto (timeouts de
conexão), e o contrato da API oficial proíbe expressamente obter dados do MAL por
scraping; por isso migramos para a API oficial.

A chave é lida da variável de ambiente `MAL_CLIENT_ID` e **nunca** vai para o código
ou para o repositório. Cada integrante que coletar precisa registrar o próprio app em
<https://myanimelist.net/apiconfig> (o contrato proíbe compartilhar o Client ID).

### Chamada usada

| Chamada | Parâmetros | O que extraímos |
|---|---|---|
| `GET /anime/{id}` | `fields=id,title,alternative_titles,start_date,end_date,mean,rank,popularity,num_list_users,num_scoring_users,nsfw,media_type,status,num_episodes,start_season,source,average_episode_duration,rating,studios,genres,related_anime` | metadados do anime e a lista `related_anime`, com o tipo da relação (`relation_type`) |

Uma única chamada por anime traz metadados e relações. A v2 não tem listagem completa
do catálogo, então os ids são descobertos como descrito na seção 3.

Formato do trecho de relações da resposta (resumido):

```json
{"id": 1, "title": "Cowboy Bebop", "mean": 8.75, "num_scoring_users": 1080810,
 "related_anime": [
   {"node": {"id": 5, "title": "Cowboy Bebop: Tengoku no Tobira"},
    "relation_type": "side_story"}]}
```

## 3. Pipeline de coleta

```
coletar_anime.py   ->  data/raw/anime.jsonl     (fase 1: coleta)
construir_grafo.py ->  data/processed/*         (fase 2, offline)
```

- **Descoberta de ids (semente + relações).** A lista inicial de ids vem da base
  preliminar (`data/aod/nos.csv`, da anime-offline-database, ver seção 3.1). A cada anime
  coletado, os ids citados em `related_anime` que ainda não eram conhecidos entram na
  fila. Assim a cobertura não fica limitada à semente. Ainda assim, **não é um censo
  garantido**: um anime sem nenhuma relação e fora da semente não seria encontrado.
- **Respeito ao limite.** Uma requisição por segundo. Em 429, 5xx ou erro de rede, o
  cliente espera com backoff exponencial (2, 4, 8… até 120 s, respeitando
  `Retry-After`) e tenta até 6 vezes.
- **Retomada.** Cada anime é gravado em uma linha com `flush` imediato. Ao reiniciar, o
  script pula os ids concluídos (sucesso ou 404) e refaz as falhas transitórias.

### Como rodar

```powershell
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
$env:MAL_CLIENT_ID = "sua_chave"  # Linux/macOS: export MAL_CLIENT_ID=sua_chave

# teste rápido
python src/coletar_anime.py --limite 50
python src/construir_grafo.py

# coleta completa (apague data/raw e data/processed se rodou o teste e quiser recomeçar)
python src/coletar_anime.py
python src/construir_grafo.py
```

Todos os comandos são rodados a partir da raiz do repositório.

**Tempo estimado.** Cerca de uma requisição por segundo: para uma semente de ~30 mil
animes, algo em torno de 8 a 9 horas em uma máquina, mais as entradas novas descobertas
pelas relações.

### 3.1 Base preliminar (entrega 1)

Antes da coleta pela API, a caracterização inicial usa a
[anime-offline-database](https://github.com/manami-project/anime-offline-database)
(licença ODbL, versão de 04/07/2026), que agrega MAL, AniList, Kitsu, AniDB e outros e
já lista os animes relacionados de cada entrada (sem o tipo da relação).

```bash
# baixar anime-offline-database.jsonl.zst da release "latest" e descompactar (zstd -d)
python src/rede_preliminar_aod.py anime-offline-database.jsonl   # -> data/aod/
python src/analise_preliminar_tv.py anime-offline-database.jsonl  # -> recorte TV
python src/graficos_preliminares.py                               # -> figuras/
```

`analise_preliminar_tv.py` gera `data/aod/duracao.csv` e `data/aod/tv_posicoes.csv`
(recorte de séries de TV com episódios de 15 min ou mais, com a posição de cada série
na franquia por ordem de estreia).

## 4. Definição da rede

- **Nó:** uma entrada de anime do MAL (TV, filme, OVA, ONA, especial etc.) coletada pela
  API. Entradas sem relação viram nós isolados (franquias de tamanho 1).
- **Aresta:** relação de franquia entre duas entradas de anime. É **não dirigida** e
  sem duplicatas: "A → B sequel" e "B → A prequel" viram uma aresta só, com o atributo
  `relacoes` guardando os tipos que a originaram.
- **Tipos incluídos:** `sequel`, `prequel`, `side_story`, `parent_story`, `spin_off`,
  `alternative_version`, `alternative_setting`, `full_story`, `summary`.
- **Tipos excluídos:** `character` (só compartilha personagem; liga obras sem
  continuidade, como crossovers) e `other` (categoria genérica: comerciais,
  colaborações). Relações com mangá não entram: a API as separa em `related_manga`,
  que não coletamos.
- **Franquia:** cada componente conexo do grafo.

A escolha dos tipos muda o tamanho das franquias, por isso é configurável
(`--tipos "sequel,prequel"` gera a versão estrita, só com cadeias de continuação).
Todas as relações brutas, de todos os tipos, ficam em `arestas_brutas.csv`.

## 5. Dados gerados

| Arquivo | Conteúdo |
|---|---|
| `data/raw/anime.jsonl` | `{mal_id, dados, erro, coletado_em}` por anime; `dados` é a resposta bruta da API |
| `data/processed/nos.csv` | `mal_id, titulo, titulo_ingles, tipo, fonte, episodios, duracao_min, status, classificacao, data_inicio, ano, temporada, score, scored_by, members, favorites, rank, popularity, nsfw, estudios, generos, temas, demografia, franquia_id, tamanho_franquia, grau` |
| `data/processed/arestas_brutas.csv` | `origem, destino, relacao, destino_no_catalogo` (dirigidas, todos os tipos) |
| `data/processed/arestas_franquia.csv` | `no_a, no_b, relacoes` (arestas do grafo) |
| `data/processed/franquias.csv` | por componente: tamanho, título da raiz (primeira estreia), título mais popular, primeiro/último lançamento, `members_max`, `score_medio` |
| `data/processed/grafo_franquias.gexf` | grafo com atributos, para abrir no Gephi (numéricos ausentes = -1) |
| `data/processed/resumo.json` | números de volume (ver seção 6) |

Correspondência com a API: `score` = `mean`, `scored_by` = `num_scoring_users`,
`members` = `num_list_users`. `favorites` não existe na v2 e fica vazio; `generos`
reúne gêneros, temas e demografia (a v2 não os separa), por isso `temas` e
`demografia` ficam vazias.

## 6. Volume coletado

Números de `data/processed/resumo.json`, coleta de 08 e 09/11/2026.

| Medida | Valor |
|---|---|
| Data da coleta | 08–09/11/2026 |
| Ids de partida (semente) / animes coletados | 30.561 / 30.593 |
| Animes com erro definitivo | 163 (todos 404) |
| Relações anime→anime brutas | 31.796 |
| Nós / arestas do grafo | 30.593 / 11.395 |
| Componentes (franquias) | 20.786 |
| Componentes de tamanho 1 / ≥ 2 | 17.420 / 3.366 |
| Animes em franquias de 2 ou mais | 13.173 |
| Maior franquia (tamanho, raiz) | 131 (Kidou Senshi Gundam) |
| Grau médio | 0,74 |

Relações brutas por tipo: other 7.593, sequel 5.263, prequel 5.238, parent_story 2.902,
side_story 2.575, alternative_version 2.353, character 2.238, alternative_setting 1.428,
full_story 744, spin_off 732, summary 730. As 163 entradas com 404 ficaram de fora dos
nós. Todos os destinos de relação estavam entre os animes coletados
(`destinos_fora_do_catalogo` = 0), o que indica que a expansão pelas relações fechou a
cobertura a partir da semente.

Observação: a maior franquia aqui (131 nós) é bem menor que na base preliminar (1.886),
porque a base preliminar liga qualquer par relacionado, inclusive `other` e `character`,
enquanto o grafo final usa só os tipos de continuidade (seção 4).

## 7. Limitação dos dados

1. **Representatividade da plataforma.** O MAL não representa o público de anime como
   um todo: sua base é majoritariamente ocidental e anglófona. O público japonês usa
   mais outros serviços. Os resultados descrevem a recepção *no MAL*, não na indústria
   ou no Japão.
2. **Viés de autosseleção nas notas.** O `score` é a média só de quem deu nota, e quem
   chega à segunda temporada é quem gostou da primeira. Esse viés é exatamente parte
   da hipótese de sobrevivência que investigamos, então precisa ser tratado na
   análise (comparando, por exemplo, `scored_by` e `members` ao longo da cadeia), e não
   pode ser lido como evidência direta de qualidade.
3. **Métricas cumulativas e momentâneas.** `members` e `score` são retratos do dia da
   coleta, não do lançamento. Obras antigas tiveram mais tempo para acumular membros;
   obras recentes ou em exibição ainda não estabilizaram. `members` conta qualquer
   pessoa que adicionou o anime à lista, inclusive "planeja assistir".
4. **Relações curadas manualmente.** As relações são editadas pela comunidade e podem
   ter inconsistências: vínculos ausentes, assimetrias (A cita B, mas B não cita A),
   e uso divergente de categorias. As fronteiras das franquias dependem dessa curadoria
   e dos tipos de relação escolhidos (seção 4).
5. **Granularidade das entradas.** O MAL separa temporadas de forma irregular: um
   mesmo "season 2" pode estar dividido em "Part 1" e "Part 2", e há recaps,
   especiais curtos, PVs e clipes musicais como entradas próprias. Isso infla o
   comprimento das cadeias e o número de nós; a análise deve filtrar por `tipo` e
   `duracao_min` quando necessário.
6. **Cobertura da coleta.** A API v2 não lista o catálogo. Os ids partem da base
   preliminar (anime-offline-database, versão de 04/07/2026) e crescem pelas relações;
   entradas criadas depois dessa versão e sem relação com nenhuma entrada conhecida
   ficam de fora. Relações que apontam para ids não coletados são descartadas do
   grafo e contabilizadas em `resumo.json` (`destinos_fora_do_catalogo`).
7. **Falhas de coleta.** Entradas que retornaram erro definitivo (404, 403 ou falha após
   todas as tentativas) ficam sem dados e são contabilizadas em `resumo.json`
   (`animes_com_erro_definitivo`).
8. **Conteúdo adulto.** A API pode omitir ou restringir entradas com classificação
   adulta. Quando elas são retornadas, o campo `nsfw` as identifica e a coluna
   `classificacao` permite filtrá-las. Franquias com entradas omitidas podem aparecer
   mais curtas do que realmente são.
9. **Termos de uso.** Os dados vêm da API oficial sob o *API License and Developer
   Agreement* do MAL: uso não comercial, sem scraping, sem armazenar dados pessoais de
   usuários (coletamos apenas metadados de anime e estatísticas agregadas). O MyAnimeList
   é a fonte dos dados. Os arquivos brutos não são redistribuídos publicamente.

## 8. Reprodução

Repositório: <https://github.com/AykOwO/mal-franquias> (privado)

**O que está no repositório.** Código (`src/`), a base preliminar (`data/aod/`), os
arquivos derivados e agregados (`data/processed/`) e as figuras. **O dado bruto da API
(`data/raw/anime.jsonl`, ~35 MB) não é versionado nem publicado**, por causa dos termos
de uso do MAL (seção 7, item 9). Quem quiser regenerá-lo precisa da própria chave.

**Rodar a partir dos arquivos derivados** (não precisa de chave):

```powershell
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Os scripts de análise leem apenas `data/processed/`.

**Regenerar o bruto e os derivados** (precisa de um Client ID do MAL, ver seção 2):

```powershell
$env:MAL_CLIENT_ID = "sua_chave"  # Linux/macOS: export MAL_CLIENT_ID=sua_chave
python src/coletar_anime.py       # ~8 a 10 h; pode ser interrompido e retomado
python src/construir_grafo.py     # gera data/processed/
```

A coleta de referência foi feita em 08–09/11/2026. Como `score` e `members` são o retrato
do dia, uma nova coleta dará valores um pouco diferentes.

**Autores:** Rafael Chang, Ayko Berger, Tiago Nunes (UFV, CCF427). Código sob licença MIT
(`LICENSE`); os dados seguem os termos de cada fonte.
