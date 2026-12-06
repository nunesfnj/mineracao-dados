# Estrutura da rede de franquias

Gerado por `src/estrutura_rede.py` (semente fixa = 42). Quatro grafos: **amplo** (9 tipos de relação), **estrito** (só sequel/prequel) e, para cada um, o **subgrafo induzido pelas séries de TV** do recorte de `config.py`. "Inteira" inclui os nós isolados; "sem isolados" só os nós com grau ≥ 1. Distâncias e centralidades dos grafos reais são **exatas** (todas as componentes têm no máximo 131 nós).

## 1. Visão geral e métricas básicas

**Rede inteira (com isolados)**

| Métrica | amplo | amplo, só TV | estrito | estrito, só TV |
|---|---|---|---|---|
| Nós | 30.593 | 5.341 | 30.593 | 5.341 |
| Arestas | 11.395 | 1.848 | 5.341 | 1.164 |
| Grau médio | 0,745 | 0,692 | 0,349 | 0,436 |
| Grau máximo | 106 | 23 | 7 | 5 |
| Componentes | 20.786 | 3.888 | 25.352 | 4.184 |
| Nós isolados | 17.420 | 3.125 | 22.722 | 3.468 |
| Maior componente (nós) | 131 | 31 | 62 | 18 |
| Fração na maior componente | 0,4% | 0,6% | 0,2% | 0,3% |
| Clusterização média (local) | 0,042 | 0,035 | 0,005 | 0,002 |
| Transitividade (global) | 0,266 | 0,857 | 0,100 | 0,026 |
| Triângulos | 3.661 | 2.020 | 104 | 4 |
| Assortatividade de grau | 0,068 | 0,966 | 0,356 | 0,192 |
| Caminho médio (maior componente) | 3,604 | 6,406 | 21,000 | 4,203 |
| Diâmetro (maior componente) | 10 | 18 | 61 | 10 |

**Rede sem isolados**

| Métrica | amplo | amplo, só TV | estrito | estrito, só TV |
|---|---|---|---|---|
| Nós | 13.173 | 2.216 | 7.871 | 1.873 |
| Arestas | 11.395 | 1.848 | 5.341 | 1.164 |
| Grau médio | 1,730 | 1,668 | 1,357 | 1,243 |
| Grau máximo | 106 | 23 | 7 | 5 |
| Componentes | 3.366 | 763 | 2.630 | 716 |
| Nós isolados | 0 | 0 | 0 | 0 |
| Maior componente (nós) | 131 | 31 | 62 | 18 |
| Fração na maior componente | 1,0% | 1,4% | 0,8% | 1,0% |
| Clusterização média (local) | 0,097 | 0,085 | 0,019 | 0,006 |
| Transitividade (global) | 0,266 | 0,857 | 0,100 | 0,026 |
| Triângulos | 3.661 | 2.020 | 104 | 4 |
| Assortatividade de grau | 0,068 | 0,966 | 0,356 | 0,192 |
| Caminho médio (maior componente) | 3,604 | 6,406 | 21,000 | 4,203 |
| Diâmetro (maior componente) | 10 | 18 | 61 | 10 |

A clusterização média sobre a rede inteira conta os isolados como 0. Valores baixos de clusterização são esperados: a rede é quase uma coleção de cadeias e árvores.

## 2. Grau e lei de potência

| Grafo | Nós com k ≥ 1 | α | k_min | Nós na cauda | D (KS) |
|---|---|---|---|---|---|
| amplo | 13.173 | 2,98 | 6 | 277 | 0,058 |
| amplo, só TV | 2.216 | 2,50 | 1 | 2.216 | 0,068 |
| estrito | 7.871 | 2,66 | 1 | 7.871 | 0,106 |
| estrito, só TV | 1.873 | 2,99 | 1 | 1.873 | 0,068 |

Ajuste de lei de potência **discreta** (pacote `powerlaw`, k_min estimado por mínimo KS) e razão de verossimilhança contra alternativas (R > 0 favorece a potência pura; só se interpreta com p < 0,1):

- **amplo**: log-normal: inconclusivo (R=-4,05, p=0,31); exponencial: favorece a potência pura (R=56,62, p=0,000); potência truncada: inconclusivo (R=0,00, p=1,00).
- **amplo, só TV**: log-normal: favorece a alternativa (R=-28,94, p=0,015); exponencial: favorece a potência pura (R=237,07, p=0,000); potência truncada: favorece a alternativa (R=-9,14, p=0,000).
- **estrito**: log-normal: favorece a alternativa (R=-1187,57, p=0,000); exponencial: favorece a alternativa (R=-810,93, p=0,000); potência truncada: favorece a alternativa (R=-810,93, p=0,000).
- **estrito, só TV**: log-normal: favorece a alternativa (R=-202,40, p=0,000); exponencial: favorece a alternativa (R=-130,34, p=0,000); potência truncada: favorece a alternativa (R=-130,34, p=0,000).

