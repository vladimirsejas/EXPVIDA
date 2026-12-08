# -*- coding: utf-8 -*-
"""Monta o manuscrito final do Artigo 2 (Rebep) a partir do texto-base e das tabelas geradas dos CSVs.
Entradas: base.txt (texto anterior), tab1.md, tab2.md, tab3.md, s1.md, s2.md. Saidas: artigo2_rebep_final.md e artigo2_suplementar.md"""
import io

L = io.open('base.txt', encoding='utf-8').read().split('\n')
g = lambda a, b: '\n'.join(L[a - 1:b])           # linhas a..b (1-indexadas)
T = {k: io.open(k + '.md', encoding='utf-8').read().strip() for k in ['tab1', 'tab2', 'tab3', 's1', 's2']}

intro_final = ("Este artigo toma o estudo de Calazans, Guimarães e Nepomuceno (2023) como ponto de partida e entrega o mesmo conjunto de resultados, "
 "isto é, a esperança de vida ao nascer e a dispersão da idade à morte por região e sexo, e a decomposição de suas mudanças por idade e grupo de causas, "
 "com um procedimento próprio, descrito nos Métodos e confrontado com os valores publicados. Estende o estudo em três direções: no tempo, de 2000 a 2024; "
 "no território, do Brasil e das cinco grandes regiões às 27 unidades da federação; e no detalhamento das causas, com a separação de agressões, "
 "acidentes de transporte e covid-19. O objetivo é responder se a desigualdade territorial de sobrevivência no Brasil diminuiu ou aumentou entre 2000 e 2024, "
 "em que fases e por quais causas, no nível e na dispersão da idade à morte, e em que medida a resposta depende do tratamento dado aos óbitos não registrados.")

decomp_met = ("As mudanças em e₀ e no e† entre dois momentos foram decompostas por grupo etário quinquenal e grupo de causas pelo método de mudança contínua de Horiuchi, Wilmoth e Pletcher (2008), "
 "o mesmo empregado no estudo de referência. O método supõe que a medida f (no caso, e₀ ou e†) é função de um vetor de taxas de mortalidade específicas por idade e causa, "
 "X = [x₁, x₂, …, xₙ], que muda continuamente entre os momentos t₁ e t₂. A diferença total é então a soma das contribuições de cada taxa:")
decomp_met2 = ("em que cᵢ é a parte da mudança total produzida pela variação da i-ésima taxa, isto é, pela mortalidade de uma causa em um grupo etário. As integrais foram aproximadas numericamente em 50 passos. "
 "As decomposições foram feitas entre 2008 e 2018, o intervalo do estudo de referência, para o Brasil e as grandes regiões, por sexo, com a revisão de 2024 do IBGE e a estrutura de causas de referência, "
 "e, para os homens, com as causas externas separadas em agressões, acidentes de transporte e demais causas externas. Em todas as decomposições examinadas, "
 "a soma das contribuições reproduziu a mudança observada com erro absoluto inferior a 0,0001 ano.")

validacao = ("Para verificar se o procedimento reproduz os valores do estudo de referência, calcularam-se e₀ e e† para 2008 e 2018, por sexo, para o Brasil e as cinco regiões, com as taxas corrigidas pela revisão de 2013 do IBGE, "
 "e os valores foram comparados aos da Tabela 1 de Calazans, Guimarães e Nepomuceno (2023), sem nenhum ajuste para aproximá-los. A esperança de vida ao nascer foi reproduzida com diferença absoluta máxima de 0,08 ano em todas as 24 comparações. "
 "O e† apresentou diferenças sistemáticas, com valores inferiores aos publicados para os homens (de 0,43 a 0,89 ano) e diferenças entre −0,57 e +0,25 ano para as mulheres. "
 "Testaram-se cerca de vinte especificações alternativas do cálculo de e†, combinando a fórmula (vida restante média de quem morre no intervalo ou e(x) no início do intervalo), a extensão do grupo aberto pelo modelo de Kannisto "
 "e escolhas de tábua como a primeira faixa 0–4, o grupo final fechado e a idade final de 80 anos. Nenhuma reduziu a diferença máxima para menos de 0,64 ano, e as variantes que alteram o grupo final pioram também a reprodução de e₀. "
 "Como as diferenças persistem sob especificações razoáveis, é provável que decorram de detalhes do procedimento original não descritos no artigo, como a construção de tábuas por idade simples; "
 "o repositório que os autores indicam para os scripts estava vazio em 7 de dezembro de 2026, o que impediu a conferência direta. "
 "Por isso, os níveis de e† não são comparáveis aos publicados, e o e† é analisado aqui apenas por suas diferenças entre regiões e ao longo do tempo dentro deste estudo, calculado sempre pelo mesmo procedimento. "
 "As análises foram feitas em Python. O código e as tabelas de resultados serão disponibilizados em repositório público após a avaliação, e podem ser fornecidos aos editores durante o processo.")

