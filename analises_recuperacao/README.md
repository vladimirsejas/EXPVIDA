# Analises de recuperacao da expectativa de vida (microrregioes)

Codigo para reproduzir as analises de convergencia e de decomposicao por causa
da expectativa de vida temporaria ate os 80 anos (e0-80), por microrregiao e sexo.
Trabalho em andamento: sem resultados publicados aqui.

Como rodar (dentro desta pasta, com Python 3 e numpy/pandas):

    python convergencia_por_causa.py 2015-2019
    python convergencia_por_causa.py 2010-2014

O argumento e o periodo-base. O resultado sai em `saida/` (a pasta e ignorada pelo git).

Arquivos usados (na pasta acima): `BRASIL_taxas_por_idade.csv`,
`CAUSAS_OBITOS_2015_2019_V2.csv` e `CAUSAS_OBITOS_OUTROS_PERIODOS_V2.csv`.

Metodo, em resumo: e0-80 pela tabua abreviada do EXPVIDA; mudanca entre o periodo-base
e 2022-2024 decomposta por causa (Arriaga); inclinacao da mudanca sobre o nivel inicial,
corrigida da regressao a media causada pelo erro de sorte (obitos Poisson); IC 95% por
reamostragem das microrregioes. Microrregiao "estavel": 100 obitos ou mais no sexo em cada periodo.