Não se afirma que a rede é "livre de escala" sem que a potência vença as alternativas; com grau máximo pequeno (dezenas), o intervalo de ajuste é curto.

**15 maiores graus (amplo)**

| mal_id | titulo | tipo | grau | franquia_id |
|---|---|---|---|---|
| 1960 | Sore Ike! Anpanman | tv | 106 | 3 |
| 21 | One Piece | tv | 74 | 5 |
| 235 | Meitantei Conan | tv | 67 | 1 |
| 2471 | Doraemon (1979) | tv | 49 | 2 |
| 80 | Kidou Senshi Gundam | tv | 48 | 0 |
| 1412 | Lupin III | tv | 44 | 1 |
| 966 | Crayon Shin-chan | tv | 43 | 2 |
| 1534 | Futari wa Precure: Splash☆Star | tv | 33 | 8 |
| 813 | Dragon Ball Z | tv | 31 | 12 |
| 3692 | Yes! Precure 5 GoGo! | tv | 31 | 8 |
| 1929 | Futari wa Precure: Max Heart | tv | 30 | 8 |
| 5684 | Fresh Precure! | tv | 30 | 8 |
| 527 | Pokemon | tv | 29 | 4 |
| 7645 | Heartcatch Precure! | tv | 29 | 8 |
| 603 | Futari wa Precure | tv | 28 | 8 |

**15 maiores graus (estrito)**

| mal_id | titulo | tipo | grau | franquia_id |
|---|---|---|---|---|
| 3000 | Taiho Shichau zo: Full Throttle | tv | 7 | 72 |
| 1372 | Taiho Shichau zo (TV) | tv | 6 | 72 |
| 1577 | Taiho Shichau zo | ova | 6 | 72 |
| 2011 | Taiho Shichau zo Special | tv | 6 | 72 |
| 2013 | Taiho Shichau zo The Movie | movie | 6 | 72 |
| 2014 | Taiho Shichau zo: Second Season | tv | 6 | 72 |
| 4162 | Taiho Shichau zo: Nagisa no Koutsuu Yuudou | tv_special | 6 | 72 |
| 1495 | Maetel Legend | ova | 5 | 26 |
| 8158 | Gegege no Kitarou: Jigoku-hen | tv | 5 | 141 |
| 11741 | Fate/Zero 2nd Season | tv | 5 | 33 |
| 45455 | Maiquan Keke Bao Dao Qiyu Ji | tv | 5 | 41 |
| 48 | .hack//Sign | tv | 4 | 92 |
| 84 | Kidou Senshi Gundam 0083: Stardust Memory | ova | 4 | 3 |
| 85 | Kidou Senshi Zeta Gundam | tv | 4 | 3 |
| 88 | Kidou Senshi Gundam F91 | movie | 4 | 3 |

## 3. Componentes (= franquias)

| Grafo | Componentes | Isolados | Com 2+ nós | Maior | Fração na maior | Mediana (2+) | Média (2+) |
|---|---|---|---|---|---|---|---|
| amplo | 20.786 | 17.420 | 3.366 | 131 | 0,4% | 2,0 | 3,91 |
| amplo, só TV | 3.888 | 3.125 | 763 | 31 | 0,6% | 2,0 | 2,90 |
| estrito | 25.352 | 22.722 | 2.630 | 62 | 0,2% | 2,0 | 2,99 |
| estrito, só TV | 4.184 | 3.468 | 716 | 18 | 0,3% | 2,0 | 2,62 |

Aqui **componente = franquia**. A distribuição de tamanhos está na figura `estrutura_painel.png` (c).

## 4. Modularidade

| Grafo | Q da partição em componentes | Componentes com 10+ nós | Nós nelas | Comunidades (Louvain) | Q Louvain (10+ nós) |
|---|---|---|---|---|---|
| amplo | 0,997 | 182 | 3.726 | 184 | 0,985 |
| amplo, só TV | 0,978 | 15 | 217 | 16 | 0,722 |
| estrito | 0,999 | 42 | 629 | 44 | 0,970 |
| estrito, só TV | 0,997 | 7 | 87 | 8 | 0,861 |

