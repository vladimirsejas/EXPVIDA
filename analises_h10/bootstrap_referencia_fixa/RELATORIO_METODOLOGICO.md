# Relatório metodológico — bootstrap H10 com referência nacional fixa

EXPVIDA, H10. Execução final em 08/12/2026 (arquivos em `resultados/B2000_semente20261205_nuvem/` e `resultados/comparacao_B2000/`), com B = 2.000 réplicas, semente 20261205 e referência nacional "completa".

## 1. A correção

Na decomposição H10, o cenário contrafactual de uma causa substitui a taxa local dessa causa, em cada microrregião, pela taxa nacional. A taxa nacional é, portanto, um parâmetro fixo do contrafactual e não uma estatística da amostra de territórios.

No bootstrap anterior, a taxa nacional era recalculada em cada réplica a partir das microrregiões sorteadas. Assim, cada réplica media a contribuição em relação a uma referência diferente, e a variabilidade da própria referência entrava nos intervalos.

Na versão corrigida, a referência é calculada uma única vez, com todos os dados, antes da reamostragem. Ela fica imutável durante as réplicas. A reamostragem continua pareada por blocos de UF: os mesmos 27 sorteios com reposição valem em todos os períodos e sexos, e a multiplicidade é preservada.

Os óbitos com código de UF sem município (xx000) não pertencem a nenhuma microrregião. Por isso entram só no numerador da taxa nacional e não criam território nem variância. São 0,03% a 0,46% dos óbitos, conforme o período e o sexo. A referência "558", sem esses óbitos, é idêntica à usada nos resultados validados.

## 2. Validação

**Testes.** Os 17 testes de `test_bootstrap_ref_fixa.py` passaram, tanto com a versão do código usada na execução quanto com a versão atual. Eles verificam:
- a tábua de vida rápida, igual à original;
- a igualdade com `shapley_variance` quando a referência é a da amostra;
- o fechamento de Shapley com referência externa, a propriedade do jogador nulo e a simetria;
- a rejeição de NaN, de valores negativos e de pessoas-ano iguais a zero;
- a referência congelada e idêntica em todas as réplicas;
- os óbitos sem microrregião somados só na referência, e a interrupção da execução diante de código desconhecido;
- a multiplicidade, a reprodutibilidade pela semente e a estabilidade do prefixo de réplicas;
- o mesmo sorteio em todos os períodos e sexos;
- o IC de contraste calculado como percentil das diferenças pareadas.

Dois testes usam dados reais. Um reproduz `H10_RESULTADOS_V2.csv`; o outro reproduz uma réplica do bootstrap antigo e mostra a diferença em relação à nova.

**Fechamento.** O erro máximo |Σφ − V| foi de 4,4×10⁻¹⁶ nas estimativas pontuais e de 1,8×10⁻¹⁵ nas 24.000 decomposições das réplicas (2.000 réplicas × 12 células período-sexo).

**Réplicas.** Foram concluídas 2.000 de 2.000 réplicas. Todas tiveram ao menos uma UF repetida, o que é esperado em 27 sorteios com reposição.

## 3. Efeito da correção

Com os mesmos 200 sorteios do bootstrap antigo, a variância observada V em cada réplica é idêntica nas duas versões (diferença < 10⁻⁹), porque a referência não entra em V. Já as contribuições φ mudam pouco: a mediana da diferença absoluta réplica a réplica fica entre 0,0007 e 0,0025 anos², conforme a célula.

Nos IC95% de φ, nenhuma das 144 células muda de conclusão quanto a incluir o zero. Nos 72 contrastes de períodos, só um muda: infecciosas sem COVID, homens, 2010-2014 contra 2015-2019, cujo limite superior passa de 0,000 para −0,000. A correção é metodologicamente necessária, mas não altera as conclusões do bootstrap anterior.

## 4. Estabilidade em B

Os resultados com B = 200, 500, 1.000 e 2.000 são prefixos da mesma execução. Comparados aos de B = 2.000, com 1.000 réplicas os limites dos IC95% de φ variam no máximo 5,0% da largura do intervalo (mediana de 1,6%). Nos contrastes de φ, a variação máxima é de 5,8% da largura, e nenhum muda de conclusão quanto a incluir o zero. Com B = 200, a variação máxima chega a 21%, e quatro contrastes de φ mudam de conclusão. Por isso, B = 200 não basta para os intervalos do artigo, e B = 2.000 é o número adotado.

## 5. Resultados principais (B = 2.000, referência completa)

Contribuição das agressões e intervenção legal, homens, em anos² (IC95%):
- 2000-2004: 0,709 (0,442 a 1,016), 18,4% de V;
- 2015-2019: 0,659 (0,437 a 0,892), 46,7% de V;
- 2022-2024: 0,417 (0,271 a 0,549), 36,6% de V.

Contrastes pareados de φ, homens, agressões:
- 2000-2004 → 2022-2024: −0,292 (−0,627 a −0,005); 2,2% das réplicas com diferença > 0;
- 2010-2014 → 2015-2019: +0,132 (−0,075 a 0,288);
- 2015-2019 → 2022-2024: −0,242 (−0,433 a −0,080).

O limite superior do primeiro contraste é praticamente zero e oscila em torno dele conforme B: +0,003 com B = 200, −0,007 com 500, −0,016 com 1.000 e −0,005 com 2.000. A leitura correta continua a ser a de que a contribuição absoluta das agressões não aumentou entre 2000-2004 e 2022-2024. A queda é provável, mas está no limite da precisão. A queda entre 2015-2019 e 2022-2024 é nítida.

Circulatórias e neoplasias caíram com IC inteiramente negativo:
- circulatórias, homens, 2000-2004 → 2022-2024: −0,995 (−1,320 a −0,638);
- neoplasias, homens, mesmo contraste: −0,691 (−0,895 a −0,432).

As contribuições de Shapley são descritivas: medem quanto da variância territorial desapareceria se a causa tivesse a taxa nacional. Não são efeitos causais.

## 6. Limites

Foram executadas 2.000 réplicas; B = 5.000 e B = 10.000 não foram executados. Os IC são de percentil, não BCa. A referência "558" não foi incluída na execução B = 2.000. Ela existe no código e é usada nos testes de reprodução.
