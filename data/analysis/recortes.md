# Recortes de análise

Gerado por `src/testar_recortes.py`. Todos os parâmetros vêm de `src/config.py`.

Regras: posição na franquia por `data_inicio` (datas incompletas completadas com o primeiro dia; desempate por `mal_id`), calculada **antes** de filtrar por nota. Séries de TV sem `data_inicio` ficam de fora porque não dá para ordená-las. A comparação de nota exige que a 1ª série da franquia tenha nota.

## Definição de franquia: amplo

Tipos de relação: sequel, prequel, side_story, parent_story, spin_off, alternative_version, alternative_setting, full_story, summary. Nós: 30.593; franquias: 20.786.

**Funil do recorte de séries de TV**

| Passo | Séries |
|---|---|
| entradas tipo TV | 8.737 |
| duração >= 15 min (ou sem duração e >= 6 ep.) | 5.425 |
| com data_inicio (podem ser ordenadas) | 5.341 |
| após política de conteúdo adulto (excluir_nsfw=False) | 5.341 |

**Adulto e status no recorte** (política atual: manter)

- `nsfw`: white: 5.151, gray: 190
- `classificacao`: pg_13: 2.932, pg: 781, g: 708, r: 618, r+: 251, nan: 51
- `status`: finished_airing: 5.258, currently_airing: 77, not_yet_aired: 6

**Franquias de TV por nº de séries de TV**

| Séries de TV na franquia | Franquias | % |
|---|---|---|
| 1 | 2.965 | 79,2% |
| 2 | 482 | 12,9% |
| 3 | 134 | 3,6% |
| 4 | 64 | 1,7% |
| 5 a 9 | 79 | 2,1% |
| 10 ou mais | 18 | 0,5% |

Franquias de TV: 3.742; **com 2+ séries de TV: 777** (20,8%); maior cadeia de TV: 31 séries.

Séries por posição (posição 5 em diante agrupada):

| Posição | Séries | Com nota |
|---|---|---|
| 1 | 3.742 | 3.183 |
| 2 | 777 | 684 |
| 3 | 295 | 257 |
| 4 | 161 | 137 |
| 5+ | 366 | 292 |

**Sensibilidade** (cada linha muda só um parâmetro em relação ao principal)

| cenário | séries TV | franquias TV | franquias com 2+ séries | séries com nota | franquias comparáveis | pares (sequência vs 1ª) |
|---|---|---|---|---|---|---|
| principal | 5.341 | 3.742 | 777 | 4.553 | 683 | 1.366 |
| scored_by >= 50 | 5.341 | 3.742 | 777 | 4.553 | 683 | 1.366 |
| scored_by >= 100 | 5.341 | 3.742 | 777 | 4.553 | 683 | 1.366 |
| scored_by >= 500 | 5.341 | 3.742 | 777 | 4.146 | 625 | 1.251 |
| scored_by >= 1000 | 5.341 | 3.742 | 777 | 3.889 | 593 | 1.173 |
| sem séries com < 8 episódios | 5.234 | 3.680 | 763 | 4.505 | 680 | 1.349 |
| só franquias estreadas a partir de 2000 | 4.162 | 2.952 | 619 | 3.488 | 534 | 996 |
| sem conteúdo adulto (classificação rx e r+) | 5.090 | 3.560 | 731 | 4.304 | 637 | 1.297 |

**Testes automáticos**

| Regra | Resultado |
|---|---|
| posição 1 aparece uma vez por franquia | OK |
| posições consecutivas (1..n) em cada franquia | OK |
| datas não decrescentes ao longo da posição | OK |
| n_tv bate com o nº de linhas da franquia | OK |
| todas são do tipo configurado | OK |
| nenhum mal_id repetido | OK |
| filtrar por nota não altera a posição | OK |
| toda nota usada tem scored_by >= 100 | OK |

## Definição de franquia: estrito

Tipos de relação: sequel, prequel. Nós: 30.593; franquias: 25.352.

**Funil do recorte de séries de TV**

| Passo | Séries |
|---|---|
| entradas tipo TV | 8.737 |
| duração >= 15 min (ou sem duração e >= 6 ep.) | 5.425 |
| com data_inicio (podem ser ordenadas) | 5.341 |
| após política de conteúdo adulto (excluir_nsfw=False) | 5.341 |

**Adulto e status no recorte** (política atual: manter)

- `nsfw`: white: 5.151, gray: 190
- `classificacao`: pg_13: 2.932, pg: 781, g: 708, r: 618, r+: 251, nan: 51
- `status`: finished_airing: 5.258, currently_airing: 77, not_yet_aired: 6

**Franquias de TV por nº de séries de TV**

| Séries de TV na franquia | Franquias | % |
|---|---|---|
| 1 | 3.329 | 81,8% |
| 2 | 493 | 12,1% |
| 3 | 133 | 3,3% |
| 4 | 51 | 1,3% |
| 5 a 9 | 58 | 1,4% |
| 10 ou mais | 6 | 0,1% |

Franquias de TV: 4.070; **com 2+ séries de TV: 741** (18,2%); maior cadeia de TV: 31 séries.

Séries por posição (posição 5 em diante agrupada):

| Posição | Séries | Com nota |
|---|---|---|
| 1 | 4.070 | 3.493 |
| 2 | 741 | 651 |
| 3 | 248 | 212 |
| 4 | 115 | 94 |
| 5+ | 167 | 103 |

**Sensibilidade** (cada linha muda só um parâmetro em relação ao principal)

| cenário | séries TV | franquias TV | franquias com 2+ séries | séries com nota | franquias comparáveis | pares (sequência vs 1ª) |
|---|---|---|---|---|---|---|
| principal | 5.341 | 4.070 | 741 | 4.553 | 650 | 1.058 |
| scored_by >= 50 | 5.341 | 4.070 | 741 | 4.553 | 650 | 1.058 |
| scored_by >= 100 | 5.341 | 4.070 | 741 | 4.553 | 650 | 1.058 |
| scored_by >= 500 | 5.341 | 4.070 | 741 | 4.146 | 602 | 972 |
| scored_by >= 1000 | 5.341 | 4.070 | 741 | 3.889 | 578 | 930 |
| sem séries com < 8 episódios | 5.234 | 3.996 | 727 | 4.505 | 646 | 1.042 |
| só franquias estreadas a partir de 2000 | 4.276 | 3.199 | 631 | 3.597 | 547 | 874 |
| sem conteúdo adulto (classificação rx e r+) | 5.090 | 3.874 | 700 | 4.304 | 609 | 1.003 |

**Testes automáticos**

| Regra | Resultado |
|---|---|
| posição 1 aparece uma vez por franquia | OK |
| posições consecutivas (1..n) em cada franquia | OK |
| datas não decrescentes ao longo da posição | OK |
| n_tv bate com o nº de linhas da franquia | OK |
| todas são do tipo configurado | OK |
| nenhum mal_id repetido | OK |
| filtrar por nota não altera a posição | OK |
| toda nota usada tem scored_by >= 100 | OK |

