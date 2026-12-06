# Resultados: sequências, qualidade e viés de sobrevivência

Gerado por `src/analise_sobrevivencia.py` (semente fixa = 42; 10.000 reamostragens bootstrap; IC de 95%). Recorte: séries de TV com 15 min ou mais (ver `recortes.md`), nas duas definições de franquia: **amplo** (9 tipos de relação) e **estrito** (só sequel/prequel). Posição = ordem de estreia dentro da franquia. Nota = média do MAL no dia da coleta (08–09/11/2026), só de séries encerradas e com mais de 100 avaliadores. A comparação pareada exige nota na 1ª série **e** na sequência.

**Como ler.** Em cada seção, "O que os dados mostram" descreve o número; "Hipótese" é interpretação que os dados não testam. São associações observacionais: nenhuma delas prova o mecanismo.

## 1. Comparação ingênua: nota média por posição

**Amplo (9 tipos)**

| Posição | Séries com nota | Nota média | IC 95% |
|---|---|---|---|
| 1ª | 3.183 | 6,94 | [6,92; 6,96] |
| 2ª | 684 | 7,22 | [7,16; 7,27] |
| 3ª | 257 | 7,33 | [7,24; 7,42] |
| 4ª | 137 | 7,34 | [7,22; 7,46] |
| 5ª ou mais | 292 | 7,16 | [7,07; 7,26] |

**Estrito (sequel/prequel)**

| Posição | Séries com nota | Nota média | IC 95% |
|---|---|---|---|
| 1ª | 3.493 | 6,94 | [6,92; 6,97] |
| 2ª | 651 | 7,27 | [7,22; 7,32] |
| 3ª | 212 | 7,39 | [7,29; 7,49] |
| 4ª | 94 | 7,41 | [7,26; 7,56] |
| 5ª ou mais | 103 | 7,37 | [7,18; 7,56] |

**O que os dados mostram:** a nota média da 1ª série é 6,94 e a da 2ª é 7,27 (estrito; amplo: 6,94 e 7,22). Essa comparação mistura franquias diferentes: as séries que têm 2ª temporada não são as mesmas que só têm a 1ª.

**Hipótese:** a diferença entre posições reflete em parte *quais* franquias chegam a ter sequência (sobrevivência), e não a qualidade da sequência. A seção 2 remove esse efeito.

## 2. Comparação pareada: sequência − 1ª série na mesma franquia

**Amplo (9 tipos)**

| Sequência | Pares | Diferença média | IC 95% | Mediana | % com nota maior | Wilcoxon (p) |
|---|---|---|---|---|---|---|
| 2ª | 682 | +0,004 | [-0,032; 0,039] | +0,09 | 60,1% | < 0,001 |
| 3ª | 255 | -0,054 | [-0,127; 0,015] | +0,04 | 54,5% | 0,968 |
| 4ª | 137 | -0,055 | [-0,148; 0,036] | -0,03 | 47,4% | 0,326 |
| 5ª ou mais | 82 | -0,059 | [-0,192; 0,070] | +0,04 | 52,4% | 0,478 |

**Estrito (sequel/prequel)**

| Sequência | Pares | Diferença média | IC 95% | Mediana | % com nota maior | Wilcoxon (p) |
|---|---|---|---|---|---|---|
| 2ª | 650 | +0,031 | [0,000; 0,061] | +0,11 | 62,8% | < 0,001 |
| 3ª | 211 | -0,048 | [-0,128; 0,025] | +0,07 | 57,3% | 0,478 |
| 4ª | 94 | -0,073 | [-0,188; 0,042] | +0,01 | 50,0% | 0,571 |
| 5ª ou mais | 51 | +0,035 | [-0,124; 0,187] | +0,06 | 52,9% | 0,580 |

Na posição 5 em diante a observação é a média da diferença dentro de cada franquia.

**O que os dados mostram:** para a 2ª série, no estrito: média +0,031 pontos (IC 95% [0,000; 0,061]), mediana +0,11, 62,8% das sequências com nota maior, n = 650, Wilcoxon p < 0,001. No amplo: média +0,004 pontos (IC 95% [-0,032; 0,039]), mediana +0,09, 60,1% das sequências com nota maior, n = 682, Wilcoxon p < 0,001. A diferença ingênua da seção 1 era +0,33 (estrito) e +0,28 (amplo), ou seja, bem maior que a diferença média pareada (+0,03 e +0,00).

