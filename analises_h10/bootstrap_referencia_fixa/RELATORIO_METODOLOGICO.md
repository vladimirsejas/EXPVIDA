# H10 — Bootstrap pareado por UF com referência nacional fixa

**Relatório metodológico.** EXPVIDA, branch `bootstrap-h10-referencia-fixa`, 8/12/2026.
Código: `analises_h10/bootstrap_referencia_fixa/`. Reprodução: `README.md`. Proveniência: `REPRODUTIBILIDADE.md`.

## 1. O problema do bootstrap anterior

O bootstrap anterior (`bootstrap_h10.py`, branch `bootstrap-h10-pareado`, resultados `H10_BOOTSTRAP_UF_*.csv`) sorteava 27 UFs com reposição e chamava `h10_shapley.shapley_variance` sobre as microrregiões sorteadas. Essa função calcula a taxa nacional de referência dentro dela, como Σóbitos/Σpessoas-ano **das linhas recebidas**. Em cada réplica, portanto, a referência era a taxa da amostra sorteada, com as UFs repetidas contadas mais de uma vez e as ausentes, nenhuma.

Isso não corresponde ao estimando. No H10, o contrafactual de cada cenário S é "as causas de S recebem a taxa **nacional** da mesma idade, sexo e período". A taxa nacional é uma constante do Brasil observado, não uma estatística da amostra de territórios. Recalculá-la em cada réplica soma à variabilidade bootstrap uma fonte que não faz parte do estimando (a variação da referência) e muda, de réplica para réplica, o ponto em relação ao qual as contribuições são medidas.

## 2. A correção

1. **A referência é calculada uma única vez**, com os dados completos, antes das réplicas (`preparar()`).
2. **Ela fica congelada.** O array é marcado como somente leitura (`setflags(write=False)`) e o mesmo objeto é usado em todas as réplicas. Os testes verificam que ela não muda e que o resultado de cada réplica é igual a `decompor(dados[idx], referência_completa)` e diferente do método antigo.
3. **Só o conjunto de territórios é reamostrado.** Em cada réplica, os óbitos e pessoas-ano das microrregiões sorteadas recebem os mesmos cenários S, com a mesma taxa de referência fixa.

O Shapley com referência externa é calculado em `valores_cenarios()` + `shapley_de_valores()`. Quando recebe a taxa da própria amostra, ele reproduz `h10_shapley.shapley_variance` com diferença ≤ 1e-12 (teste). Com a taxa das 558, reproduz `H10_RESULTADOS_V2.csv` (fração 0) com diferença máxima de 1,4e-15.

## 3. A referência nacional fixa e os registros sem microrregião

As tabelas de causas V2 têm óbitos com códigos de UF sem município identificável: `11000`, `12000`, …, `52000` (26 códigos; 20 a 26 por período e sexo). Eles não pertencem a nenhuma das 558 microrregiões e não entravam no H10. Representam de 0,46% (homens, 2000–2004) a 0,03% (mulheres, 2022–2024) dos óbitos (`DIAGNOSTICOS.csv`).

**Decisão:** a referência principal (`completa`) é

  m_ref(idade, causa) = [Σᵢ D(i, idade, causa) + U(idade, causa)] / Σᵢ PY(i, idade),

em que U são esses óbitos sem microrregião, agrupados pela mesma regra `violencia_detalhada` (fração de indeterminadas = 0). São óbitos de residentes no Brasil e pertencem ao numerador nacional. A exposição é a das 558 microrregiões, porque toda a população está atribuída a elas.

**Esses óbitos não viram território.** Não entram em nenhuma e₁₋₈₀ local nem na variância. Um teste confirma que V(∅) não muda quando eles são incluídos na referência.

**Consequências declaradas (não há troca silenciosa de estimando):**

- V observada e V(todas equalizadas) = 0 **não dependem da referência**. Logo a soma das contribuições, Σφ = V, é idêntica nas duas referências.
- A taxa total por idade muda no máximo 1,3% (homens, 2000–2004; mediana entre células de 0,45%).
- Muda só a repartição entre causas: |φ_completa − φ_558| ≤ 0,0012 anos² em todas as 144 células (maior em circulatórias, homens, 2000–2004: 1,158 → 1,157).
- A referência `558` (a mesma dos resultados validados) foi mantida como ponte e reamostrada no B = 200.