ia = ("Uso de ferramentas de inteligência artificial\n\n"
 "Todas as escolhas e decisões deste trabalho são do autor: foi ele quem escolheu o tema, estabeleceu as diretrizes, definiu os caminhos da investigação e a forma do artigo, selecionou as fontes e os métodos, dirigiu e conferiu todas as análises, interpretou os resultados e definiu o conteúdo final do texto. "
 "Como apoio a esse trabalho, foram utilizadas as ferramentas Claude e Claude Code (Anthropic), ChatGPT e Codex (OpenAI), Microsoft Copilot (Microsoft) e Gemini (Google), sempre a partir das instruções do autor, nas seguintes etapas: "
 "escrita e execução de código dos scripts de análise conforme as especificações do autor; conferência dos resultados e das referências bibliográficas; apoio na redação e na organização do texto; revisão gramatical e aprimoramento da legibilidade; "
 "e tradução do título, do resumo e das palavras-chave para o inglês e o espanhol. Todo o conteúdo foi revisado e aprovado pelo autor, que assume integral responsabilidade pelo trabalho.")

FONTE = "Fonte: Ministério da Saúde, Sistema de Informações sobre Mortalidade (SIM/DATASUS), 2000–2024; IBGE, Projeções da População, revisões 2013 e 2024."
FONTE24 = "Fonte: Ministério da Saúde, Sistema de Informações sobre Mortalidade (SIM/DATASUS), 2008 e 2018; IBGE, Projeções da População, revisão 2024."