A média e a mediana divergem: no estrito, 2 sequências são pelo menos 1 ponto melhores que a 1ª série e 13 são pelo menos 1 ponto piores (amplo: 7 e 22); a maior queda é de -3,23 pontos. A mediana é positiva e a maioria das sequências é um pouco melhor, mas poucas quedas grandes puxam a média para baixo. O IC da **média** inclui (ou quase toca) zero; o teste de Wilcoxon, que olha o sinal típico, rejeita zero na 2ª série.

**Hipótese:** a maior parte do ganho aparente da seção 1 vem da seleção de franquias (quais ganham sequência), e não de a sequência ser melhor; o pequeno avanço da sequência típica pode refletir qualidade ou também a autosseleção do público que continua (seção 4). Os dados são compatíveis com as duas leituras e não as separam.

## 3. Viés de sobrevivência (parte 1): quem ganha sequência?

População: 1ªs séries de TV estreadas até 2022 (para dar tempo de ter uma sequência), encerradas, com nota e membros. "Ganhou sequência" = a franquia tem 2+ séries de TV. Controles: ano, material de origem (fonte) e estúdio principal.

**Amplo (9 tipos)**

| Nota da 1ª série | 1ªs séries | Ganharam sequência | % | IC 95% (Wilson) |
|---|---|---|---|---|
| < 6,0 | 212 | 22 | 10,4% | [7,0%; 15,2%] |
| 6,0–6,5 | 436 | 73 | 16,7% | [13,5%; 20,5%] |
| 6,5–7,0 | 759 | 158 | 20,8% | [18,1%; 23,8%] |
| 7,0–7,5 | 747 | 174 | 23,3% | [20,4%; 26,5%] |
| 7,5–8,0 | 333 | 132 | 39,6% | [34,5%; 45,0%] |
| ≥ 8,0 | 168 | 77 | 45,8% | [38,5%; 53,4%] |

**Estrito (sequel/prequel)**

| Nota da 1ª série | 1ªs séries | Ganharam sequência | % | IC 95% (Wilson) |
|---|---|---|---|---|
| < 6,0 | 238 | 24 | 10,1% | [6,9%; 14,6%] |
| 6,0–6,5 | 472 | 62 | 13,1% | [10,4%; 16,5%] |
| 6,5–7,0 | 844 | 139 | 16,5% | [14,1%; 19,1%] |
| 7,0–7,5 | 820 | 165 | 20,1% | [17,5%; 23,0%] |
| 7,5–8,0 | 375 | 133 | 35,5% | [30,8%; 40,4%] |
| ≥ 8,0 | 180 | 72 | 40,0% | [33,1%; 47,3%] |

Regressão logística (razão de chances, OR). M1: nota + ano + fonte + estúdio. M2: acrescenta log10(membros); como o nº de membros também cresce *por causa* da sequência, M2 é só uma checagem, e M1 é a estimativa principal.

| Franquia | Modelo | Séries | Com sequência | OR por +1 ponto de nota | IC 95% | p | Membros |
|---|---|---|---|---|---|---|---|
| Amplo (9 tipos) | M1 | 2.655 | 636 | 2,55 | [2,17; 3,01] | < 0,001 | – |
| Amplo (9 tipos) | M2 | 2.655 | 636 | 1,56 | [1,28; 1,90] | < 0,001 | OR por ×10 membros: 2,22 [1,81; 2,72] |
| Estrito (sequel/prequel) | M1 | 2.929 | 595 | 2,45 | [2,09; 2,89] | < 0,001 | – |
| Estrito (sequel/prequel) | M2 | 2.929 | 595 | 1,65 | [1,36; 2,02] | < 0,001 | OR por ×10 membros: 1,88 [1,54; 2,29] |