## 4. Desenho de reamostragem

- **Blocos:** as 27 UFs, identificadas pelos dois primeiros dígitos do código da microrregião. Cada réplica sorteia 27 UFs com reposição (`numpy.random.default_rng(20261205)`, `integers(0, 27, 27)` a cada réplica, em sequência).
- **Multiplicidade:** uma UF sorteada m vezes entra com m cópias de cada uma de suas microrregiões, como territórios distintos na variância (pesos iguais, divisor N da réplica). As UFs não sorteadas ficam de fora. Todas as réplicas têm ao menos uma UF repetida (`DIAGNOSTICOS.csv`), como se espera ao sortear 27 de 27 com reposição.
- **Pareamento:** o mesmo índice de territórios é aplicado, dentro da réplica, aos 6 períodos, aos 2 sexos e às 2 referências.
- **Mesmos sorteios do bootstrap antigo:** a regra e a semente são as do bootstrap antigo. A réplica b daqui usa as mesmas UFs da réplica b de lá. A diferença entre os dois mede só o efeito da referência.
- **Prefixos estáveis:** os sorteios são gerados em sequência, então as B primeiras réplicas de uma execução maior são idênticas às de uma menor com a mesma semente (teste). B = 2.000 e 5.000 são os prefixos da execução de B = 10.000.

## 5. Intervalos e contrastes

- **IC 95% percentil** (percentis 2,5 e 97,5 das réplicas) para φ (anos²), % de V e V, por período, sexo e grupo. O erro-padrão bootstrap é dado ao lado.
- **Contrastes dentro de cada réplica:** Δ_b = θ_B(b) − θ_A(b), calculado na mesma réplica. O IC é dado pelos percentis de Δ_b, e não pela diferença de percentis, que ignoraria a correlação entre períodos. Contrastes pré-especificados:
  - entre períodos: 2000–2004 × 2022–2024; 2010–2014 × 2015–2019; 2015–2019 × 2022–2024 (os mesmos do bootstrap antigo);
  - entre sexos: homens − mulheres em cada período.
- O ponto é sempre a estimativa com os dados completos, não a média das réplicas.
- **Fechamento Shapley:** em cada réplica, Σφ = V(∅) − V(C) e V(C) = 0. O erro máximo foi de 4,4e-16 nos pontos e de 1,3e-15 (B = 200) / 2,66e-15 (B = 10.000) nas réplicas.

## 6. Resultados

### 6.1 Antigo × corrigido (B = 200, mesmos sorteios)

Arquivos em `resultados/comparacao_antigo_B200/`.

| Verificação | Resultado |
|---|---|
| V por réplica (novo − antigo) | ≤ 5e-10 (arredondamento do CSV antigo): V não depende da referência |
| \|φ novo − φ antigo\| por réplica | mediana ≤ 0,0025 anos²; máximo 0,08 anos² (homens, 2000–2004) |
| Largura dos IC95% de φ (novo/antigo) | 0,93 a 1,06; média 0,996 (136 células com largura > 0) |
| IC de φ que mudam quanto a incluir o zero | 0 de 144 |
| Contrastes de períodos que mudam quanto a incluir o zero | 1 de 72: infecciosas sem COVID, homens, 2010–14 × 2015–19; limite superior 0,0000 → −0,0004 (na fronteira) |
| Referência `completa` × `558` no bootstrap | IC praticamente iguais (diferenças na 3ª–4ª casa) |

**Leitura:** o erro do bootstrap anterior era conceitual, mas o efeito numérico é pequeno, porque com 27 blocos a taxa recalculada na amostra fica próxima da nacional. Nenhuma conclusão qualitativa do bootstrap antigo muda.

### 6.2 Resultados corrigidos (referência completa)

Execução final: B = 10.000, semente 20261205, referência `completa`. Arquivos em `resultados/B10000_semente20261205/`. Pontos com os dados completos; IC 95% percentil.

**Variância territorial de e₁₋₈₀ (anos²)**