resultados = f"""Resultados

Validação e escolha da correção

Com a correção pela revisão de 2013 do IBGE, a mesma usada por Calazans, Guimarães e Nepomuceno (2023), a esperança de vida ao nascer foi reproduzida com diferença entre −0,08 e +0,01 ano nas 24 comparações (cinco regiões e Brasil, dois sexos, 2008 e 2018). Sem correção, as diferenças chegaram a 6,11 anos, o que confirma que o tratamento do sub-registro é decisivo para os níveis regionais (Quadro S1, no material suplementar).

Reproduzir o estudo, porém, não garante que a correção usada nele seja a mais adequada. O diagnóstico de cobertura mostra que a revisão de 2013 produz valores implausíveis com frequência: em 1.028 das 4.950 combinações de unidade, sexo, ano e faixa etária (21%), o SIM registraria mais mortes do que a tábua admite (897 casos com cobertura acima de 1,05) ou menos da metade (131 casos). Nas cinco grandes regiões, 138 dos 167 casos implausíveis (83%) ocorrem no Sul e no Sudeste. Para os homens do Sudeste, a cobertura implícita passa de 0,93 em 2000 para 1,07 em 2010 e 1,17 em 2024; no Sul, de 0,96 para 1,09 e 1,17. Em outras palavras, a revisão de 2013 subestima a mortalidade do Sul e do Sudeste, o que eleva artificialmente a esperança de vida dessas regiões e amplia a distância em relação ao Norte e ao Nordeste.

Com a revisão de 2024, que incorpora dois censos, os casos implausíveis caem para 69 (1,4%). Metade deles (33) está em 2024, ano de dados ainda preliminares, e 26 estão entre 2000 e 2004; entre as unidades da federação, concentram-se no Maranhão (15), no Distrito Federal (8) e no Rio Grande do Norte (6). Para os homens, a cobertura implícita fica entre 0,94 e 1,05 no Sul e no Sudeste nos anos mostrados, e no Norte e no Nordeste sobe de 0,66 e 0,68 em 2000 para 0,98 e 1,00 em 2024. Esse padrão é coerente com a melhora do registro de óbitos descrita por Lima e Queiroz (2014) e por Queiroz et al. (2017). Por essas razões, a revisão de 2024 foi tomada como correção principal e a de 2013 é apresentada para comparação com o estudo de referência. Há uma ressalva: como a revisão de 2024 foi construída com os próprios registros de óbitos e com os censos, uma cobertura próxima de 1 é em parte consequência do método, e não uma verificação independente.

Desigualdade entre as grandes regiões, 2000–2024

O Gráfico 1 mostra a diferença entre o maior e o menor valor regional de e₀ (painéis A e B) e de e† (painéis C e D), ano a ano, nas três versões da correção. Com a revisão de 2013, a desigualdade em e₀ cresce de forma quase linear de 2000 a 2019, de 4,92 para 5,85 anos entre os homens e de 4,50 para 5,27 entre as mulheres (valores anuais), reproduzindo o resultado central de Calazans, Guimarães e Nepomuceno (2023). A regularidade dessa linha merece atenção: tábuas projetadas tendem a produzir trajetórias suaves, e parte da tendência pode refletir as hipóteses da projeção, e não a mortalidade observada.

GRÁFICO 1 – Diferença entre a maior e a menor esperança de vida ao nascer (e₀, painéis A e B) e dispersão da idade à morte (e†, painéis C e D) entre as grandes regiões, por sexo e versão da correção, Brasil, 2000–2024 (anos). A faixa cinza indica 2020–2021

![](results/grafico1_artigo2.png){{width=6.3in}}

{FONTE}

Com a revisão de 2024, a trajetória de e₀ é outra. Entre os homens, a diferença cai de 2,64 anos em 2000 para 0,72 em 2008 e 0,71 em 2010, volta a subir até 1,74 em 2018, salta para 3,61 em 2020 e é de 1,67 em 2024 (valores anuais). Entre as mulheres, cai de 3,15 em 2000 para 0,63 em 2011, oscila entre 0,52 e 0,80 até 2019, sobe para 3,04 em 2020 e é de 0,50 em 2024. A versão sem correção segue o mesmo desenho geral, com níveis próximos aos da revisão de 2024 a partir de 2010. O Quadro S2 (material suplementar) apresenta os resultados por período (2000–2004, 2005–2009, 2010–2014, 2015–2019, 2020–2021 e 2022–2024), que são os valores usados no restante do texto, exceto onde indicado como anuais.

O resultado tem, portanto, duas partes. Entre os homens, a diferença regional em e₀ na revisão de 2024 cai de 2,33 anos em 2000–2004 para 0,90 em 2005–2009, e sobe depois para 1,05, 1,66 e 1,72 nos períodos seguintes; no intervalo estudado por Calazans, Guimarães e Nepomuceno (2023), o aumento se mantém, de 0,72 ano em 2008 para 1,74 em 2018. O nível, porém, é cerca de um terço do obtido com a revisão de 2013 e o aumento parte de um mínimo histórico, depois de uma queda acentuada no início dos anos 2000. Entre as mulheres, o aumento de 2008 a 2018 não se confirma: a diferença passa de 1,13 para 0,80 ano, e desde 2010–2014 permanece entre 0,63 e 0,69 ano fora da pandemia. Na série completa, ambos os sexos terminam com desigualdade regional em e₀ menor do que no início, e o maior aumento isolado é o da pandemia, desfeito em grande parte até 2022.

Entre as 27 unidades da federação, o desvio-padrão de e₀ na revisão de 2024 segue o mesmo desenho: entre os homens, 1,43 ano em 2000–2004, 1,04 em 2005–2009, 1,06 em 2010–2014, 1,22 em 2015–2019, 1,50 na pandemia e 1,21 em 2022–2024; entre as mulheres, 1,50, 0,89, 0,81, 0,92, 1,51 e 1,03 ano. A amplitude entre unidades é bem maior do que entre regiões, o que indica que parte importante da desigualdade está dentro das próprias regiões.

O e† do Brasil caiu em todo o período, de 16,24 anos em 2000–2004 para 14,20 em 2022–2024 entre os homens, e de 13,82 para 11,98 entre as mulheres. A diferença regional em e† também diminuiu, e sem a interrupção observada para o nível (Gráfico 1, painéis C e D, e Quadro S2). Entre os homens, passou de 2,85 anos em 2000–2004 para 2,26, 2,11 e 1,90 nos períodos seguintes e 1,59 em 2022–2024, período em que a diferença em e₀ foi de 1,72 ano, quase o dobro da de 2005–2009. Entre as mulheres, caiu de 2,30 para 0,93 ano em 2015–2019 e foi de 0,71 em 2022–2024. O desvio-padrão do e† entre as unidades da federação segue o mesmo sentido: entre os homens, de 1,01 para 0,75 ano, e entre as mulheres, de 0,97 para 0,54. Essa queda ocorre também nas outras duas versões da correção: entre os homens, a diferença regional em e† vai de 2,82 para 1,71 anos com a revisão de 2013 e de 3,28 para 1,73 sem correção; entre as mulheres, de 2,11 para 0,96 e de 3,02 para 0,90.

Esperança de vida e dispersão da idade à morte em 2008 e 2018

Entre 2008 e 2018, com a revisão de 2024, a esperança de vida do Brasil aumentou de 70,22 para 72,45 anos entre os homens (3,17%) e de 77,70 para 79,45 anos entre as mulheres (2,25%), e a dispersão da idade à morte diminuiu de 15,37 para 14,58 anos (−5,10%) e de 13,07 para 12,31 anos (−5,78%), respectivamente (Tabela 1), o que indica maior concentração dos óbitos nas idades avançadas. Todas as regiões ganharam esperança de vida e reduziram o e†, mas não no mesmo ritmo. Entre os homens, o maior ganho foi o do Sul (2,66 anos) e o menor, o do Nordeste (1,53), de modo que a diferença entre a maior e a menor esperança de vida regional aumentou de 0,72 para 1,74 ano; entre as mulheres, o maior ganho foi o do Norte (2,15) e o menor, o do Sudeste (1,58), e a diferença diminuiu de 1,13 para 0,80 ano. A diferença regional no e† diminuiu nos dois sexos: de 2,17 para 1,87 anos entre os homens e de 1,80 para 0,98 entre as mulheres. A redução do e† entre os homens foi de 0,56 ano no Norte a 1,18 no Centro-Oeste, e entre as mulheres, de 0,36 ano no Sul a 1,23 no Nordeste.

TABELA 1 – Esperança de vida ao nascer e dispersão da idade à morte, por sexo, Brasil e grandes regiões, 2008 e 2018 (revisão de 2024 do IBGE)

{T['tab1']}

{FONTE24}

Nota: variação percentual entre parênteses.

Decomposição da esperança de vida ao nascer, 2008–2018

A redução da mortalidade por doenças do aparelho circulatório foi o principal componente do ganho de esperança de vida no Brasil, com 0,85 ano para os homens e 1,02 para as mulheres (Tabela 2). Em seguida, entre os homens, vieram as causas mal definidas (0,41), as causas externas (0,24) e as afecções perinatais (0,23); entre as mulheres, as causas mal definidas (0,41), as afecções perinatais (0,19) e as doenças endócrinas, nutricionais e metabólicas (0,19). A contribuição das causas mal definidas foi a maior de todas no Norte (1,06 ano para os homens e 1,10 para as mulheres). Como a taxa total é a do IBGE, a queda das causas mal definidas, mais intensa no Norte e no Nordeste, aparece aqui como contribuição positiva e reflete, em parte, melhora do registro, não redução de risco, e deve ser lida junto com as contribuições das demais causas.

TABELA 2 – Contribuição de cada grupo de causas de óbito para a variação da esperança de vida ao nascer, por sexo, Brasil e grandes regiões, 2008–2018 (anos; revisão de 2024 do IBGE)

{T['tab2']}

{FONTE24}

Nota: decomposição de Horiuchi com 50 passos; a soma das contribuições reproduz a mudança observada com erro inferior a 0,0001 ano. As linhas "dos quais" detalham as causas externas dos homens nas regiões; a separação não foi calculada para o Brasil.

Entre os homens, a mortalidade por causas externas reduziu a esperança de vida no Norte (−0,23 ano) e no Nordeste (−0,15) e a aumentou no Sudeste (0,52), no Sul (0,51) e no Centro-Oeste (0,42). A separação mostra que as agressões respondem pelo sinal negativo no Norte (−0,48) e no Nordeste (−0,41), enquanto no Sudeste (+0,21) e no Sul (+0,15) a queda da mortalidade por agressões somou-se ao ganho; os acidentes de transporte contribuíram positivamente em todas as regiões, de +0,09 ano no Nordeste a +0,35 no Sul. Entre as mulheres, a contribuição das causas externas foi pequena em todas as regiões (de 0,00 no Norte e no Nordeste a 0,10 no Centro-Oeste). Nas doenças respiratórias, a contribuição foi negativa para os homens do Norte (−0,04) e do Nordeste (−0,08) e para as mulheres do Nordeste (−0,23) e do Norte (−0,05).

O ganho maior do Sul sobre o do Nordeste entre os homens (1,12 ano) decompõe-se, em grande parte, pelas causas externas (0,66 ano): as agressões respondem por 0,57 ano, ou 51% da diferença, e os acidentes de transporte por 0,26, enquanto as demais causas externas atuam em sentido contrário (−0,16). Somam-se as neoplasias (0,39), as doenças circulatórias (0,30) e as respiratórias (0,25); as afecções perinatais (−0,21), as doenças endócrinas, nutricionais e metabólicas (−0,11) e as causas mal definidas (−0,08) reduzem a diferença, porque o Nordeste ganhou mais do que o Sul nessas causas. O Gráfico 2 mostra que a perda por agressões no Norte e no Nordeste se concentra entre 15 e 29 anos (−0,34 dos −0,48 ano no Norte e −0,33 dos −0,41 no Nordeste), enquanto no Sudeste e no Sul esses grupos etários contribuíram positivamente (+0,10 e +0,11 ano).

GRÁFICO 2 – Contribuição de cada grupo etário e grupo de causas para a variação da esperança de vida ao nascer (e₀, coluna esquerda) e da dispersão da idade à morte (e†, coluna direita), homens, grandes regiões, 2008–2018 (anos; revisão de 2024 do IBGE)

![](results/grafico2_artigo2.png){{width=6.3in}}

{FONTE24}

Decomposição da dispersão da idade à morte, 2008–2018

Na Tabela 3, uma contribuição negativa indica que a mudança na mortalidade daquela causa reduziu a dispersão e uma contribuição positiva, que a aumentou. No Brasil, a redução do e† entre os homens (−0,78 ano) deveu-se às causas externas (−0,19), às afecções perinatais (−0,18), às doenças respiratórias (−0,14) e às infecciosas, gravidez, parto e puerpério (−0,12), em parte compensadas pelas doenças circulatórias (+0,12) e pelas causas mal definidas (+0,09). Entre as mulheres (−0,76), os principais componentes foram as doenças respiratórias (−0,18), as afecções perinatais (−0,16), as infecciosas (−0,13) e as causas externas (−0,10), compensados por causas mal definidas (+0,11) e circulatórias (+0,09). O efeito das doenças circulatórias sobre o e† depende da região: aumentou a dispersão no Sudeste (+0,19 homens, +0,13 mulheres) e no Sul (+0,22 e +0,26), onde a queda dessa mortalidade se concentrou nas idades mais avançadas (Gráfico 2), e foi nulo ou negativo no Norte e no Nordeste, com exceção dos homens do Nordeste (+0,03).

TABELA 3 – Contribuição de cada grupo de causas de óbito para a variação da dispersão da idade à morte, por sexo, Brasil e grandes regiões, 2008–2018 (anos; revisão de 2024 do IBGE)

{T['tab3']}

{FONTE24}

Nota: decomposição de Horiuchi com 50 passos; a soma das contribuições reproduz a mudança observada com erro inferior a 0,0001 ano. Contribuição negativa: redução da dispersão. As linhas "dos quais" detalham as causas externas dos homens nas regiões.

Entre os homens, o e† diminuiu em todas as regiões, e a diminuição foi 0,31 ano maior no Nordeste (−0,96) do que no Sul (−0,65). As agressões atuaram no sentido contrário: elevaram o e† no Nordeste (+0,28) e no Norte (+0,33) e o reduziram no Sul (−0,11) e no Sudeste (−0,13), o que, isoladamente, ampliaria em 0,39 ano a diferença entre Nordeste e Sul. Esse efeito foi mais do que compensado por outras causas: as diferenças entre as regiões nas contribuições das doenças respiratórias (−0,29 ano), das doenças circulatórias (−0,18) e das afecções perinatais (−0,16) favoreceram a aproximação, e os acidentes de transporte atuaram em sentido oposto (+0,16). Entre as mulheres, o e† diminuiu mais no Nordeste (−1,23) e no Norte (−1,05) do que no Sudeste (−0,47) e no Sul (−0,36), sobretudo pelas doenças respiratórias (−0,39 e −0,32 contra −0,06 nas duas regiões do Sudeste e do Sul), pelas afecções perinatais e pelas doenças circulatórias, e a diferença regional diminuiu de 1,80 para 0,98 ano. Em síntese, a violência de jovens elevou o nível e a dispersão da mortalidade masculina no Nordeste e no Norte, mas, no e†, outras causas, entre elas a redução da mortalidade infantil e respiratória, mais intensa nessas regiões, predominaram.

Para verificar se a piora das agressões no Norte e no Nordeste decorre da queda das causas mal definidas, examinou-se a participação das agressões nos óbitos de homens de 15 a 29 anos sem as causas mal definidas. Entre 2005–2009 e 2015–2019, ela passou de 49,3% para 58,3% no Nordeste e de 47,8% para 55,9% no Norte, e variou de 39,5% para 41,5% no Sul e de 42,6% para 36,7% no Sudeste. A participação das causas mal definidas nesse grupo caiu, de 2000–2004 a 2015–2019, de 9,1% para 2,7% no Nordeste e de 11,3% para 3,5% no Norte. Portanto, a elevação da participação das agressões no Norte e no Nordeste persiste depois da exclusão das causas mal definidas, embora esse indicador, calculado com óbitos sem correção do sub-registro, descreva participações e não taxas.

Pandemia e período posterior

{g(209, 213)}"""

