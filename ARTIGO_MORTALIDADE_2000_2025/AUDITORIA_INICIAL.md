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
