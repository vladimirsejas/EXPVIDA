# Auditoria dos intervalos de Spearman e reordenação territorial

Data da execução: 10/12/2026  
Repositório de origem: vladimirsejas/EXPVIDA, branch main  
Branch desta análise: analise-spearman-espacial-2026-12  
Arquivo de entrada: BRASIL_microrregioes.csv  
SHA do blob de entrada: e1a30f18b464a53a6f663f9d237ef7b471e7ca4b

## Escopo

Foram recalculadas as correlações de Spearman de e0_80 entre períodos para microrregiões pareadas, separadamente por sexo. Foram incluídas apenas linhas com nivel=microrregiao e instavel=0. As comparações usam a interseção dos códigos em ambos os períodos. O bootstrap reamostra unidades da Federação (UF) como conglomerados, mantendo juntas as microrregiões de cada UF e preservando o pareamento temporal.

## Resultados

| Sexo | Comparação | n | rho | IC95% bootstrap por UF |
|---|---|---:|---:|---:|
| Homens | 2000–04 vs 2015–19 | 557 | 0,3668 | 0,2138–0,5750 |
| Homens | 2000–04 vs 2022–24 | 557 | 0,2180 | 0,0673–0,4027 |
| Homens | 2015–19 vs 2022–24 | 557 | 0,7883 | 0,6819–0,8473 |
| Mulheres | 2000–04 vs 2015–19 | 554 | 0,6269 | 0,5168–0,7194 |
| Mulheres | 2000–04 vs 2022–24 | 554 | 0,5531 | 0,4442–0,6450 |
| Mulheres | 2015–19 vs 2022–24 | 556 | 0,7690 | 0,7160–0,8118 |

Foram usadas 5.000 réplicas, semente 20261210, com reamostragem de 27 UFs com reposição. Os limites são percentis 2,5 e 97,5 da distribuição bootstrap. A mediana bootstrap é apresentada no CSV de resultados.

## Comparação direta entre sexos

A diferença foi definida como rho masculino menos rho feminino. O bootstrap foi pareado por UF: em cada réplica, os mesmos conglomerados geográficos foram sorteados para os dois sexos.

| Comparação | Diferença rho (H-M) | IC95% bootstrap UF |
|---|---:|---:|
| 2000–04 vs 2015–19 | -0,2416 | -0,3938 a -0,0599 |
| 2000–04 vs 2022–24 | -0,3184 | -0,4801 a -0,1418 |
| 2015–19 vs 2022–24 | 0,0158 | -0,0711 a 0,0717 |

As duas comparações de longo prazo mostram associação de postos mais baixa entre homens do que entre mulheres; a diferença não é distinguível de zero na comparação 2015–19 vs 2022–24. Isso sustenta a descrição de maior reordenação relativa masculina no longo prazo, sem atribuir causalidade.

## Interpretação e limites

1. A correlação de Spearman mede persistência da ordenação territorial, não convergência de níveis. Uma correlação baixa indica reordenação relativa, não necessariamente redução ou aumento da desigualdade.
2. Os intervalos Fisher convencionais sob independência não foram usados como inferência principal. O bootstrap por UF é mais conservador, mas dispõe de apenas 27 conglomerados.
3. **Esta execução ainda não implementa bootstrap por blocos contíguos construídos a partir de MICRORREGIOES_VIZINHAS.csv.** A matriz de vizinhança e os centroides foram localizados na main, mas a validação por partições espaciais de 20, 40 e 60 blocos permanece pendente. Portanto, os intervalos aqui são bootstrap por UF, não devem ser chamados de intervalos por blocos espaciais contíguos.
4. A conclusão sobre diferença entre sexos foi testada com bootstrap pareado por UF, não pela comparação visual de intervalos separados.
5. Os números de e0_80 são os do arquivo versionado no SHA indicado. Alterações futuras no CSV exigem nova execução.

## Conclusão provisória para o manuscrito

A ordenação territorial da sobrevivência apresenta persistência moderada a baixa entre 2000–04 e períodos posteriores, especialmente entre homens. Entre mulheres, a associação de postos permanece mais elevada. Entre 2015–19 e 2022–24, ambos os sexos exibem forte persistência de ordenação e a diferença entre eles não é estatisticamente distinguível de zero pelo bootstrap por UF. Assim, o argumento de reordenação territorial mais intensa entre homens é apoiado para comparações de longo prazo, mas não para a transição recente pós-pandemia.

## Artefatos

- resultados_spearman_bootstrap_UF.csv
- diferenca_spearman_sexo_bootstrap_UF.csv
- script_reproducao_bootstrap_spearman_UF.py
- Este relatório


## Status update — 10/12/2026

The graph-contiguous spatial-block bootstrap was subsequently completed for 20, 40 and 60 blocks, with 5,000 replications per configuration. See `RELATORIO_BOOTSTRAP_BLOCOS_ESPACIAIS_2026-12-10.md` and the spatial-block CSV outputs. This later analysis supersedes the earlier statement above that contiguous-block inference remained pending. The earlier UF-bootstrap report also contained a point-contrast reporting error: it printed bootstrap medians in place of observed differences between sample Spearman coefficients. Correct observed contrasts are -0.260088, -0.335087 and 0.019228 for the three comparisons; the spatial-block report and manuscript v0.4 use the corrected contrasts.


## Subsequent fixed-panel update — 10/12/2026

The primary manuscript analysis was subsequently standardized to a fixed six-period panel (557 male and 554 female microregions stable in all six periods). This fixed-panel analysis supersedes available-case P90–P10 and pairwise Spearman estimates for the main manuscript. See `P90_P10_painel_fixo.csv`, `spearman_bootstrap_blocos_espaciais.csv`, `diferenca_sexos_bootstrap_blocos_espaciais.csv`, and `RELATORIO_BOOTSTRAP_BLOCOS_ESPACIAIS_2026-12-10.md`. The earlier available-case estimates remain archived as sensitivity material.