A modularidade da partição em componentes é muito alta porque **não há arestas entre franquias**: a divisão em franquias já é a estrutura de comunidades. O Q do Louvain no conjunto das componentes com 10+ nós também é inflado por essa separação (o nº de comunidades fica quase igual ao de componentes), então ele **não** mede a estrutura interna das franquias. A tabela abaixo roda o Louvain (semente fixa) **dentro** de cada uma das 5 maiores componentes.

**amplo**

| Componente | Nós | Arestas | Comunidades | Q (dentro da franquia) |
|---|---|---|---|---|
| 1 | 131 | 195 | 13 | 0,680 |
| 2 | 131 | 149 | 10 | 0,574 |
| 3 | 108 | 129 | 4 | 0,523 |
| 4 | 107 | 108 | 3 | 0,035 |
| 5 | 98 | 127 | 7 | 0,664 |

**estrito**

| Componente | Nós | Arestas | Comunidades | Q (dentro da franquia) |
|---|---|---|---|---|
| 1 | 62 | 61 | 8 | 0,757 |
| 2 | 32 | 34 | 4 | 0,641 |
| 3 | 28 | 27 | 6 | 0,644 |
| 4 | 24 | 27 | 7 | 0,569 |
| 5 | 20 | 19 | 4 | 0,586 |

## 5. Clusterização

Clusterização média local, transitividade global e nº de triângulos estão na tabela da seção 1. Para entender os valores, a tabela abaixo mede o quanto as franquias são árvores (componente com arestas = nós − 1, ou seja, sem nenhum ciclo) e o maior clique.

| Grafo | Componentes (2+ nós) | São árvores | % árvores | Nós em algum triângulo | Maior clique (nós) |
|---|---|---|---|---|---|
| amplo | 3.366 | 2.966 | 88,1% | 1.850 | 21 |
| amplo, só TV | 763 | 713 | 93,4% | 224 | 21 |
| estrito | 2.630 | 2.559 | 97,3% | 199 | 7 |
| estrito, só TV | 716 | 710 | 99,2% | 12 | 3 |

Um clique grande indica várias entradas ligadas todas entre si (com transitividade alta e poucos nós, a clusterização global fica alta mesmo com clusterização média baixa).

## 6. Distâncias

| Grafo | Componentes (2+ nós) | Diâmetro médio | Diâmetro mediano | Diâmetro máximo | Caminho médio (média) | Caminho médio (máx.) |
|---|---|---|---|---|---|---|
| amplo | 3.366 | 2,00 | 1,0 | 49 | 1,36 | 17,84 |
| amplo, só TV | 763 | 1,68 | 1,0 | 18 | 1,23 | 6,41 |
| estrito | 2.630 | 1,92 | 1,0 | 61 | 1,31 | 21,00 |
| estrito, só TV | 716 | 1,59 | 1,0 | 12 | 1,20 | 4,67 |

Cada componente é tratada separadamente (não há caminho entre franquias). Valores exatos; o detalhe por componente está em `distancias_*.csv`.

## 7. Centralidade

Grau, intermediação, proximidade e PageRank nas 5 maiores componentes de cada grafo (tabela completa em `centralidade_top10.csv`). Abaixo, a maior componente.

**Maior componente, amplo** (franquia 0, 131 nós)

| # | grau | intermediacao | proximidade | pagerank |
|---|---|---|---|---|
| 1 | Kidou Senshi Gundam (tv) | Kidou Senshi Gundam (tv) | Kidou Senshi Gundam (tv) | Kidou Senshi Gundam (tv) |
| 2 | Kidou Senshi Zeta Gundam (tv) | Kidou Senshi Gundam SEED (tv) | Kidou Senshi Gundam: Hikar (special) | Kidou Senshi Zeta Gundam (tv) |
| 3 | Kidou Senshi Gundam: Hikar (special) | Kidou Senshi Gundam: Hikar (special) | Gundam Evolve (ova) | Kidou Senshi Gundam: Hikar (special) |
| 4 | Kidou Senshi Gundam 0083:  (ova) | Gundam: G no Reconguista (tv) | Kidou Senshi Zeta Gundam (tv) | Gundam: G no Reconguista (tv) |
| 5 | Gundam: G no Reconguista (tv) | Kidou Senshi SD Gundam Mk- (special) | Kidou Senshi Gundam 0083:  (ova) | Kidou Senshi Gundam 0083:  (ova) |
| 6 | Kidou Senshi Gundam Unicor (ova) | Kidou Senshi Gundam SEED D (tv) | Kidou Senshi Gundam Unicor (special) | Kidou Senshi Gundam SEED (tv) |
| 7 | Kidou Senshi Gundam: Gyaku (movie) | Gundam Build Divers (tv) | Kidou Senshi Gundam SEED (tv) | Kidou Senshi Gundam Unicor (ova) |
| 8 | Kidou Senshi Gundam SEED (tv) | Gundam Build Fighters (tv) | Kidou Senshi Gundam 0080:  (ova) | Gundam Evolve (ova) |
| 9 | Gundam Evolve (ova) | Kidou Senshi Gundam: Suise (tv) | Gundam: G no Reconguista (tv) | Kidou Senshi Gundam SEED D (tv) |
| 10 | Kidou Senshi Gundam ZZ (tv) | Kidou Senshi Gundam 00 (tv) | Kidou Senshi Gundam: Dai 0 (ova) | Kidou Senshi Gundam: Suise (tv) |

