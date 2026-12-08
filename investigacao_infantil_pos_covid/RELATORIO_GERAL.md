# Relatório geral: infância pós-COVID, primeira rodada

Data: 05/12/2026. Escopo executado: auditoria do EXPVIDA, análise de mortalidade infantojuvenil com os dados que já estão lá e uma busca de literatura limitada ao PubMed. **A investigação não está concluída** pelos critérios da missão, e o motivo está abaixo.

## O que não foi feito e por quê

A pergunta principal fala de atendimentos, internações, perfil de doenças, saúde mental, neurodesenvolvimento e clima. O EXPVIDA só tem mortalidade (SIM), população e algumas bases socioeconômicas; não tem SIH/SUS, SIVEP-Gripe, SINASC, SI-PNI, dados ambientais nem de saúde mental. Esta sessão também não tinha shell no notebook, então não baixei nada do DATASUS. Por isso a hipótese do pesquisador, de que os atendimentos pediátricos aumentaram, **não foi testada**. Não há resultado nem a favor nem contra. Também ficaram sem fazer: análise municipal e microrregional, Moran/LISA, modelos multinível, DAGs, séries anuais e busca em SciELO, LILACS, BVS e bases pagas.

## As cinco descobertas, com o grau de confiança de cada uma

1. **A mortalidade de 1 a 9 anos caiu cerca de 17% em 2020-2021 e voltou, em 2022-2024, a ficar igual ou acima de 2015-2019.** De 1 a 4 anos, razão de 1,085 (meninos) e 1,093 (meninas); de 5 a 9, 1,022 e 1,088. A queda histórica de 2000 a 2019 foi interrompida. Confiança: média. Os números de taxa vêm de contagens grandes, mas o denominador de 2022-2024 vem de estimativa ligada ao Censo 2022.
2. **O retorno acima do esperado se concentra em causas infecciosas e respiratórias** (1 a 14 anos: pneumonia/influenza 1,30, infecciosas 1,27, respiratórias 1,21 vs 2015-2019), e não em câncer ou malformações. Confiança: média-baixa; a extrapolação de tendência usa quatro pontos.
3. **A recuperação foi desigual entre estados** (1 a 14 anos: Ceará 0,85, Roraima 1,32; I² = 77%). Acima de 1: RR, RO, MS, MT e SP; abaixo: CE. Confiança: média; sensível ao denominador.
4. **Menores de 1 ano ficaram estáveis em relação a 2015-2019 (razão 1,002), o que está acima da queda esperada.** Perinatais caíram (0,94) e respiratórias outras subiram (1,66). Confiança: média-baixa.
5. **Mortes por arma de fogo e atropelamento em 1 a 14 anos caíram** (razões 0,50 e 0,63), e a mortalidade de meninos de 15 a 19 anos caiu 29% em relação a 2015-2019. Confiança: média; causas de 15 a 19 anos não foram separadas.

Nenhuma causalidade é afirmada. Mecanismos candidatos (dívida de imunidade, queda vacinal documentada em 2019-2020 por estudos brasileiros, acesso) não foram testados.

## Veredito franco de prontidão

Um revisor da RESS apontaria hoje: (a) não há desfecho de utilização de serviços, que é o centro da pergunta; (b) o denominador de 2022-2024 pode mudar as razões estaduais; (c) janelas de 2 e 3 anos impedem séries interrompidas e ondas; (d) extrapolação de tendência frágil; (e) busca de literatura incompleta. **Eu não enviaria nada a uma revista agora.** Está pronto para virar projeto, não artigo.

## Recomendação

Primeiro trabalho: o Artigo B fundido com a quarta linha (mortalidade de 1 a 9 anos acima da tendência e desigual entre territórios), com três passos antes de escrever: obter série anual de óbitos e população, checar o denominador do Censo 2022, e fazer busca em SciELO, LILACS e relatórios do Ministério da Saúde. O Artigo A só depois de baixar o SIH/SUS e o SIVEP-Gripe.

## Arquivos desta pasta

INVENTARIO_BASES.csv, LACUNAS_DADOS.md, REVISAO_LITERATURA.csv (10 referências, verificadas no PubMed; resultados só até onde li o resumo), MAPA_HIPOTESES.md, RESULTADOS_EXPLORATORIOS.md, ORIGINALIDADE_CIENTIFICA.md, PROPOSTAS_ARTIGOS.md, GRAFICOS/, TABELAS/, ANALISES_REPRODUZIVEIS/.

Os arquivos originais do EXPVIDA não foram alterados: li cópias e só escrevi nesta pasta nova.

Fontes de literatura: PubMed (DOIs em REVISAO_LITERATURA.csv).