# ---------- discussão
disc_e = ("A análise da dispersão da idade à morte qualifica esse resultado. Calazans, Guimarães e Nepomuceno (2023) haviam observado, entre 2008 e 2018, aumento da diferença regional na esperança de vida e diferenças praticamente constantes no e†. "
 "Neste estudo, com a revisão de 2024, a diferença regional em e₀ aumentou entre os homens (de 0,72 para 1,74 ano), mas a diferença em e† diminuiu nos dois sexos (de 2,17 para 1,87 anos entre os homens e de 1,80 para 0,98 entre as mulheres) e continuou a cair depois de 2018. "
 "A decomposição indica por quê: a violência de jovens elevou o e† no Norte e no Nordeste (agressões: +0,33 e +0,28 ano entre os homens) e o reduziu no Sudeste e no Sul (−0,13 e −0,11), mas esse efeito foi mais do que compensado por causas que reduziram a dispersão mais intensamente no Norte e no Nordeste, "
 "sobretudo as doenças respiratórias, as afecções perinatais e as doenças circulatórias. A diferença com o estudo de referência pode decorrer da correção adotada ou do cálculo do e†, que não foi reproduzido, e por isso não deve ser lida como contradição. "
 "O que os dados deste estudo indicam, de todo modo, é que a violência de jovens afetou o nível e, em menor grau, a dispersão, e que outros movimentos, sobretudo a redução da mortalidade infantil e respiratória nas regiões mais pobres, continuaram a aproximar as regiões na dispersão. "
 "Isso é compatível com a observação de Duarte et al. (2002) de que os ganhos de esperança de vida foram maiores onde os níveis iniciais eram mais baixos, e sugere que a convergência por ganhos em idades jovens e infantis e a divergência por mortes violentas de jovens adultos operam em direções opostas, com resultado líquido distinto conforme a medida.")

