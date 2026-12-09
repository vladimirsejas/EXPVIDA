# Auditoria inicial — artigo de mortalidade por todas as causas (2000–2025)

**Projeto principal:** EXPVIDA  
**Ferramenta metodológica:** Mosaico-SUS  
**Branch de trabalho:** `artigo-mortalidade-2000-2025`  
**Base da branch:** `1b5f71e27e9f804e8f0d18ca5f73f35c0966f634` (main, 2026-12-08)  
**Status:** auditoria documental inicial; ainda não é validação dos microdados nem resultado final do artigo.

## 1. Escopo confirmado

O manuscrito investigará mortalidade por todas as causas básicas classificáveis no SIM, no Brasil, entre 2000 e 2025, com análise por sexo, idade e território. Causas externas e violência serão dimensões da classificação geral, não o foco exclusivo.

O EXPVIDA é o repositório de pesquisa. O Mosaico-SUS é ferramenta auxiliar para tábuas de vida, expectativa de vida e exercícios de eliminação hipotética de causas. Não será objeto do artigo.

## 2. Inventário já documentado no EXPVIDA

O `LEIAME.md` e `DESENHO_METODOLOGICO.md` descrevem uma execução nacional do SIM/POPSVS de 2000 a 2024, por município, microrregião, UF e Brasil, homens e mulheres.

Arquivos derivados identificados na documentação:
- `BRASIL_municipios.csv`
- `BRASIL_microrregioes.csv`
- `BRASIL_ufs_e_brasil.csv`
- `BRASIL_taxas_por_idade.csv`
- `BRASIL_RESUMO.md`
- `CAUSAS_MUNICIPIO.csv`
- `POP_MUNICIPIO.csv`
- `MUNICIPIO_MICRORREGIAO.csv`
- `VIOLENCIA_MICRO_ANUAL.csv`
- `VIOLENCIA_ANUAL_MUNICIPIO.csv`

O inventário de bases da investigação infantojuvenil registra:
- `CAUSAS_MUNICIPIO.csv`: 4.190.204 linhas; 2000–2024 em seis janelas; município × sexo × faixa × causa; 39 grupos; faixas etárias agregadas (0, 1–14, 15–29, 30–59, 60–69, 70–79, 80+).
- `POP_MUNICIPIO.csv`: denominadores 2000–2024; a documentação aponta possível descontinuidade a partir de 2022 por ligação ao Censo 2022 e não propagação da incerteza populacional.
- `BRASIL_taxas_por_idade.csv`: microrregião, UF e Brasil × sexo × idade, sem causa; faixas etárias mais detalhadas.
- CNES listado para 2010–2024, ainda com cobertura anual a confirmar.

**Implicação:** não existe, na documentação consultada, um único painel pronto que combine causa × idade fina × microrregião × sexo × ano. Será necessário avaliar a reconstrução a partir dos microdados SIM e denominadores, sem fingir que as duas tabelas agregadas têm granularidade idêntica.

## 3. Cobertura de 2025 — achado importante

A página oficial do Portal de Dados Abertos do SUS para o conjunto SIM lista o recurso **“Mortalidade Geral 2025 - preliminar”**, com atualização indicada em 31/08/2026. A página do conjunto também lista recursos de 2024 e anos anteriores.

Fonte oficial:
- https://dadosabertos.saude.gov.br/dataset/sim

A página oficial do Ministério da Saúde explica que os dados SIM são divulgados primeiro em caráter preliminar e posteriormente em caráter definitivo, após qualificação. O calendário descrito é preliminar entre junho e agosto do ano seguinte ao óbito e definitivo até dezembro do ano seguinte.
- https://www.gov.br/saude/pt-br/acesso-a-informacao/sic/dados-em-transparencia-ativa/svsa/mortalidade

