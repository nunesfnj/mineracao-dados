# Validação dos dados

Gerado por `src/validar_dados.py` a partir de `data/processed/`. Nada foi corrigido ou filtrado aqui: o script só mede.

- Nós: 30.593; arestas do grafo: 11.395; relações brutas: 31.796; franquias: 20.786

## 1. Integridade do grafo

| Checagem | Resultado |
|---|---|
| ids de nó únicos | OK |
| sem laços (aresta de um nó para ele mesmo) | OK |
| sem arestas duplicadas | OK |
| arestas gravadas com no_a < no_b (sem par invertido duplicado) | OK |
| toda aresta tem os dois nós em nos.csv | OK |
| soma dos tamanhos das franquias = nº de nós | OK |
| tamanho_franquia de nos.csv bate com franquias.csv | OK |
| grau de nos.csv = grau recalculado pelas arestas | OK |
| destinos das relações brutas todos presentes em nos.csv | OK |

## 2. Simetria das relações brutas

Para cada relação A→B, procura-se B→A. "Qualquer tipo" aceita qualquer relação de volta; "tipo esperado" exige o inverso da convenção do MAL (sequel↔prequel, side_story/spin_off↔parent_story, full_story↔summary; os demais são simétricos).

| relacao | n | sem_volta | assimetria_qualquer_tipo | sem_tipo_esperado | assimetria_tipo_esperado |
|---|---|---|---|---|---|
| other | 7593 | 405 | 5,3% | 617 | 8,1% |
| sequel | 5263 | 78 | 1,5% | 105 | 2,0% |
| prequel | 5238 | 57 | 1,1% | 80 | 1,5% |
| parent_story | 2902 | 144 | 5,0% | 332 | 11,4% |
| side_story | 2575 | 103 | 4,0% | 168 | 6,5% |
| alternative_version | 2353 | 96 | 4,1% | 144 | 6,1% |
| character | 2238 | 196 | 8,8% | 248 | 11,1% |
| alternative_setting | 1428 | 56 | 3,9% | 93 | 6,5% |
| full_story | 744 | 33 | 4,4% | 50 | 6,7% |
| spin_off | 732 | 63 | 8,6% | 103 | 14,1% |
| summary | 730 | 3 | 0,4% | 36 | 4,9% |

Total: 1.234 de 31.796 relações (3,9%) não têm volta em nenhum tipo.

Entre as relações de franquia (9 tipos), 633 existem em uma só direção; no grafo não dirigido elas viram aresta mesmo assim, o que é o comportamento desejado. Isso vai para as limitações (relações curadas manualmente).

## 3. Valores faltantes

Atenção: `episodios`, `scored_by`, `members` e `popularity` vêm como inteiros, e o valor **0 significa "sem dado"** (a API devolve 0). Aqui o 0 é contado como faltante.

| Campo | N | % dos nós |
|---|---|---|
| score (sem nota) | 10125 | 33,1% |
| data_inicio ausente | 843 | 2,8% |
| duracao_min ausente | 779 | 2,5% |
| tipo ausente | 0 | 0,0% |
| ano ausente | 843 | 2,8% |
| episodios = 0 (desconhecido) | 662 | 2,2% |
| scored_by = 0 | 478 | 1,6% |
| members = 0 | 116 | 0,4% |
| fonte ausente | 2682 | 8,8% |
| classificacao ausente | 495 | 1,6% |
| estudios vazio | 11990 | 39,2% |

- Nós com `scored_by < 50`: **6.352** (20,8%). Esses nós **não devem entrar** nas comparações de nota.
- Nós com nota mas `scored_by < 50`: 0. **A menor `scored_by` entre os nós com nota é 101**: a API só devolve a nota média (`mean`) quando há mais de 100 avaliadores. Logo, o corte `scored_by >= 50` não elimina nenhum nó que já tenha nota; o que restringe de fato são os cortes mais altos (500, 1000).
- Nós sem nota: 10.125; destes, 3.773 têm `scored_by >= 50` e 451 têm `scored_by > 100` mesmo assim sem `mean` (a API omite a nota por critério próprio). Para as comparações de nota, vale `score` não nulo.

Faltantes por tipo (recorte de interesse, séries de TV):