Tipos dos 10 de maior intermediação: tv: 8, special: 2. Alta intermediação significa estar no caminho mais curto entre muitos pares de entradas da mesma franquia.

**Maior componente, estrito** (franquia 0, 62 nós)

| # | grau | intermediacao | proximidade | pagerank |
|---|---|---|---|---|
| 1 | Still (music) | Ever Green Never End (music) | Ever Green Never End (music) | Brilliant Better (music) |
| 2 | Brilliant Better (music) | Issei Kiyuukyoku: Divertim (music) | Issei Kiyuukyoku: Divertim (music) | Chou Rock The Party (music) |
| 3 | Fortissimo Bell (music) | Sayonara Freeway (music) | Sayonara Freeway (music) | Fortissimo Bell (music) |
| 4 | Watashi no Naka no Gensou- (music) | Agitation! (music) | Agitation! (music) | Shikisai Kajou no Diary Mu (music) |
| 5 | Detarame Rock & Roll Theor (music) | Fire Me Up (music) | Fire Me Up (music) | Watashi no Naka no Gensou- (music) |
| 6 | Heart Beat (music) | Shout Our Evidence! (music) | Shout Our Evidence! (music) | Kotoba Uta (music) |
| 7 | Muteki We Are One!! (music) | Light Speed Days (music) | Light Speed Days (music) | Detarame Rock & Roll Theor (music) |
| 8 | Dokidoki Dream!!! (music) | "Star"t (music) | "Star"t (music) | Forever and... (music) |
| 9 | Moushin Soloist Life! (music) | Black'n White Jammin' Cats (music) | Black'n White Jammin' Cats (music) | Heart Beat (music) |
| 10 | My Dearest Song (music) | Tanitsu Shikousei Overbloo (music) | Tanitsu Shikousei Overbloo (music) | Starting Over (music) |

Tipos dos 10 de maior intermediação: music: 10. Alta intermediação significa estar no caminho mais curto entre muitos pares de entradas da mesma franquia.

## 8. Assortatividade

**amplo**

| Atributo | Coeficiente | Nós com dado válido | Nós usados (com aresta) | Arestas usadas |
|---|---|---|---|---|
| grau | 0,068 | 30.593 | 13.173 | 11.395 |
| tipo | 0,293 | 30.593 | 13.173 | 11.395 |
| fonte | 0,940 | 27.911 | 11.983 | 10.338 |
| estudio_principal | 0,816 | 18.603 | 10.067 | 8.904 |
| score | 0,663 | 20.468 | 9.772 | 8.690 |
| ano | 0,745 | 29.750 | 12.807 | 11.091 |
| members | 0,244 | 30.477 | 13.152 | 11.380 |

**estrito**

| Atributo | Coeficiente | Nós com dado válido | Nós usados (com aresta) | Arestas usadas |
|---|---|---|---|---|
| grau | 0,356 | 30.593 | 7.871 | 5.341 |
| tipo | 0,644 | 30.593 | 7.871 | 5.341 |
| fonte | 0,967 | 27.911 | 7.289 | 4.933 |
| estudio_principal | 0,853 | 18.603 | 5.907 | 3.989 |
| score | 0,877 | 20.468 | 5.587 | 3.756 |
| ano | 0,909 | 29.750 | 7.591 | 5.150 |
| members | 0,720 | 30.477 | 7.868 | 5.339 |

**amplo, só TV**

