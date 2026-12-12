# Auditoria de rastreabilidade — Tabelas 2 e 3 e divergência 557/558

**Projeto:** EXPVIDA  
**Repositório:** `vladimirsejas/EXPVIDA`  
**Branch desta documentação:** `documentacao-busca-reversa-artigo2`  
**Data do registro:** 12/12/2026  
**Status:** auditoria documental parcial; separação de produtos confirmada; a divergência 557/558 do manuscrito V19 ainda requer reprodução do painel microrregional.

## 1. Por que este registro existe

A ausência de uma trilha de proveniência clara para as tabelas do Artigo 2 gerou versões conflitantes do manuscrito e dúvidas sobre a quantidade de microrregiões, os grupos extremos e os intervalos de confiança. Este documento registra o que foi efetivamente recuperado no próprio trabalho, distingue análises que não podem ser confundidas e explicita o que ainda não está demonstrado.

A responsabilidade pela documentação insuficiente é reconhecida. A recuperação deve partir dos scripts, insumos, saídas e decisões que já foram produzidos no projeto, sem atribuir a terceiros uma etapa executada nesta colaboração.

## 2. Distinção essencial: existem dois produtos analíticos diferentes

### 2.1 Decomposição Horiuchi versionada nesta branch — 2008–2018

Na branch `reconstrucao-horiuchi-artigo2`, o arquivo `gerar_tabelas_artigo2_horiuchi.py` gera:

- **Tabela 2:** decomposição da mudança de esperança de vida ao nascer (e₀), por sexo, Brasil e cinco grandes regiões, entre 2008 e 2018;
- **Tabela 3:** decomposição da mudança de e†, com a mesma cobertura territorial, temporal e por sexo;
- tabela suplementar de causas externas masculinas.

A implementação é explícita no código: 50 passos de Horiuchi, Wilmoth e Pletcher (2008); taxas totais por idade provenientes da revisão 2024 do IBGE; participações por causa calculadas a partir dos óbitos do SIM; agregação das UFs em grandes regiões ponderada pela população; nAx apresentado separadamente na Tabela 2 de e₀.

Arquivos centrais:
- `gerar_tabelas_artigo2_horiuchi.py`
- `horiuchi_decomposition.py`
- `preparar_insumos_horiuchi.py`
- `README_HORIUCI_ARTIGO2.md`
- `SAIDA_HORIUCI_ARTIGO2/TABELA2_HORIUCI_E0.csv`
- `SAIDA_HORIUCI_ARTIGO2/TABELA3_HORIUCI_EDAGGER.csv`
- `SAIDA_HORIUCI_ARTIGO2/CONTRIBUICOES_HORIUCI_IDADE_CAUSA.csv`
- `SAIDA_HORIUCI_ARTIGO2/AUDITORIA_FECHAMENTO_HORIUCI.csv`
- `SAIDA_HORIUCI_ARTIGO2/MEDIDAS_ENDPOINTES_2008_2018.csv`

A rotina exige 27 UFs, dois sexos, dois anos (2008 e 2018) e 20 faixas etárias. Ela não seleciona microrregiões, não cria quintos territoriais e não faz bootstrap por UF para intervalos de confiança. Portanto, **esta implementação não é a origem da divergência 111/112 nem dos ICs por reamostragem citados na Tabela 2 do manuscrito V19**.

A auditoria numérica das correções do V18, registrada em `AUDITORIA_CORRECOES_V18_2008_2018.md`, confirma valores dessas tabelas regionais de 2008–2018. Essa confirmação não deve ser transferida para outra tabela ou outro manuscrito apenas porque ambos usam o rótulo “Artigo 2”.

### 2.2 Tabela 2 do manuscrito V19 — comparação microrregional 2010–2014 versus 2022–2024

Os arquivos V19 enviados em 12/12/2026 contêm outra análise:

- grupos extremos de microrregiões definidos pela e₀ corrigida em 2010–2014;
- os mesmos grupos acompanhados em 2022–2024;
- decomposição da diferença entre os grupos por idade e causa;
- intervalos de 95% descritos como provenientes de 2.000 reamostragens das unidades da Federação, mantendo os grupos fixos.

O texto recuperado declara esse procedimento, mas a documentação disponível nesta branch não contém, até esta auditoria, o script específico que seleciona os grupos extremos e gera os valores e intervalos dessa Tabela 2 V19. Assim, a descrição do manuscrito é evidência do método declarado, não prova suficiente da execução.

**Não usar os scripts e resultados Horiuchi 2008–2018 como se fossem o código final da Tabela 2 V19.** São produtos analíticos diferentes, com períodos, unidade territorial, estimandos e estrutura de saída distintos.

## 3. O que está documentado sobre 558, 557 e a exclusão 26019

O universo geográfico de referência informado para o painel brasileiro é de **558 microrregiões**.

Foi recuperado do notebook um registro segundo o qual, na análise temporária de vida `e1–80`, foram utilizadas:
- homens: **557 microrregiões**, com exclusão do código **26019** por problema na faixa etária de 80 anos ou mais;
- mulheres: **554 microrregiões**, com exclusões dos códigos **13002, 16001, 16002 e 26019**.

Essas contagens dizem respeito ao painel/estimando `e1–80` documentado no notebook. Elas **não demonstram automaticamente** que a mesma lista de exclusões foi aplicada à análise de e₀, à classificação por quintos ou à decomposição por causas do manuscrito V19.

A diferença de 558 para 557 pode alterar a cardinalidade de um quinto, mas não determina por si só a composição dos grupos. A regra de arredondamento, os empates, a ordenação e o tratamento de valores ausentes também importam.