| Período | Homens: V (IC95%) | Mulheres: V (IC95%) |
|---|---|---|
| 2000-2004 | 3,857 (2,642 a 5,021) | 1,029 (0,726 a 1,369) |
| 2005-2009 | 2,399 (1,687 a 3,212) | 0,721 (0,527 a 0,947) |
| 2010-2014 | 1,622 (1,126 a 2,279) | 0,487 (0,369 a 0,617) |
| 2015-2019 | 1,412 (0,999 a 1,917) | 0,364 (0,278 a 0,464) |
| 2020-2021 pandemia | 1,576 (1,260 a 1,893) | 0,723 (0,584 a 0,870) |
| 2022-2024 | 1,140 (0,873 a 1,456) | 0,362 (0,272 a 0,479) |

**Agressões e intervenção legal: φ (anos²) e % de V**

| Período | Homens φ (IC95%) | Homens % (IC95%) | Mulheres φ (IC95%) | Mulheres % (IC95%) |
|---|---|---|---|---|
| 2000-2004 | 0,709 (0,439 a 1,022) | 18,4 (14,2 a 23,5) | 0,028 (0,019 a 0,039) | 2,7 (2,0 a 3,6) |
| 2005-2009 | 0,531 (0,317 a 0,830) | 22,1 (16,1 a 28,6) | 0,020 (0,012 a 0,031) | 2,8 (2,1 a 3,7) |
| 2010-2014 | 0,527 (0,328 a 0,807) | 32,5 (24,8 a 40,8) | 0,013 (0,007 a 0,022) | 2,7 (1,7 a 4,1) |
| 2015-2019 | 0,659 (0,433 a 0,890) | 46,7 (38,0 a 53,2) | 0,009 (0,005 a 0,014) | 2,4 (1,6 a 3,5) |
| 2020-2021 pandemia | 0,500 (0,347 a 0,652) | 31,7 (24,8 a 38,4) | 0,009 (0,001 a 0,019) | 1,3 (0,2 a 2,4) |
| 2022-2024 | 0,417 (0,273 a 0,552) | 36,6 (26,8 a 45,1) | 0,007 (0,002 a 0,013) | 1,9 (0,6 a 3,3) |

**Contrastes entre períodos (B − A, IC95% dos Δ por réplica)**

| Medida | Sexo | Grupo | A → B | Δ | IC95% | réplicas com Δ > 0 |
|---|---|---|---|---|---|---|
| phi | homens | agressoes_intervencao_legal | 2000-2004 → 2022-2024 | −0,292 | −0,614 a −0,017 | 1,9% |
| pct | homens | agressoes_intervencao_legal | 2000-2004 → 2022-2024 | 18,19 | 7,37 a 27,68 | 100,0% |
| V | homens | (todos) | 2000-2004 → 2022-2024 | −2,717 | −3,811 a −1,592 | 0,0% |
| phi | mulheres | agressoes_intervencao_legal | 2000-2004 → 2022-2024 | −0,021 | −0,031 a −0,011 | 0,0% |
| pct | mulheres | agressoes_intervencao_legal | 2000-2004 → 2022-2024 | −0,80 | −2,31 a 0,58 | 13,2% |
| V | mulheres | (todos) | 2000-2004 → 2022-2024 | −0,667 | −0,951 a −0,400 | 0,0% |
| phi | homens | agressoes_intervencao_legal | 2010-2014 → 2015-2019 | 0,132 | −0,073 a 0,290 | 90,7% |
| pct | homens | agressoes_intervencao_legal | 2010-2014 → 2015-2019 | 14,16 | 6,26 a 20,53 | 100,0% |
| V | homens | (todos) | 2010-2014 → 2015-2019 | −0,210 | −0,530 a 0,053 | 6,1% |
| phi | mulheres | agressoes_intervencao_legal | 2010-2014 → 2015-2019 | −0,004 | −0,009 a −0,001 | 0,7% |
| pct | mulheres | agressoes_intervencao_legal | 2010-2014 → 2015-2019 | −0,30 | −1,14 a 0,43 | 21,7% |
| V | mulheres | (todos) | 2010-2014 → 2015-2019 | −0,122 | −0,181 a −0,066 | 0,0% |
| phi | homens | agressoes_intervencao_legal | 2015-2019 → 2022-2024 | −0,242 | −0,432 a −0,074 | 0,2% |
| pct | homens | agressoes_intervencao_legal | 2015-2019 → 2022-2024 | −10,09 | −17,65 a −3,21 | 0,2% |
| V | homens | (todos) | 2015-2019 → 2022-2024 | −0,272 | −0,592 a −0,019 | 1,8% |
| phi | mulheres | agressoes_intervencao_legal | 2015-2019 → 2022-2024 | −0,002 | −0,007 a 0,003 | 19,8% |
| pct | mulheres | agressoes_intervencao_legal | 2015-2019 → 2022-2024 | −0,51 | −1,80 a 0,72 | 18,9% |
| V | mulheres | (todos) | 2015-2019 → 2022-2024 | −0,002 | −0,049 a 0,055 | 45,8% |