| TV | N |
|---|---|
| séries de TV | 8737 |
| sem nota | 3217 |
| scored_by < 50 | 2610 |
| sem duracao_min | 240 |
| sem data_inicio | 468 |
| episodios = 0 | 277 |

Campos sempre vazios na API v2: `favorites`, `temas`, `demografia`.

## 4. Entradas que não são anime narrativo

| tipo | n | pct | isolados | % isolados do tipo |
|---|---|---|---|---|
| tv | 8737 | 28,6% | 3770 | 43,1% |
| movie | 5068 | 16,6% | 2932 | 57,9% |
| music | 4559 | 14,9% | 4302 | 94,4% |
| ona | 4425 | 14,5% | 2348 | 53,1% |
| ova | 4271 | 14,0% | 2571 | 60,2% |
| special | 1771 | 5,8% | 408 | 23,0% |
| tv_special | 815 | 2,7% | 245 | 30,1% |
| cm | 519 | 1,7% | 479 | 92,3% |
| pv | 367 | 1,2% | 326 | 88,8% |
| unknown | 61 | 0,2% | 39 | 63,9% |

Dos 17.420 nós isolados, 5.107 (29,3%) são `music`/`cm`/`pv` e 5.799 (33,3%) são de algum tipo curto/auxiliar (music, cm, pv, special, tv_special, unknown). Esses tipos inflam o número de franquias de tamanho 1.

## 5. Franquias gigantes

| franquia_id | tamanho | raiz_titulo | primeiro_lancamento | ultimo_lancamento | tv | movie | ova | ona | special | tv_special | music | cm | pv | %_TV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 131 | Kidou Senshi Gundam | 1979-04-07 | 2027-04 | 29 | 34 | 20 | 17 | 24 | 7 | 0 | 0 | 0 | 22,1% |
| 1 | 131 | Lupin III: Pilot Film | 1969 | 2027-01-09 | 14 | 49 | 21 | 3 | 6 | 37 | 0 | 1 | 0 | 10,7% |
| 2 | 108 | Doraemon | 1973-04-01 | 2027-03-05 | 6 | 92 | 1 | 0 | 7 | 2 | 0 | 0 | 0 | 5,6% |
| 3 | 107 | Sore Ike! Anpanman | 1988-10-03 | 2026-06-26 | 1 | 69 | 6 | 0 | 0 | 31 | 0 | 0 | 0 | 0,9% |
| 4 | 98 | Pokemon | 1997-04-01 | 2023-01-13 | 13 | 38 | 7 | 6 | 14 | 19 | 0 | 0 | 1 | 13,3% |
| 5 | 75 | One Piece: Taose! Kaizoku Ganzack | 1998-07-26 | 2027-02 | 2 | 23 | 4 | 3 | 4 | 38 | 0 | 1 | 0 | 2,7% |
| 6 | 67 | Hakushon Daimaou | 1969-10-05 | 2024-07-06 | 35 | 11 | 16 | 3 | 1 | 0 | 0 | 0 | 1 | 52,2% |
| 7 | 62 | Change Our Mirai! | 2015-07-18 | 2022-11-08 | 0 | 0 | 0 | 0 | 0 | 0 | 62 | 0 | 0 | 0,0% |
| 8 | 55 | Futari wa Precure | 2004-02-01 | 2027 | 26 | 28 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 47,3% |
| 9 | 54 | Xi Yangyang Yu Hui Tailang | 2005-08-03 | 2026-01-23 | 35 | 10 | 0 | 9 | 0 | 0 | 0 | 0 | 0 | 64,8% |

Componentes com o tamanho máximo (131): id 0 (Kidou Senshi Gundam), id 1 (Lupin III: Pilot Film).
Conferência: os dois componentes têm 0 ids em comum e 0 títulos em comum (se ambos forem 0, é coincidência de tamanho, não duplicação).

Franquias com 50+ nós: 10; elas têm 888 nós, dos quais 18,1% são TV e 69,8% são filme/especial/OVA.
Franquias longas de crianças (Doraemon, Anpanman, Pokémon, Precure) são grandes por acumularem muitos filmes e especiais ligados por `parent_story`/`side_story`; isso não é erro, mas pesa em análises por posição na cadeia.