**Conclusão provisória:** 2025 não deve ser descartado por indisponibilidade geral: há recurso oficial preliminar publicado. Entretanto, isso ainda não prova que os microdados, denominadores POPSVS, campos necessários e correspondência territorial estejam prontos e completos para reproduzir toda a análise de 2000–2025. A próxima etapa é baixar/inspecionar o recurso de 2025 e verificar sua compatibilidade com o pipeline histórico. Até essa validação, 2025 será identificado como preliminar.

## 4. Estado do Mosaico-SUS

A branch `main` consultada está na versão 0.11.0. O pacote:
- lê SIM em DBC via FTP e POPSVS em ZIP;
- preserva causa básica em três caracteres para filtros por causa;
- calcula tábuas abreviadas com 18 grupos etários (0, 1–4, 5–9, ..., 75–79, 80+);
- calcula expectativa de vida e ganho potencial pela eliminação hipotética de uma causa;
- tem intervalos Poisson condicionais aos denominadores observados;
- exige períodos completos para rotular os períodos predefinidos.

O módulo `territorio.py` define períodos somente até 2024: 2000–04, 2005–09, 2010–14, 2015–19, 2020–21 e 2022–24. Portanto, o pacote não possui atualmente um período predefinido 2022–25 nem uma janela 2025. O argumento de ano aceita anos futuros, mas a agregação temporal não inclui 2025 na lista de períodos. Além disso, o caminho SIM consultado é o FTP DBC histórico; a existência do recurso 2025 em CSV no Portal de Dados Abertos exige verificar se o formato e a rota de ingestão são compatíveis.

**Decisão:** não alterar Mosaico-SUS agora. Primeiro verificar a fonte e os dados 2025 e definir o estimando do artigo. Só então fazer a menor alteração necessária, em branch isolada e com testes.

## 5. Limitações metodológicas já documentadas

O EXPVIDA registra:
- sub-registro de óbitos mais importante no início dos anos 2000 e em áreas pequenas/pobres, sem correção aplicada;
- intervalos de confiança que consideram Poisson dos óbitos, mas não incerteza dos denominadores;
- instabilidade de pequenas áreas;
- mudanças na fonte/estrutura dos denominadores em 2022 que podem afetar comparabilidade;
- faixas etárias largas na base municipal por causa;
- dados de causas e taxas gerais em produtos agregados distintos.

Esses pontos precisam entrar no desenho, nos testes de sensibilidade e nas limitações do manuscrito.

## 6. Precedentes científicos e risco de falsa novidade

A revisão já existente no EXPVIDA identificou:
- Vierboom, Preston e Hendi (2019), sobre desigualdade geográfica de mortalidade nos EUA, com decomposição da variância territorial da expectativa de vida por idade e causa;
- Nau e Firebaugh (2012), sobre decomposição S-A-T da variância da idade à morte por causa;
- GBD 2021, publicado em 2024, com decomposição da expectativa de vida por idade e causa em múltiplas escalas.

Consequentemente, não se deve alegar novidade apenas por decompor diferenças territoriais por causa, nem apresentar Shapley como invenção do princípio de decomposição. A contribuição deve ser definida depois de comparar métodos, escala, período, dados e estimandos.

## 7. Direção analítica recomendada para o manuscrito

A pergunta central deve permanecer ampla: como a composição da mortalidade por todas as causas se transformou territorialmente no Brasil entre 2000 e 2025, e como essas mudanças se relacionam com desigualdades de sobrevivência?

A estratégia deve distinguir três resultados:
1. **Estrutura e transição das causas:** participação e taxas por causa, sexo, idade e território.
2. **Desigualdade territorial de sobrevivência:** distribuição de e0/e0-80 e medidas de dispersão entre microrregiões, com cuidado especial à faixa aberta e à qualidade dos óbitos.
3. **Contribuição hipotética das causas:** ganho potencial de expectativa de vida por eliminação de causas e, se validada, decomposição contrafactual da diferença territorial. Não interpretar como efeito causal.