**O que os dados mostram:** no estrito (M1), cada +1 ponto de nota da 1ª série multiplica a chance de ganhar sequência por 2,45 (IC 95% [2,09; 2,89], p < 0,001). Na tabela, 10,1% das séries com nota abaixo de 6,0 ganharam sequência, contra 40,0% das de nota 8,0 ou mais. A associação continua depois de controlar ano, fonte e estúdio, e também ao incluir o nº de membros (M2: OR 1,65).

**Hipótese:** séries mais bem avaliadas têm mais chance de continuar, o que filtra as franquias antes de a sequência existir (viés de sobrevivência). Os dados mostram a associação; a causa (decisão de produção, vendas, fonte) não está neles.

## 4. Viés de sobrevivência (parte 2): o público ao longo da cadeia

Razão entre a série seguinte e a anterior, mediana por transição (séries encerradas, não exige nota). "Taxa" = avaliadores ÷ membros, ou seja, quem avalia entre quem adicionou à lista.

**Amplo (9 tipos)**

| Transição | Franquias | Razão de membros | IC 95% | % com menos membros | Razão de avaliadores | Razão da taxa | IC 95% (taxa) |
|---|---|---|---|---|---|---|---|
| 1ª → 2ª | 757 | 0,53 | [0,51; 0,55] | 88% | 0,57 | 1,04 | [1,02; 1,05] |
| 2ª → 3ª | 288 | 0,76 | [0,72; 0,82] | 77% | 0,72 | 0,93 | [0,91; 0,95] |
| 3ª → 4ª | 157 | 0,76 | [0,70; 0,80] | 78% | 0,73 | 0,95 | [0,92; 0,97] |
| 4ª em diante | 94 | 0,80 | [0,76; 0,88] | 79% | 0,78 | 0,96 | [0,94; 0,97] |

Taxa (avaliadores ÷ membros) por posição:

| Posição | Séries | Taxa mediana | IC 95% |
|---|---|---|---|
| 1ª | 3.699 | 35,1% | [34,5%; 35,5%] |
| 2ª | 758 | 39,1% | [38,2%; 40,4%] |
| 3ª | 288 | 38,2% | [35,9%; 39,2%] |
| 4ª | 158 | 37,6% | [34,2%; 41,4%] |
| 5ª ou mais | 355 | 33,3% | [31,8%; 35,5%] |

**Estrito (sequel/prequel)**

| Transição | Franquias | Razão de membros | IC 95% | % com menos membros | Razão de avaliadores | Razão da taxa | IC 95% (taxa) |
|---|---|---|---|---|---|---|---|
| 1ª → 2ª | 723 | 0,51 | [0,50; 0,53] | 94% | 0,55 | 1,04 | [1,02; 1,06] |
| 2ª → 3ª | 243 | 0,75 | [0,72; 0,81] | 82% | 0,71 | 0,93 | [0,91; 0,95] |
| 3ª → 4ª | 113 | 0,74 | [0,68; 0,79] | 88% | 0,73 | 0,96 | [0,94; 0,97] |
| 4ª em diante | 62 | 0,79 | [0,76; 0,88] | 85% | 0,79 | 0,97 | [0,95; 0,98] |

Taxa (avaliadores ÷ membros) por posição:

| Posição | Séries | Taxa mediana | IC 95% |
|---|---|---|---|
| 1ª | 4.016 | 34,9% | [34,3%; 35,3%] |
| 2ª | 723 | 40,4% | [39,0%; 41,7%] |
| 3ª | 243 | 39,2% | [37,9%; 42,0%] |
| 4ª | 113 | 37,8% | [34,0%; 41,7%] |
| 5ª ou mais | 163 | 31,4% | [28,1%; 35,5%] |

**O que os dados mostram:** na passagem 1ª → 2ª (estrito), a mediana da razão de membros é 0,51 (IC 95% [0,50; 0,53]); 94% das franquias têm menos membros na 2ª série. A razão da taxa de avaliação é 1,04 (IC [1,02; 1,06]).

Associação entre a queda de público e a diferença de nota (1ª → 2ª, estrito, n = 650): Spearman ρ = 0,168 (p < 0,001) com a razão de membros e ρ = 0,299 (p < 0,001) com a razão da taxa de avaliação. Sequências que retêm mais público, ou cujo público avalia mais, tendem a ter diferença de nota maior; a associação é fraca a moderada.