O contraste de V é o mesmo para todos os grupos; aparece nas linhas `V` acima.

**Outros φ de 2000–2004 → 2022–2024 com IC que exclui o zero (homens)**

| Grupo | Δφ | IC95% |
|---|---|---|
| circulatorias | −0,995 | −1,313 a −0,643 |
| neoplasias | −0,691 | −0,900 a −0,428 |
| demais_doencas | −0,468 | −0,648 a −0,271 |
| respiratorias | −0,307 | −0,399 a −0,196 |
| infecciosas_sem_covid | −0,172 | −0,240 a −0,098 |
| transporte | −0,158 | −0,308 a −0,035 |
| externas_demais | −0,119 | −0,198 a −0,053 |
| suicidio | −0,070 | −0,116 a −0,022 |
| mal_definidas_sem_causa | 0,609 | 0,289 a 0,893 |

**Homens − mulheres, φ de agressões**

| Período | Δφ | IC95% |
|---|---|---|
| 2000-2004 | 0,681 | 0,418 a 0,985 |
| 2005-2009 | 0,511 | 0,304 a 0,801 |
| 2010-2014 | 0,514 | 0,320 a 0,787 |
| 2015-2019 | 0,650 | 0,427 a 0,878 |
| 2020-2021 pandemia | 0,491 | 0,341 a 0,639 |
| 2022-2024 | 0,410 | 0,268 a 0,542 |

24 dos 136 IC95% de φ com largura > 0 incluem o zero (o grupo da COVID tem φ = 0 fora da pandemia). A lista completa está em `IC95.csv` e `CONTRASTES.csv`.

**Leitura do contraste principal.** A queda do φ de agressões entre homens de 2000–2004 a 2022–2024 (−0,292 anos²) tem IC95% que exclui o zero por pouco (limite superior −0,017; 1,9% das réplicas com Δ > 0). Com B = 200 o limite superior era +0,003. É um resultado na fronteira, que depende de B na terceira casa decimal, e deve ser apresentado assim. Já a queda de 2015–2019 a 2022–2024 e o aumento da % de V entre 2000–2004 e 2022–2024 são nítidos.

## 7. Estabilidade em B

Os IC de B = 200, 2.000 e 5.000 foram comparados com os de B = 10.000. Os três são prefixos da mesma sequência de sorteios. Arquivos em `resultados/estabilidade_B/`. A tabela mostra o maior desvio de um limite de IC, dividido pela largura do IC de B = 10.000, nas 144 células.

| B | IC de φ | IC da % de V | IC de V | Contrastes φ | Contrastes % | Contrastes V | Contrastes que mudam quanto a incluir o zero (φ / % / V) |
|---|---|---|---|---|---|---|---|
| 200 | 19,6% | 13,6% | 12,8% | 14,1% | 19,1% | 10,4% | 5 / 4 / 0 |
| 2.000 | 4,6% | 4,4% | 3,2% | 4,7% | 4,8% | 4,0% | 1 / 2 / 0 |
| 5.000 | 2,8% | 1,8% | 1,7% | 2,5% | 2,4% | 1,8% | 0 / 0 / 0 |

As medianas dos desvios relativos são de cerca de 4–6% com B = 200, 1,3–1,7% com B = 2.000 e 0,7–1,2% com B = 5.000.

**Conferência de prefixo.** O B = 200 rodado isoladamente coincide exatamente (diferença 0,0) com as réplicas 0–199 da execução de B = 10.000 (`CONFERENCIA_PREFIXO.csv`). A execução independente de B = 2.000 feita na nuvem (Linux, Python 3.13, numpy 2.5.3) coincide exatamente com as réplicas 0–1.999 do notebook.

**Contrastes que mudam quanto a incluir o zero com B = 2.000** (todos na fronteira):