A classificação deve cobrir todas as causas básicas, com grupos CID-10 mutuamente exclusivos e exaustivos na medida possível, incluindo explicitamente causas mal definidas e resíduos não classificados. Não limitar a análise às quatro categorias atualmente usadas no módulo de Arriaga do Mosaico-SUS.

## 8. Próximas tarefas técnicas, em ordem

1. Confirmar acesso e baixar o recurso oficial SIM 2025 preliminar.
2. Inspecionar dicionário, layout, cobertura por UF, campos, residência, sexo, idade, causa básica e datas.
3. Confirmar denominadores populacionais por município/sexo/idade para 2025 e compatibilidade com 2000–2024.
4. Comparar totais e distribuição de 2025 entre recurso CSV oficial e qualquer arquivo DBC disponível; registrar discrepâncias.
5. Inspecionar a implementação atual de `causas_municipio.py` e o classificador de 39 grupos; provar exclusividade, fechamento e rastreabilidade CID-10.
6. Definir uma classificação geral de causas baseada na CID-10 antes de calcular resultados.
7. Reconstruir painel harmonizado causa × idade × sexo × microrregião × período, preservando faixas etárias compatíveis.
8. Executar validações e sensibilidades, incluindo 2025 preliminar separado de resultados definitivos.
9. Só então fechar a pergunta, os estimandos e o plano final de figuras/tabelas.
10. Redigir e auditar o manuscrito com base nos resultados efetivamente executados.

## 9. Estado desta auditoria

Concluído nesta etapa:
- leitura documental do desenho e do inventário EXPVIDA;
- identificação das bases e granularidades documentadas;
- confirmação em fonte oficial de que existe recurso SIM 2025 preliminar;
- inspeção da API atual do Mosaico-SUS e identificação do limite temporal dos períodos predefinidos;
- identificação de precedentes metodológicos que impedem alegações simplistas de novidade.

Ainda não concluído:
- download e validação do SIM 2025;
- validação dos denominadores de 2025;
- execução local das rotinas completas;
- testes de fechamento do classificador de causas;
- análise estatística principal;
- redação do manuscrito final.

Nenhum resultado de 2025 foi calculado nesta etapa. Nenhum teste estatístico novo foi declarado como executado.

## 10. Auditoria adicional dos classificadores de causas

A inspeção dos scripts `causas_municipio.py`, `causas_sim.py` e `causas_sim_periodos.py` identificou duas rotas de classificação distintas:

- `causas_municipio.py`: classificação detalhada municipal em aproximadamente 39 grupos, com sete faixas etárias largas (0, 1–14, 15–29, 30–59, 60–69, 70–79, 80+). Usa causa básica e, para identificar COVID em alguns registros B34.2, consulta marcador U07 nas linhas do atestado.
- `causas_sim.py` + `causas_sim_periodos.py`: classificação por microrregião, sexo e 18 faixas etárias, com 19 grupos mutuamente exclusivos descritos no cabeçalho do script. O pipeline cobre 2015–2019 e os demais períodos até 2024.

Essas duas rotas não podem ser concatenadas sem reconciliação: diferem em granularidade territorial, faixas etárias, nomenclatura e regras de classificação. O artigo precisa eleger um painel principal e usar o outro como validação/agregação complementar.

A classificação de causas municipais inclui categorias como agressões, intervenção legal, intenção indeterminada, suicídios por mecanismo, transporte por tipo, quedas, afogamentos, COVID, doenças cardiovasculares, neoplasias, doenças respiratórias, demências, renais, perinatais, congênitas, mal definidas e outras. A rota microrregional agrupa causas em categorias mais amplas. A classificação de 39 grupos deve ser validada por fechamento, e a classificação microrregional deve ser comparada com ela após agregação para grupos comuns.

**Ponto de atenção:** a documentação de `LEIAME.md` menciona 586 microrregiões em um trecho, enquanto outras especificações e produtos do projeto usam 558. Isso precisa ser resolvido diretamente a partir do cadastro territorial efetivamente usado e dos códigos únicos, não por suposição. A análise longitudinal deve congelar uma geografia harmonizada e documentar exclusões/agrupamentos.