**Hipótese:** o público que continua é o que gostou da anterior (autosseleção), então a nota da sequência tenderia a subir sem que a obra seja melhor. Isso é compatível com uma razão de membros abaixo de 1 e uma taxa de avaliação que muda, mas os dados não separam esse efeito do da qualidade. Também vale lembrar que `members` inclui quem só marcou "planeja assistir".

## 5. Cuidados metodológicos

### 5.1 Regressão à média

Notas extremas tendem a se aproximar da média na medição seguinte. Abaixo, a diferença 2ª − 1ª por quartil da nota da 1ª série.

**Amplo (9 tipos)**

| Quartil | Nota da 1ª | Pares | Diferença média | IC 95% |
|---|---|---|---|---|
| 1 | 5,23 a 6,76 | 171 | +0,144 | [0,086; 0,207] |
| 2 | 6,77 a 7,20 | 172 | -0,014 | [-0,073; 0,044] |
| 3 | 7,21 a 7,66 | 168 | -0,019 | [-0,095; 0,052] |
| 4 | 7,67 a 9,24 | 171 | -0,097 | [-0,189; -0,013] |

Inclinação da diferença sobre a nota da 1ª: -0,150 [-0,205; -0,096]; inclinação da nota da 2ª sobre a da 1ª: 0,850 [0,795; 0,904] (abaixo de 1 indica regressão à média).

**Estrito (sequel/prequel)**

| Quartil | Nota da 1ª | Pares | Diferença média | IC 95% |
|---|---|---|---|---|
| 1 | 5,23 a 6,80 | 167 | +0,107 | [0,062; 0,151] |
| 2 | 6,81 a 7,24 | 159 | +0,058 | [0,008; 0,106] |
| 3 | 7,25 a 7,69 | 162 | +0,021 | [-0,047; 0,082] |
| 4 | 7,70 a 9,24 | 162 | -0,065 | [-0,146; 0,009] |

Inclinação da diferença sobre a nota da 1ª: -0,117 [-0,163; -0,070]; inclinação da nota da 2ª sobre a da 1ª: 0,883 [0,837; 0,930] (abaixo de 1 indica regressão à média).

**O que os dados mostram (Amplo (9 tipos)):** entre as 1ªs séries de pior nota (quartil 1), a 2ª é em média +0,144 pontos melhor; entre as de melhor nota (quartil 4), -0,097. A nota da 2ª cresce menos que um-para-um com a da 1ª (inclinação 0,85, IC [0,80; 0,90]; o IC exclui 1), padrão típico de regressão à média.

**O que os dados mostram (Estrito (sequel/prequel)):** entre as 1ªs séries de pior nota (quartil 1), a 2ª é em média +0,107 pontos melhor; entre as de melhor nota (quartil 4), -0,065. A nota da 2ª cresce menos que um-para-um com a da 1ª (inclinação 0,88, IC [0,84; 0,93]; o IC exclui 1), padrão típico de regressão à média.

**Hipótese:** parte da diferença pareada de cada franquia vem de a nota da 1ª já conter um componente de acaso, que não se repete na sequência. Por isso a diferença é positiva para quem começou mal e negativa para quem começou muito bem, e a média geral fica perto de zero.

### 5.2 Efeito de época

**Amplo (9 tipos)**

| Ano da 1ª série | Pares (nota) | Diferença média | IC 95% | Pares (público) | Razão de membros (mediana) |
|---|---|---|---|---|---|
| até 2005 | 243 | -0,118 | [-0,186; -0,052] | 258 | 0,58 |
| 2006–2012 | 150 | +0,077 | [0,004; 0,150] | 180 | 0,57 |
| 2013–2019 | 163 | +0,048 | [-0,027; 0,118] | 184 | 0,51 |
| 2020 em diante | 126 | +0,093 | [0,033; 0,151] | 135 | 0,43 |

**Estrito (sequel/prequel)**