### 3.1 Divergência editorial identificada nos arquivos V19

Os dois arquivos de manuscrito recuperados apresentam descrições diferentes:

| Arquivo | Grupo superior | Grupo inferior |
|---|---:|---:|
| `Artigo2 manuscrito v19.docx` | 112 | 112 |
| `Artigo2 manuscrito v19 (1).docx` | 111 | 112 |

O documento de resultados fechados recuperado anteriormente também informa 112 e 112. Isso constitui uma divergência documental real. Não é possível resolvê-la escolhendo a versão mais recente pelo nome do arquivo.

### 3.2 Conclusão provisória correta

- 558 é o universo geográfico de referência.
- 557 homens e 554 mulheres são contagens registradas para a análise `e1–80`.
- A aplicação dessas exclusões à análise de e₀ e à Tabela 2 V19 ainda não foi comprovada.
- 111/112 versus 112/112 permanece **não resolvido** até recuperar e executar o código específico de seleção dos grupos da Tabela 2 V19.

Não corrigir o manuscrito para 557/554, 111/112 ou 112/112 sem identificar o painel efetivamente usado naquela análise.

## 4. Evidência numérica recuperada — reprodução de e₁–₈₀

O registro de recuperação informa diferença máxima de aproximadamente **0,00005 ano** entre a reprodução da esperança temporária de vida e o arquivo original. Isso é compatível com proximidade numérica elevada, mas não constitui validação independente dos dados de origem nem prova a identidade do painel usado na Tabela 2 V19.

Também foi registrada diferença de **37 óbitos em 14 células**, entre totais gerais e totais classificados por causa, em aproximadamente 30,4 milhões de óbitos. Essa diferença é de contagem, não de arredondamento, e deve permanecer documentada como questão de fechamento da base. Não deve ser confundida com a auditoria SIM da análise Horiuchi 2008–2018.

## 5. Procedimento para resolver definitivamente 557/558 e a Tabela 2 V19

A resolução exige recuperar ou reconstruir, sem alterar os números por conveniência, estes artefatos da análise V19:

1. tabela de e₀ corrigida por microrregião, sexo e período usada para ordenar as áreas;
2. lista de códigos de microrregião elegíveis por sexo, com motivo explícito para cada exclusão;
3. regra exata de ordenação, desempate e tamanho dos quintos/grupos extremos;
4. listas congeladas dos grupos superior e inferior de 2010–2014;
5. script que calcula a decomposição por idade e causa para 2010–2014 e 2022–2024;
6. rotina de bootstrap por UF, incluindo número de réplicas, semente, esquema de sorteio, tratamento de UFs repetidas e definição do intervalo;
7. arquivos de saída não arredondados usados para compor a tabela publicada;
8. log de execução e hashes SHA-256 dos insumos, scripts e saídas.

### Testes mínimos de aceitação

- O universo inicial deve ser reconciliado com os 558 códigos oficiais.
- Para cada sexo, a lista elegível deve ser reproduzível e a exclusão de cada código deve ter justificativa verificável.
- A seleção dos grupos deve gerar exatamente as listas congeladas e contagens informadas no manuscrito.
- A soma dos grupos e a regra de tamanho devem ser explicitadas; não presumir que “quinto” significa sempre exatamente 20% quando N não é divisível por cinco.
- A mesma lista de microrregiões deve ser acompanhada nos dois períodos, conforme o método declarado.
- O bootstrap deve manter os grupos fixos se essa for a especificação efetivamente usada.
- Os intervalos devem ser reproduzidos a partir das réplicas, não digitados manualmente.
- A tabela gerada pelo script deve coincidir com os valores não arredondados arquivados; arredondamento só ocorre na apresentação.

## 6. O que não pode ser afirmado neste momento

Até que os artefatos da seção 5 sejam recuperados, não afirmar que:
- a Tabela 2 V19 foi gerada por `gerar_tabelas_artigo2_horiuchi.py`;
- a exclusão 26019 explica definitivamente 111 versus 112;
- os 2.000 sorteios e seus intervalos foram reproduzidos nesta auditoria;
- a proximidade de 0,00005 ano valida independentemente os dados;
- a diferença de 37 óbitos é arredondamento;
- os resultados exploratórios do notebook são idênticos aos números publicados na Tabela 2 V19.

## 7. Referências internas e arquivos de apoio

- `README_HORIUCI_ARTIGO2.md` — especificação e critérios de aceitação da decomposição Horiuchi 2008–2018.
- `STATUS_RECONSTRUCAO_ARTIGO2_2026-12-11.md` — estado e resultados do pipeline Horiuchi 2008–2018.
- `AUDITORIA_CORRECOES_V18_2008_2018.md` — auditoria das correções numéricas do manuscrito V18 nesse escopo.
- `docs/METODOLOGIA_BUSCA_REVERSA_ARTIGO2.md` — protocolo geral de busca reversa e qualificação das evidências.

## 8. Decisão de rastreabilidade

A documentação das Tabelas 2 e 3 Horiuchi 2008–2018 está versionada e vinculada a scripts, insumos e saídas nesta branch. A Tabela 2 V19 (2010–2014 versus 2022–2024), por sua vez, permanece com rastreabilidade incompleta: a metodologia está descrita no manuscrito, mas o código final de seleção, decomposição e bootstrap ainda não foi identificado e ligado aos resultados publicados.

Este registro impede a mistura dos dois produtos e estabelece os artefatos objetivos necessários para fechar a pendência. Não altera tabelas, figuras, manuscrito ou branch principal.
