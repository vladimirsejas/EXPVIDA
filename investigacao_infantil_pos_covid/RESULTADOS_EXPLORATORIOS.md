# Resultados exploratórios (efetivamente calculados)

Fonte única: arquivos do EXPVIDA (SIM e POPSVS), lidos sem alteração. Código em `ANALISES_REPRODUZIVEIS/01_mortalidade_infantojuvenil_pos_covid.py`. Tabelas em `TABELAS/`. Tudo é **mortalidade**; não há dados de atendimento, internação, vacinação, clima ou saúde mental no EXPVIDA, então essas perguntas da missão ficaram sem teste (ver LACUNAS_DADOS.md).

## 1. Brasil, taxa de mortalidade por faixa etária (por 100 mil pessoas-ano)

Meninos: 1 a 4 anos, 53,5 (2015-2019), 44,6 (2020-2021), 58,0 (2022-2024). 5 a 9 anos: 24,3, 20,2, 24,8. 10 a 14: 35,3, 30,0, 31,6. 15 a 19: 194,6, 156,6, 138,0. Menores de 1 ano: 1.330,9, 1.248,0, 1.333,2.

Meninas: 1 a 4 anos, 46,8, 38,8, 51,1. 5 a 9: 19,5, 16,2, 21,2. 10 a 14: 23,7, 21,8, 23,5. 15 a 19: 44,5, 45,3, 42,3. Menores de 1 ano: 1.124,5, 1.048,9, 1.126,8.

Razão 2022-2024 / 2015-2019: 1 a 4 anos, 1,085 (meninos) e 1,093 (meninas). 5 a 9 anos, 1,022 e 1,088. Menores de 1 ano, 1,002 em ambos. Meninos de 15 a 19 anos, 0,709; meninas, 0,950.

Leitura: de 1 a 9 anos a mortalidade caiu cerca de 17% em 2020-2021 e em 2022-2024 voltou ao nível de 2015-2019 ou acima dele. Isso interrompe uma queda que vinha de cerca de 10% a cada cinco anos (razões de 1,54, 1,27, 1,10 e 1,00 em 2000-2019 para 1 a 4 anos), então a mortalidade de 2022-2024 está acima do que a tendência de 2000-2019 previa. Menores de 1 ano ficaram estáveis em relação a 2015-2019, também acima da tendência. Entre meninos de 15 a 19 anos a queda é grande e contínua. A queda de mortes por agressão com arma de fogo em 1 a 14 anos (item 2) é consistente com isso, mas as causas de 15 a 19 anos não foram calculadas aqui (o arquivo de causas só tem a faixa 15-29).

## 2. Causas, 1 a 14 anos e menores de 1 ano (tabela `causas_infantis_pos_vs_tendencia.csv`)

Razão taxa 2022-2024 / 2015-2019 e razão observado/esperado pela tendência log-linear de Poisson de 2000-2019:

1 a 14 anos: pneumonia e influenza 1,30 (obs/esp 1,53); infecciosas 1,27 (1,64); respiratórias outras 1,21 (1,64); digestivas 1,15; neoplasias 0,94 (0,92); congênitas 1,04; afogamento 0,98; agressão por arma de fogo 0,50 (0,42); pedestre atropelado 0,63.
Menores de 1 ano: respiratórias outras 1,66 (2,46); acidentes outros 1,44 (1,42), grupo que inclui sufocação; infecciosas 1,15 (1,89); perinatais 0,94; congênitas 1,04.
Taxa total 1 a 14 anos: 32,7 (2015-2019), 27,7 (2020-2021), 33,3 (2022-2024) por 100 mil.

Leitura: o retorno acima do esperado concentra-se em causas infecciosas e respiratórias, e é pequeno ou ausente em câncer e malformações. Mortes por agressão com arma de fogo e atropelamento caem. Causas mal definidas e infecciosas têm tendência pré-pandêmica de queda forte, o que aumenta a razão observado/esperado; a extrapolação linear de quatro janelas é frágil e deve ser tratada como indício.

## 3. Estados (1 a 14 anos e menores de 1 ano)

Razão 2022-2024 / 2015-2019 para 1 a 14 anos: de 0,85 no Ceará a 1,32 em Roraima. Acima de 1 com IC 95% aproximado: Roraima, Rondônia, Mato Grosso do Sul, Mato Grosso e São Paulo. Abaixo de 1: Ceará. Heterogeneidade entre UFs: Q de Cochran 112,8 (p < 0,001), I² = 77% (1 a 14 anos); menores de 1 ano, Q = 86,8, I² = 70%. Para menores de 1 ano, Mato Grosso do Sul 1,10, Acre 1,09, Roraima 1,09 e Mato Grosso 1,08 no alto; Rio Grande do Norte e Ceará 0,91 no baixo.

Leitura: a recuperação não foi uniforme. Norte, Centro-Oeste e São Paulo voltaram acima do patamar anterior; parte do Nordeste ficou abaixo. Esse desenho é ecológico, e a heterogeneidade é maior do que o acaso Poisson explicaria, mas não indica o motivo.

## Limites que valem para tudo acima

1. Mortalidade não é morbidade nem uso de serviços. Nada aqui diz se o atendimento pediátrico aumentou.
2. O denominador de 2022-2024 vem do POPSVS, que passou a usar o Censo 2022. Uma revisão do denominador por UF poderia criar ou apagar parte das razões estaduais; isso não foi testado. Os IC ignoram a incerteza da população.
3. As janelas 2020-2021 (2 anos) e 2022-2024 (3 anos) são curtas; não separei anos nem ondas, então sazonalidade e a onda do vírus sincicial respiratório não foram examinadas.
4. Não houve ajuste por idade dentro das faixas, por cobertura do SIM, nem comparador para diferença em diferenças.
5. A extrapolação de tendência usa só quatro pontos; não é uma série interrompida formal.
6. Nenhum mecanismo foi testado. Vacinação, imunidade e acesso são hipóteses, listadas em MAPA_HIPOTESES.md.