## 6. Datas

- `ano` > 2026: 166 nós. Por status: not_yet_aired: 166.
  Anos presentes: 2027, 2028; são anúncios futuros (`not_yet_aired`), não erro.
- `ano` < 1917: 0.
- `data_inicio` ausente: 843 (2,8%).
- `data_inicio` incompleta: só ano (3.609) ou ano-mês (782); a ordem dentro da franquia fica ambígua nesses casos.

Ambiguidade da ordem na franquia (ordenação por `data_inicio`):

| recorte | franquias com 2+ entradas datadas | empate na 1ª data | 1ª data incompleta |
|---|---|---|---|
| todas as entradas | 3259 | 78 | 272 |
| só séries de TV | 1166 | 15 | 100 |

Empates e datas incompletas exigem desempate (ex.: `mal_id`); a Etapa 3 registra a regra. Além disso, o MAL pode dividir uma temporada em "Part 1/Part 2" e cadastrar recaps, o que também desloca a posição.

## 7. Cobertura da coleta

- Semente (anime-offline-database, versão de 04/07/2026): 30.561 ids.
- Coletados: 30.593 ids; descobertos pelas relações (fora da semente): **195**; ids da semente sem dado (erro 404): **163**.
- Esses ids sem dado são, em geral, entradas removidas do MAL desde a versão da base preliminar; a lista abaixo permite conferir à mão.

IDs sem dado (163): 36641, 40147, 43868, 43888, 48050, 54263, 55303, 55395, 56223, 56225, 56226, 56227, 56471, 56747, 56760, 58020, 58021, 58022, 58062, 58118, 58477, 58654, 58689, 58700, 58930, 59077, 59341, 59761, 59905, 60106, 60123, 60196, 60245, 60247, 60476, 60527, 60599, 60624, 60661, 60698, 60716, 60725, 60735, 60834, 60875, 60876, 60912, 60954, 60956, 60971, 61010, 61019, 61050, 61053, 61079, 61117, 61245, 61305, 61306, 61320, 61347, 61573, 61586, 61739, 61741, 61840, 61878, 61898, 61907, 62103, 62118, 62119, 62137, 62307, 62310, 62384, 62985, 63103, 63201, 63264, 63281, 63329, 63348, 63354, 63369, 63377, 63410, 63498, 63515, 63545, 63665, 63666, 63670, 63671, 63672, 63673, 63674, 63675, 63676, 63677, 63678, 63679, 63680, 63681, 63682, 63683, 63684, 63685, 63687, 63689, 63731, 63742, 63744, 63804, 63834, 63866, 63870, 63871, 63872, 63874, 63875, 63879, 63880, 63891, 63904, 63907, 63908, 63914, 63977, 63991, 64024, 64072, 64121, 64123, 64124, 64136, 64167, 64168, 64169, 64170, 64172, 64202, 64219, 64220, 64222, 64237, 64239, 64241, 64242, 64261, 64283, 64286, 64304, 64403, 64465, 64475, 64514, 64518, 64525, 64526, 64533, 64545, 64549

Tipos desses ids na base preliminar: SPECIAL: 89, ONA: 51, MOVIE: 13, TV: 5, OVA: 3, UNKNOWN: 2.

Animes descobertos pelas relações (195): por tipo, ona: 49, music: 46, tv: 39, movie: 23, pv: 15, ova: 9, unknown: 7, special: 3, cm: 2, tv_special: 2; ano mínimo/máximo: 1988/2028.

## 8. Retrato do dia

`score`, `scored_by` e `members` são os valores do dia da coleta (08–09/11/2026), não da época do lançamento. Consequências para a análise:

- obras antigas tiveram mais tempo para acumular membros e avaliadores;
- obras em exibição (`currently_airing`) ainda não estabilizaram;
- `members` inclui quem só marcou "planeja assistir".

| status | n | pct |
|---|---|---|
| finished_airing | 29763 | 97,3% |
| not_yet_aired | 477 | 1,6% |
| currently_airing | 353 | 1,2% |

Entradas em exibição na coleta: 353. A Etapa 3 deve decidir se as exclui das comparações de nota.