| Atributo | Coeficiente | Nós com dado válido | Nós usados (com aresta) | Arestas usadas |
|---|---|---|---|---|
| grau | 0,966 | 5.341 | 2.216 | 1.848 |
| tipo | – | 5.341 | 2.216 | 1.848 |
| fonte | 0,947 | 4.977 | 2.062 | 1.723 |
| estudio_principal | 0,766 | 4.716 | 1.962 | 1.656 |
| score | 0,702 | 4.626 | 1.949 | 1.646 |
| ano | 0,688 | 5.341 | 2.216 | 1.848 |
| members | 0,687 | 5.341 | 2.216 | 1.848 |

**estrito, só TV**

| Atributo | Coeficiente | Nós com dado válido | Nós usados (com aresta) | Arestas usadas |
|---|---|---|---|---|
| grau | 0,192 | 5.341 | 1.873 | 1.164 |
| tipo | – | 5.341 | 1.873 | 1.164 |
| fonte | 0,974 | 4.977 | 1.746 | 1.072 |
| estudio_principal | 0,845 | 4.716 | 1.629 | 991 |
| score | 0,847 | 4.626 | 1.618 | 982 |
| ano | 0,872 | 5.341 | 1.873 | 1.164 |
| members | 0,829 | 5.341 | 1.873 | 1.164 |

Atributos categóricos: `attribute_assortativity_coefficient`; numéricos (nota, ano, membros): `numeric_assortativity_coefficient`, só nos nós com dado válido (`members` > 0). O "N usado" é a coluna de arestas. Coeficiente próximo de 1 = obras ligadas tendem a ter o mesmo valor.

## 9. Comparação com redes típicas (modelos nulos)

Modelos com o mesmo número de nós e arestas, 10 réplicas cada (semente fixa). Erdős–Rényi G(n,m); configuração com a mesma sequência de graus (laços e arestas paralelas removidos); Barabási–Albert com m=1 (aproximado, só para a rede sem isolados, pois com isolados não há como fixar m). Média ± desvio-padrão. Nos nulos que formam componente gigante, caminho médio e diâmetro são **estimados por amostra** de fontes (o diâmetro é limite inferior).

**amplo, inteira** (real: 30.593 nós, 11.395 arestas)

| Métrica | Real | Erdős–Rényi G(n,m) | Configuração (mesmos graus) |
|---|---|---|---|
| Clusterização média | 0,042 | 0,00000 ± 0,00000 | 0,00008 ± 0,00006 |
| Transitividade | 0,266 | 0,00000 ± 0,00000 | 0,00037 ± 0,00020 |
| Componentes | 20.786 | 19.198,3 ± 0,5 | 19.656,5 ± 12,8 |
| Isolados | 17.420 | 14.542,3 ± 43,9 | 17.420,1 ± 0,3 |
| Maior componente (nós) | 131 | 63,4 ± 14,7 | 6.934,0 ± 71,2 |
| Fração na maior | 0,004 | 0,002 ± 0,000 | 0,227 ± 0,002 |
| Grau máximo | 106 | 6,3 ± 0,7 | 104,4 ± 1,6 |
| Assortatividade de grau | 0,068 | -0,001 ± 0,010 | -0,008 ± 0,008 |
| Caminho médio (maior comp.) | 3,604 | 8,876 ± 1,479 | 9,798 ± 0,303 |
| Diâmetro (maior comp.) | 10 | 22,000 ± 4,522 | 31,000 ± 2,667 |

**amplo, sem isolados** (real: 13.173 nós, 11.395 arestas)

| Métrica | Real | Erdős–Rényi G(n,m) | Configuração (mesmos graus) | Barabási–Albert (m=1) |
|---|---|---|---|---|
| Clusterização média | 0,097 | 0,00010 ± 0,00011 | 0,00014 ± 0,00007 | 0,00000 ± 0,00000 |
| Transitividade | 0,266 | 0,00018 ± 0,00017 | 0,00043 ± 0,00015 | 0,00000 ± 0,00000 |
| Componentes | 3.366 | 2.900,2 ± 38,9 | 2.256,0 ± 19,9 | 1,0 ± 0,0 |
| Isolados | 0 | 2.336,2 ± 44,1 | 0,3 ± 0,5 | 0,0 ± 0,0 |
| Maior componente (nós) | 131 | 9.288,1 ± 49,8 | 6.901,9 ± 77,3 | 13.173,0 ± 0,0 |
| Fração na maior | 0,010 | 0,705 ± 0,004 | 0,524 ± 0,006 | 1,000 ± 0,000 |
| Grau máximo | 106 | 8,6 ± 0,7 | 104,8 ± 1,6 | 228,3 ± 82,9 |
| Assortatividade de grau | 0,068 | -0,003 ± 0,007 | -0,005 ± 0,004 | -0,055 ± 0,013 |
| Caminho médio (maior comp.) | 3,604 | 15,384 ± 0,317 | 9,737 ± 0,195 | 9,521 ± 0,445 |
| Diâmetro (maior comp.) | 10 | 35,300 ± 1,337 | 30,700 ± 2,359 | 24,900 ± 2,470 |

