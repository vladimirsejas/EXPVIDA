# H10 — Bootstrap por UF com contribuições Shapley absolutas (T_A11 e T_A12)

Data: 08/12/2026. Estimando: e1-80, 558 microrregiões, pesos iguais, 12 grupos, fração de intenção indeterminada redistribuída = 0.

## Como foi feito

Repetiu-se o bootstrap em blocos de UF já existente (27 blocos, B = 200, semente 20261205, mesmos sorteios de UF em todos os períodos e sexos), com o módulo original `h10_shapley.shapley_variance`, desta vez guardando em cada réplica o vetor φ absoluto (anos²), o percentual e V. Os intervalos percentuais reproduziram a T_A7 com diferença máxima de 7,1e-15, e o erro de fechamento máximo nas 2.400 decomposições foi 9,3e-15. Como o sorteio de UFs é o mesmo em todos os períodos, a diferença entre dois períodos foi calculada réplica a réplica (contraste pareado), e o IC95% é o percentil 2,5–97,5 dessas diferenças.

## Agressões e intervenção legal, homens: contribuição absoluta com IC95%

| Período | φ (anos²) | IC95% | % de V |
|---|---|---|---|
| 2000-2004 | 0,71 | 0,43 a 1,05 | 18,4% |
| 2005-2009 | 0,53 | 0,31 a 0,84 | 22,1% |
| 2010-2014 | 0,53 | 0,31 a 0,80 | 32,5% |
| 2015-2019 | 0,66 | 0,41 a 0,89 | 46,7% |
| 2020-2021 pandemia | 0,50 | 0,34 a 0,68 | 31,7% |
| 2022-2024 | 0,42 | 0,25 a 0,57 | 36,6% |

## Contrastes pareados, homens

- Agressões, 2000-2004 versus 2022-2024: 0,71 → 0,42 anos²; diferença -0,29 (IC95% -0,66 a 0,01); réplicas com diferença ≥ 0: 3,0%.
- Agressões, 2010-2014 versus 2015-2019: 0,53 → 0,66 anos²; diferença 0,13 (IC95% -0,08 a 0,30); réplicas com diferença ≥ 0: 92,0%.
- Agressões, 2015-2019 versus 2022-2024: 0,66 → 0,42 anos²; diferença -0,24 (IC95% -0,42 a -0,09); réplicas com diferença ≥ 0: 0,5%.
- Circulatórias, 2000-2004 versus 2022-2024: 1,16 → 0,16 anos²; diferença -1,00 (IC95% -1,35 a -0,64); réplicas com diferença ≥ 0: 0,0%.
- Neoplasias, 2000-2004 versus 2022-2024: 0,70 → 0,00 anos²; diferença -0,69 (IC95% -0,87 a -0,40); réplicas com diferença ≥ 0: 0,0%.

## Leitura

A contribuição absoluta das agressões entre homens não aumentou entre o primeiro e o último período: o limite superior do IC95% da diferença fica praticamente em zero, e só 3% das réplicas mostram diferença ≥ 0. A queda pontual (0,71 → 0,42) é compatível com redução, mas o intervalo toca o zero, então deve ser descrita como "redução provável, no limite da precisão", e não como queda demonstrada. A alta de 2010-2014 para 2015-2019 não se distingue de oscilação (IC inclui zero); a queda de 2015-2019 para 2022-2024 é clara. Circulatórias e neoplasias tiveram quedas grandes, com IC inteiramente abaixo de zero. Isso sustenta estatisticamente a frase central: a participação da violência cresceu porque as fontes crônico-degenerativas encolheram muito mais, e não porque a violência tenha ampliado sua contribuição absoluta.

## Limites

Os intervalos cobrem a variação entre blocos de UF (27 blocos, aproximados) e não a incerteza dos denominadores. Não há correção para comparações múltiplas; os contrastes citados no texto devem ser os pré-escolhidos acima.

## Arquivos

- T_A11_bootstrap_UF_phi_absoluto_IC.csv: φ pontual, IC95% de φ, % pontual e V, por período, sexo e grupo.
- T_A12_contrastes_pareados_phi_absoluto.csv: diferenças pareadas entre períodos, com IC95%, para os 12 grupos e os dois sexos.
- BOOT_UF_PHI_ABSOLUTO_REPLICAS.csv: as 28.800 linhas (2.400 réplicas × 12 grupos) que geram as duas tabelas.