| Ano da 1ª série | Pares (nota) | Diferença média | IC 95% | Pares (público) | Razão de membros (mediana) |
|---|---|---|---|---|---|
| até 2005 | 184 | -0,109 | [-0,177; -0,045] | 196 | 0,53 |
| 2006–2012 | 147 | +0,097 | [0,047; 0,143] | 177 | 0,57 |
| 2013–2019 | 177 | +0,068 | [-0,001; 0,128] | 199 | 0,50 |
| 2020 em diante | 142 | +0,097 | [0,043; 0,150] | 151 | 0,43 |

**O que os dados mostram (estrito):** até 2005: -0,109 (negativa, IC exclui zero); 2006–2012: +0,097 (positiva, IC exclui zero); 2013–2019: +0,068 (IC inclui zero); 2020 em diante: +0,097 (positiva, IC exclui zero). A razão de membros 1ª → 2ª também varia com a época: até 2005 0,53, 2006–2012 0,57, 2013–2019 0,50, 2020 em diante 0,43.

O resultado **depende da época**: a média pareada geral (perto de zero) mistura grupos de sinais opostos. **Hipótese:** sequências de obras mais antigas foram avaliadas por um público diferente do de hoje, e as recentes ainda não estabilizaram a nota e a base de membros; os dados não permitem separar essas explicações. Obras antigas acumularam mais membros e avaliadores; obras recentes ainda estão mudando.

### 5.3 Outros cuidados

- `score` é o retrato do dia da coleta, não a recepção na estreia.
- `members` inclui quem só marcou "planeja assistir".
- A posição por data de estreia pode errar quando o MAL divide partes e cadastra recaps; o cenário "sem séries com menos de 8 episódios" testa isso.
- A 1ª série precisa ter nota; franquias cuja 1ª série tem poucos avaliadores ficam fora da comparação pareada.
- Correlação não prova causa: os resultados mostram associações compatíveis (ou não) com sobrevivência, sem identificar o mecanismo.

## 6. Sensibilidade: o resultado muda?

Cada linha muda um parâmetro em relação ao principal. Diferença da 2ª série (pareada), OR da nota na chance de ganhar sequência (M1) e razão mediana de membros 1ª → 2ª.

**Amplo (9 tipos)**

| Cenário | Pares 2ª | Dif. média | IC 95% | Mediana | Wilcoxon p | n (logit) | OR nota | IC 95% | Razão membros |
|---|---|---|---|---|---|---|---|---|---|
| principal | 682 | +0,004 | [-0,033; 0,038] | +0,09 | < 0,001 | 2.655 | 2,55 | [2,17; 3,01] | 0,53 |
| scored_by >= 50 | 682 | +0,004 | [-0,033; 0,040] | +0,09 | < 0,001 | 2.655 | 2,55 | [2,17; 3,01] | 0,53 |
| scored_by >= 100 | 682 | +0,004 | [-0,032; 0,040] | +0,09 | < 0,001 | 2.655 | 2,55 | [2,17; 3,01] | 0,53 |
| scored_by >= 500 | 623 | +0,018 | [-0,020; 0,056] | +0,11 | < 0,001 | 2.363 | 2,53 | [2,13; 3,02] | 0,53 |
| scored_by >= 1000 | 588 | +0,026 | [-0,013; 0,065] | +0,12 | < 0,001 | 2.182 | 2,49 | [2,08; 2,98] | 0,53 |
| sem séries com < 8 episódios | 680 | +0,004 | [-0,033; 0,040] | +0,09 | < 0,001 | 2.634 | 2,54 | [2,15; 2,99] | 0,53 |
| sem conteúdo adulto (rx e r+) | 636 | +0,004 | [-0,033; 0,041] | +0,09 | < 0,001 | 2.482 | 2,60 | [2,18; 3,09] | 0,53 |
| só franquias estreadas a partir de 2000 | 534 | +0,055 | [0,017; 0,093] | +0,13 | < 0,001 | 1.963 | 2,39 | [1,99; 2,86] | 0,51 |

**Estrito (sequel/prequel)**