- suicídio, homens, 2010–14 → 2015–19, φ (limite superior +0,0005 com B = 2.000; −0,0002 com B = 10.000);
- externas demais, mulheres, 2015–19 → 2022–24, % (limite inferior −0,003; +0,028);
- demais doenças, homens − mulheres, 2022–24, % (limite superior +0,05; −0,07).

Com B = 200, mudam 9 contrastes: os dois primeiros acima, o φ de agressões entre homens de 2000–04 a 2022–24 (limite superior +0,003 → −0,017) e outros seis, de mal definidas, transporte, externas demais e intenção indeterminada.

**Diagnóstico.** B = 200 serve só como validação técnica: seus limites se deslocam até 20% da largura, e cinco conclusões sobre o zero mudam. A partir de B = 5.000, os limites variam menos de 3% da largura e nenhuma conclusão muda até B = 10.000. **Os resultados de referência são os de B = 10.000.** Os contrastes listados acima ficam a menos de 2% da largura do zero e devem ser descritos como limítrofes, qualquer que seja o B.

## 8. Interpretação das contribuições Shapley

- φ_c é a **contribuição média marginal** da equalização da causa c (taxa local → taxa nacional) para a redução de V, considerada sobre todas as ordens de equalização. É uma **contabilização contrafactual** da variância territorial de e₁₋₈₀, **não uma demonstração de causalidade**. Não diz que intervir sobre a causa reduziria a desigualdade, nem que a causa "produz" a desigualdade.
- φ tem sinal. Um φ negativo significa que equalizar a causa aumentaria V: a causa compensa outras no território. É o caso de mal definidas em 2000–2004, um artefato de registro.
- A soma dos φ é igual a V, porque com todas as causas equalizadas os territórios ficam idênticos. A % de V é φ/V. Quando V cai, a % pode subir mesmo com φ estável ou em queda. A agressão entre homens é o exemplo: φ cai de 0,71 para 0,42 anos² entre 2000–2004 e 2022–2024, e a % sobe de 18% para 37%.
- O resultado depende dos 12 grupos, da referência nacional, dos pesos iguais por microrregião, de e₁₋₈₀ (exclui menores de 1 ano e 80+) e da qualidade dos registros.

## 9. Limitações inferenciais

1. **Referência tratada como conhecida.** A incerteza amostral da taxa nacional (milhões de óbitos) é desprezível perto da variabilidade entre territórios. A incerteza de registro (sub-registro, causas mal definidas, denominadores POPSVS) não é propagada.
2. **27 blocos.** O bootstrap por UF captura dependência dentro da UF, mas com poucos blocos o IC percentil pode ter cobertura abaixo da nominal. Não se aplicou correção (BCa, t) nem bootstrap duplo.
3. **Ruído de Poisson.** A reamostragem é de territórios, não de óbitos: o ruído de Poisson, que já infla V (1,9–13,5%, auditoria anterior), não é removido nem propagado separadamente.
4. **Inferência condicional ao Brasil observado.** O universo de microrregiões é fixo. O bootstrap representa a variabilidade sob um "Brasil reamostrado em UFs", não amostragem de uma superpopulação bem definida.
5. **Contrastes e multiplicidade.** Há 72 contrastes de períodos e 72 de sexos por medida, sem ajuste para comparações múltiplas. Os contrastes de períodos foram pré-especificados no bootstrap antigo.
6. **% de V** é uma razão e tem IC assimétrico. Deve ser lida junto com φ e V.
7. **Diferenças de 37 óbitos** entre as causas e a base geral (microrregião 43016, 2000–2004) foram herdadas sem mudança (`strict_closure=False`, como nos resultados validados).

## 10. Resultados históricos preservados

| Conjunto | Onde | Situação |
|---|---|---|
| Bootstrap antigo (referência da amostra) | `bootstrap_h10.py`, `test_bootstrap_h10.py`, `H10_BOOTSTRAP_UF_*.csv` (raiz) | intacto |
| Resultados validados H10 | `H10_RESULTADOS_V2.csv`, `H10_DIAGNOSTICOS_V2.csv` | intactos; reproduzidos com dif. ≤ 1,4e-15 |
| Bootstrap corrigido | `analises_h10/bootstrap_referencia_fixa/resultados/` | novo |