**estrito, inteira** (real: 30.593 nós, 5.341 arestas)

| Métrica | Real | Erdős–Rényi G(n,m) | Configuração (mesmos graus) |
|---|---|---|---|
| Clusterização média | 0,005 | 0,00000 ± 0,00000 | 0,00001 ± 0,00002 |
| Transitividade | 0,100 | 0,00000 ± 0,00000 | 0,00010 ± 0,00030 |
| Componentes | 25.352 | 25.252,0 ± 0,0 | 25.252,6 ± 1,3 |
| Isolados | 22.722 | 21.602,8 ± 38,9 | 22.722,4 ± 0,8 |
| Maior componente (nós) | 62 | 12,9 ± 1,4 | 26,5 ± 5,1 |
| Fração na maior | 0,002 | 0,000 ± 0,000 | 0,001 ± 0,000 |
| Grau máximo | 7 | 4,7 ± 0,7 | 7,0 ± 0,0 |
| Assortatividade de grau | 0,356 | -0,001 ± 0,009 | 0,000 ± 0,014 |
| Caminho médio (maior comp.) | 21,000 | 3,395 ± 0,347 | 5,023 ± 0,785 |
| Diâmetro (maior comp.) | 61 | 7,200 ± 1,033 | 12,200 ± 2,201 |

**estrito, sem isolados** (real: 7.871 nós, 5.341 arestas)

| Métrica | Real | Erdős–Rényi G(n,m) | Configuração (mesmos graus) | Barabási–Albert (m=1) |
|---|---|---|---|---|
| Clusterização média | 0,019 | 0,00011 ± 0,00015 | 0,00000 ± 0,00000 | 0,00000 ± 0,00000 |
| Transitividade | 0,100 | 0,00029 ± 0,00028 | 0,00000 ± 0,00000 | 0,00000 ± 0,00000 |
| Componentes | 2.630 | 2.659,1 ± 19,2 | 2.530,6 ± 0,7 | 1,0 ± 0,0 |
| Isolados | 0 | 2.028,7 ± 26,6 | 0,3 ± 0,5 | 0,0 ± 0,0 |
| Maior componente (nós) | 62 | 3.745,8 ± 74,8 | 26,6 ± 6,2 | 7.871,0 ± 0,0 |
| Fração na maior | 0,008 | 0,476 ± 0,010 | 0,003 ± 0,001 | 1,000 ± 0,000 |
| Grau máximo | 7 | 7,3 ± 0,5 | 7,0 ± 0,0 | 177,3 ± 63,3 |
| Assortatividade de grau | 0,356 | -0,004 ± 0,008 | 0,006 ± 0,013 | -0,066 ± 0,015 |
| Caminho médio (maior comp.) | 21,000 | 22,132 ± 1,186 | 5,029 ± 0,914 | 9,073 ± 0,612 |
| Diâmetro (maior comp.) | 61 | 54,300 ± 4,448 | 12,400 ± 2,675 | 22,900 ± 2,234 |

**Leitura.** Se o real tiver muito mais componentes, muito menos nós na maior componente, grau máximo muito acima do esperado e clusterização acima dos nulos, isso indica uma rede formada por franquias isoladas com um núcleo (hub) por franquia, e não por um processo aleatório global. Os números acima sustentam a comparação; a interpretação final fica para o artigo.

## 10. Visualização

- Painel de distribuições: `figuras/estrutura_painel.png`
- 6 maiores franquias: `figuras/franquias_maiores.png`
- Franquias típicas (maior audiência com 3, 6 e 10 nós: No Game No Life (3), Tokyo Ghoul (6), Dr. Stone (10)): `figuras/franquias_tipicas.png`
- GEXF para o Gephi (amplo, sem isolados; 13.173 nós, 11.395 arestas): `data/analysis/grafo_gephi_sem_isolados.gexf`. Numéricos ausentes foram **omitidos** (nota, ano e membros); o `data/processed/grafo_franquias.gexf` usa -1 para ausente, então não o use para colorir por nota sem filtrar.