disc_lim = ("Algumas limitações devem ser consideradas. Primeiro, o e† não pôde ser reproduzido: cerca de vinte especificações da tábua de vida e da fórmula foram testadas e nenhuma reduziu a diferença máxima para menos de 0,64 ano. "
 "Por isso, as conclusões sobre o nível se apoiam em e₀, e as sobre dispersão se limitam a comparações internas ao estudo; replicá-las com tábuas por idade simples é o passo seguinte. "
 "Segundo, a desigualdade entre unidades da federação é bem maior do que entre regiões, o que indica que parte importante da desigualdade está dentro das regiões e merece análise própria. Terceiro, os dados de 2024 são preliminares. "
 "Quarto, as causas mal definidas e as mortes violentas de intenção indeterminada não foram redistribuídas; como a taxa total é a do IBGE, a queda das causas mal definidas aparece como contribuição positiva às demais medidas e, em parte, reflete melhora do registro. "
 "A verificação aqui feita, restrita a homens de 15 a 29 anos, mostra que a queda das causas mal definidas não explica a elevação da participação das agressões no Norte e no Nordeste, mas não elimina a possibilidade de que parte dos homicídios esteja registrada como intenção indeterminada, "
 "problema documentado para a Bahia por Souza, Souza e Pinto (2019) e avaliado para o conjunto do país por Cerqueira e Lins (2024). Quinto, a revisão de 2024 foi construída com os próprios registros de óbitos e com os censos, o que torna a cobertura implícita próxima de 1 em parte circular. "
 "Sexto, a escolha da revisão de 2024 como versão principal foi feita depois de observar os dados, e por isso as três versões são apresentadas. Sétimo, o desenho é ecológico e descritivo, e as decomposições medem contribuições estatísticas, não causas.")