## 11. Ajustes necessários na definição de 2025

A página oficial do SIM lista 2025 como preliminar, mas os scripts de extração de causas e violência atualmente encerram em 2024:
- `causas_municipio.py` documenta extração 2000–2024;
- `causas_sim_periodos.py` define períodos até 2024;
- `analise_violencia.py` define períodos até 2024;
- `inventario_sim_ac.py` usa `range(2000, 2025)`, portanto não inspeciona 2025.

A extensão a 2025 exige confirmar o formato e layout do recurso oficial preliminar e compatibilidade com o leitor DBC/DBF existente. Não basta acrescentar 2025 a uma lista de anos.

## 12. Prioridade metodológica atualizada

A primeira análise principal deve ser construída a partir do painel microrregional com 18 faixas etárias e causas, se o arquivo e os denominadores forem consistentes. O painel municipal de 39 grupos permite detalhamento etiológico, mas suas faixas etárias largas limitam decomposições finas por idade. A reconciliação dos dois painéis deve ocorrer antes de decidir a estrutura final de tabelas.

A análise de todas as causas não deve reproduzir automaticamente o H10 já incorporado à main. O novo manuscrito precisa responder a uma pergunta substantiva distinta e demonstrar a contribuição incremental em relação ao H10 e à literatura existente.

## 13. Reconciliação efetiva dos CSVs causa-específicos já versionados

Foi feita leitura programática dos três CSVs versionados, somando os óbitos por período e sexo e comparando-os com os totais nacionais do `BRASIL_taxas_por_idade.csv`.

A classificação por causa apresenta diferença pequena, mas não nula, em relação ao total nacional:

| Período | Sexo masculino: diferença | Sexo feminino: diferença |
|---|---:|---:|
| 2000–2004 | 1 | 2 |
| 2005–2009 | 14 | 5 |
| 2010–2014 | 351 | 219 |
| 2015–2019 | 1.060 | 693 |
| 2020–2021 | 592 | 393 |
| 2022–2024 | 795 | 569 |

As diferenças variam de praticamente zero a aproximadamente 0,03% do total nacional do respectivo sexo/período. Isso é um bom sinal de fechamento agregado, mas **não substitui** o teste de fechamento por microrregião × sexo × idade, nem identifica por si só a causa das diferenças. A reconciliação detalhada deve separar registros sem município, sexo/idade inválidos, causas sem classificação e diferenças de extração.

A contagem de códigos territoriais dos CSVs de causas é superior a 558 porque os arquivos incluem, além das 558 microrregiões presentes no painel geral, códigos terminados em `000` que representam agregados estaduais de registros sem microrregião atribuída. Eles não devem ser tratados como microrregiões adicionais nem misturados ao painel principal de 558. Devem ser preservados apenas para reconciliar totais estaduais/nacionais. O número desses códigos varia entre os arquivos/períodos; a tabela de correspondência precisa formalizar a regra.

A base `CAUSAS_OBITOS_2015_2019_V2.csv` não possui coluna `periodo`, ao contrário de `CAUSAS_OBITOS_OUTROS_PERIODOS_V2.csv`. O pipeline de consolidação deve atribuir explicitamente 2015–2019 ao primeiro arquivo, sem inferir silenciosamente a partir da ordem das linhas.

A classificação por causa de 2015–2019 contém 17 grupos; os demais períodos incluem `covid19`, totalizando 18 categorias listadas no arquivo. Essa diferença de rótulos é esperada em parte porque COVID-19 não existia como categoria etiológica naquele período, mas deve ser harmonizada na tabela de classificação (com categoria estrutural e regra temporal explícitas).

**Resultado desta checagem:** os arquivos causa-específicos já existentes são uma base real e utilizável para avançar na análise, não apenas uma proposta. A principal tarefa agora é fechar a reconciliação célula a célula e incorporar 2025, não refazer cegamente toda a série.