| Cenário | Pares 2ª | Dif. média | IC 95% | Mediana | Wilcoxon p | n (logit) | OR nota | IC 95% | Razão membros |
|---|---|---|---|---|---|---|---|---|---|
| principal | 650 | +0,031 | [-0,001; 0,061] | +0,11 | < 0,001 | 2.929 | 2,45 | [2,09; 2,89] | 0,51 |
| scored_by >= 50 | 650 | +0,031 | [-0,001; 0,060] | +0,11 | < 0,001 | 2.929 | 2,45 | [2,09; 2,89] | 0,51 |
| scored_by >= 100 | 650 | +0,031 | [-0,001; 0,061] | +0,11 | < 0,001 | 2.929 | 2,45 | [2,09; 2,89] | 0,51 |
| scored_by >= 500 | 602 | +0,045 | [0,012; 0,076] | +0,12 | < 0,001 | 2.611 | 2,50 | [2,10; 2,96] | 0,51 |
| scored_by >= 1000 | 577 | +0,052 | [0,019; 0,084] | +0,13 | < 0,001 | 2.406 | 2,41 | [2,02; 2,87] | 0,51 |
| sem séries com < 8 episódios | 646 | +0,032 | [0,000; 0,062] | +0,11 | < 0,001 | 2.907 | 2,45 | [2,08; 2,88] | 0,51 |
| sem conteúdo adulto (rx e r+) | 609 | +0,029 | [-0,002; 0,061] | +0,10 | < 0,001 | 2.743 | 2,53 | [2,13; 3,00] | 0,51 |
| só franquias estreadas a partir de 2000 | 547 | +0,073 | [0,040; 0,103] | +0,13 | < 0,001 | 2.159 | 2,27 | [1,91; 2,70] | 0,51 |

Nota: com `scored_by` mínimo de 50 e de 100 o resultado é idêntico, porque a API só entrega nota acima de 100 avaliadores; os cortes de 500 e 1000 é que restringem de fato.

**O que os dados mostram:** Amplo (9 tipos): em 7 de 8 cenários o IC da diferença média inclui zero (média entre +0,004 e +0,055; mediana sempre positiva); a OR da nota fica entre 2,39 e 2,60; Estrito (sequel/prequel): em 4 de 8 cenários o IC da diferença média inclui zero (média entre +0,029 e +0,073; mediana sempre positiva); a OR da nota fica entre 2,27 e 2,53. A diferença média é pequena e instável (depende do cenário, sobretudo de restringir às franquias recentes), enquanto a associação entre nota e chance de ganhar sequência é estável em todos os cenários.

## 7. Casos de ilustração (estrito)

1ª série com pelo menos 200.000 membros (281 pares), diferença entre a 2ª e a 1ª série. Dados reais de `nos.csv`; são exemplos, não evidência.

**A 2ª série é melhor**

| 1ª série | Nota | Membros | 2ª série | Nota | Membros | Diferença |
|---|---|---|---|---|---|---|
| Fate/stay night | 7,27 | 1.017.337 | Fate/Zero | 8,26 | 1.624.146 | +0,99 |
| Uma Musume: Pretty Derby | 7,36 | 244.909 | Uma Musume: Pretty Derby Season 2 | 8,33 | 121.000 | +0,97 |
| Bleach | 8,01 | 2.265.774 | Bleach: Sennen Kessen-hen | 8,97 | 741.957 | +0,96 |

**A 2ª série é pior**

| 1ª série | Nota | Membros | 2ª série | Nota | Membros | Diferença |
|---|---|---|---|---|---|---|
| Yakusoku no Neverland | 8,46 | 2.192.017 | Yakusoku no Neverland 2nd Season | 5,23 | 1.015.021 | -3,23 |
| Kenpuu Denki Berserk | 8,61 | 788.731 | Berserk | 6,34 | 403.546 | -2,27 |
| Basilisk: Kouga Ninpou Chou | 7,53 | 206.604 | Basilisk: Ouka Ninpouchou | 5,60 | 42.551 | -1,93 |

## 8. Figuras

- `figuras/sobrev_score_por_posicao.png`
- `figuras/sobrev_diferenca_pareada.png`
- `figuras/sobrev_chance_sequencia.png`
- `figuras/sobrev_audiencia.png`
- `figuras/sobrev_regressao_media.png`
- `figuras/sobrev_sensibilidade.png`