# monta com cuidado: Métodos (linhas 39-83 do base, com substituições)
metodos_ate_eq = '\n'.join(L[38:80])      # linhas 39..80 (ate o paragrafo antes de "Decomposição" texto)
# localizar índices por conteúdo para robustez
def idx(txt, start=0):
    for i in range(start, len(L)):
        if L[i].startswith(txt): return i
    raise SystemExit('nao achei: ' + txt)
i_met = idx('Métodos'); i_dec = idx('Decomposição', i_met); i_eq = idx('$$f', i_dec); i_cj = idx('em que cᵢ', i_eq)
i_med = idx('Medidas de desigualdade territorial'); i_ver = idx('Verificação do efeito'); i_val = idx('Validação', i_ver); i_res = idx('Resultados', i_val)
i_disc = idx('Discussão', i_res); i_a = idx('A análise da dispersão', i_disc); i_b = idx('Algumas limitações', i_a); i_cf = idx('Considerações finais', i_b); i_ia = idx('Declaração sobre o uso', i_cf); i_ref = idx('Referências', i_ia)
i_intro_obj = idx('Este artigo amplia o estudo', idx('Introdução'))

partes = []
partes += L[:i_intro_obj] + [intro_final] + L[i_intro_obj + 1:i_dec + 2]       # intro ... "Decomposição" + linha em branco
partes += [decomp_met, '']
partes += L[i_eq - 1:i_cj]                                                    # linha em branco + equação
partes += [decomp_met2, '']
partes += L[i_med:i_val + 2]                                                  # medidas de desigualdade ... "Validação" + em branco
partes += [validacao, '', ia, '']
partes += [resultados, '']
partes += L[i_disc:i_a] + [disc_e, ''] + L[i_a + 2:i_b] + [disc_lim, ''] + L[i_cf:i_ia] + L[i_ref:]
texto = '\n'.join(partes)
io.open('artigo2_rebep_final.md', 'w', encoding='utf-8').write(texto)

sup = f"""Material suplementar

Convergência interrompida: violência, pandemia e desigualdades regionais na esperança de vida no Brasil, 2000–2024

QUADRO S1 – Diferença entre os valores aqui calculados e os de Calazans, Guimarães e Nepomuceno (2023), Brasil e grandes regiões, 2008 e 2018 (anos; 24 comparações por linha)

{T['s1']}

{FONTE}

QUADRO S2 – Diferença entre a maior e a menor esperança de vida ao nascer (e₀) e dispersão da idade à morte (e†) entre as grandes regiões, por sexo, versão da correção e período (anos)

{T['s2']}

{FONTE}
"""
io.open('artigo2_suplementar.md', 'w', encoding='utf-8').write(sup)
print('ok', len(texto.split()), 'palavras (texto completo)')
