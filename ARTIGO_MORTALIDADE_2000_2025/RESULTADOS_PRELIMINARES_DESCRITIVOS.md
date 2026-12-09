# Resultados preliminares — composição das causas de morte

**Status:** descrição exploratória dos CSVs causa-específicos versionados na `main`; não são resultados finais nem taxas padronizadas.

## Fonte e procedimento

Foram lidos programaticamente:
- `CAUSAS_OBITOS_2015_2019_V2.csv`
- `CAUSAS_OBITOS_OUTROS_PERIODOS_V2.csv`

Os óbitos foram somados por período, sexo e grupo de causa. As participações abaixo usam como denominador a soma das causas classificadas no respectivo sexo/período. A reconciliação com o total nacional está documentada em `AUDITORIA_INICIAL.md`.

## Participação das principais causas (% dos óbitos classificados)

### Homens

| Causa | 2000–04 | 2005–09 | 2010–14 | 2015–19 | 2020–21 | 2022–24 |
|---|---:|---:|---:|---:|---:|---:|
| Circulatórias | 24,97 | 26,64 | 26,14 | 25,76 | 20,64 | 25,25 |
| Neoplasias | 12,35 | 14,36 | 15,19 | 16,01 | 12,83 | 15,82 |
| Respiratórias | 9,12 | 9,31 | 10,10 | 10,88 | 8,08 | 10,98 |
| Agressões | 7,65 | 7,34 | 7,42 | 7,03 |  —  | 4,64 |
| Mal definidas | 12,98 | 7,99 | 6,32 | 5,68 | 5,63 | 5,18 |
| Digestivas | 5,23 | 5,65 | 5,69 | 5,58 |  —  |  —  |
| COVID-19 | — | — | — | — | 18,44 | — |

### Mulheres

| Causa | 2000–04 | 2005–09 | 2010–14 | 2015–19 | 2020–21 | 2022–24 |
|---|---:|---:|---:|---:|---:|---:|
| Circulatórias | 31,17 | 32,64 | 31,20 | 29,47 | 23,40 | 27,26 |
| Neoplasias | 14,62 | 16,64 | 17,41 | 18,19 | 14,88 | 18,07 |
| Respiratórias | 10,37 | 10,88 | 12,15 | 13,25 | 9,25 | 13,03 |
| Mal definidas | 14,28 | 8,25 | 6,28 | 5,35 | 5,14 | 4,51 |
| Endócrinas/nutricionais | 6,72 | 7,60 | 7,86 | 7,43 | 6,70 | 7,06 |
| COVID-19 | — | — | — | — | 18,17 | — |

O traço indica que a causa não aparece entre as categorias destacadas na tabela, não que não tenha ocorrido.

## Sinais descritivos que merecem teste

1. **A participação das doenças circulatórias diminui no período pandêmico e retorna parcialmente no pós-pandemia**, em ambos os sexos. A interpretação exige taxas específicas por idade e análise de causas concorrentes; participação percentual é composicional e pode cair porque outra causa cresceu.
2. **A participação das neoplasias e doenças respiratórias cresce entre 2000–04 e 2015–19**, tanto em homens quanto em mulheres. É necessário verificar se o padrão persiste em taxas padronizadas e na decomposição da expectativa de vida.
3. **A participação das causas mal definidas cai fortemente ao longo da série**, de 12,98% para 5,18% nos homens e de 14,28% para 4,51% nas mulheres entre 2000–04 e 2022–24. Isso pode refletir melhoria da qualidade da informação e redistribuição de causas, não apenas mudança epidemiológica real.
4. **COVID-19 representa 18,44% dos óbitos classificados masculinos e 18,17% dos femininos em 2020–21**, tornando inadequado tratar a pandemia como simples continuação da tendência anterior.
5. **A participação de agressões entre os homens cai de 7,65% em 2000–04 para 4,64% em 2022–24**, mas a definição e a classificação de intenção indeterminada/intervenção legal precisam ser harmonizadas antes de interpretar a mudança.

## O que estes números ainda não demonstram

- Não demonstram redução do risco individual ou da taxa de mortalidade: são participações na composição dos óbitos classificados.
- Não estão padronizados por idade.
- Não testam diferenças estatísticas entre períodos.
- Não mostram a heterogeneidade entre microrregiões.
- Não medem contribuição causal das causas para a expectativa de vida.
- Não incluem 2025.
- A classificação de 2025 ainda precisa ser harmonizada e validada.

## Próximas análises

1. Recalcular taxas específicas e padronizadas por idade, sexo, causa e território.
2. Quantificar a contribuição de cada causa para mudanças na expectativa de vida entre períodos, usando decomposição apropriada e validada.
3. Comparar a distribuição entre microrregiões e medir desigualdade territorial para cada causa.
4. Avaliar a qualidade e a redistribuição de causas mal definidas e intenção indeterminada.
5. Incorporar SIM 2025 preliminar somente após verificar layout, cobertura por UF, denominadores e consistência.
