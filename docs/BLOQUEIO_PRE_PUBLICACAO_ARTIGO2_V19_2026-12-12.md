# Bloqueio pré-publicação — Artigo 2 V19 (auditoria de 12/12/2026)

**Status editorial:** NÃO LIBERAR a versão V19 para publicação como artigo com resultados integralmente reproduzidos até que os bloqueios abaixo sejam resolvidos.  
**Repositório:** `vladimirsejas/EXPVIDA`  
**Branch:** `documentacao-busca-reversa-artigo2`

## 1. Documentos primários comparados

Foram lidos integralmente os documentos de trabalho disponíveis na conversa:

- `Artigo2 manuscrito v19.docx` (454.331 bytes);
- `Artigo2 manuscrito v19 (1).docx` (678.824 bytes);
- `Artigo2 resultados fechados.docx` (12.528 bytes).

## 2. Divergência objetiva de tamanho dos grupos

| Fonte | Grupo de maior e₀ | Grupo de menor e₀ |
|---|---:|---:|
| Manuscrito V19 | 112 | 112 |
| Manuscrito V19 (1) | 111 | 112 |
| Resultados fechados | 112 | 112 |

A versão V19 (1) também usa 111 em trecho dos resultados e na descrição metodológica. Logo, a inconsistência não está limitada ao título da tabela: ela aparece na definição dos grupos e nos denominadores de contagens do texto.

O universo oficial referido no artigo é 558 microrregiões. Um quinto de 558 é 111,6; isso não resolve o caso, pois o procedimento de seleção deve especificar como distribui os restos, como trata empates e como trata valores ausentes. Não se pode decidir entre 111/112 e 112/112 apenas por aritmética editorial.

## 3. O que os arquivos auxiliares permitem afirmar — e o que não permitem

O arquivo versionado `ENTREGA_H10/TABELAS_FIGURAS/T_A2_e0_80_versus_e1_80.csv` documenta uma comparação de e₀–₈₀ versus e₁–₈₀ para os resultados H10. Ele não é a tabela de seleção dos grupos extremos do V19.

O arquivo `ENTREGA_H10/TABELAS_FIGURAS/T_A8_reconciliacao_558_586.csv` documenta a reconciliação entre 558 microrregiões do painel e 586 códigos/agrupamentos municipais, incluindo códigos municipais ignorados. Ele não contém a lista final de grupos extremos V19.

A evidência recuperada de 557 homens e 554 mulheres refere-se à análise temporária e₁–₈₀ e às exclusões registradas para essa análise. Não se pode transferir essas contagens automaticamente para a ordenação por e₀ corrigida do V19.

## 4. Pendência computacional crítica da Tabela 2 V19

O manuscrito declara decomposição Horiuchi dos dois grupos fixos, acompanhados em 2010–2014 e 2022–2024, e IC95% por 2.000 reamostragens das UFs com grupos fixos.

Na árvore do repositório `main` e nas branches de reconstrução/documentação consultadas, foram encontrados scripts e resultados Horiuchi para o estudo regional 2008–2018 e scripts de outros projetos analíticos H10. Não foi identificado um script específico que:
1. construa e congele os grupos de e₀ corrigida de 2010–2014 do V19;
2. produza os valores pontuais da Tabela 2 V19;
3. execute as 2.000 reamostragens de UF para esses mesmos grupos e calcule os ICs publicados.

A busca na árvore GitHub não demonstra que o código inexista no computador do autor; demonstra que ele não foi identificado e vinculado à tabela nas branches verificadas. Portanto, os valores da Tabela 2 V19 e seus intervalos permanecem **não reproduzidos nesta auditoria**.

## 5. Decisão para publicação

### Não fazer
- Não trocar 111 por 112 ou 112 por 111 sem executar a seleção original.
- Não reaproveitar o pipeline Horiuchi regional 2008–2018 para alegar reprodução da Tabela 2 V19.
- Não declarar que os ICs de 2.000 réplicas foram auditados sem localizar as réplicas, sorteios, semente e rotina.
- Não usar a análise e₁–₈₀ como prova automática da seleção feita com e₀.

### Condição mínima para liberar a Tabela 2 V19
Localizar e executar a rotina original com os dados exatos de e₀ corrigida e os insumos por causa; salvar as listas de IDs dos grupos, a tabela pontual não arredondada, as 2.000 réplicas, os sorteios de UF, a semente e o arquivo final de ICs. A saída deve reproduzir as contagens, os valores e os intervalos publicados.

Se essa cadeia não estiver disponível antes da submissão, a decisão cientificamente segura é retirar a Tabela 2 V19 e as afirmações que dependem dela, ou adiar a submissão. Não substituir números por estimativas inventadas.

## 6. Outras correções editoriais identificadas na leitura

- A nota de referência a Schmertmann e Gonzaga (2018) contém no corpo do texto a observação editorial “não lido na íntegra”. Essa anotação deve ser removida do manuscrito final somente depois de a referência ser efetivamente conferida pela autoria; não é uma nota publicável.
- A seção “Disponibilidade de dados” diz que códigos e tabelas intermediárias “serão depositados” e omite o endereço. Se a revista exigir disponibilidade no ato da submissão, a declaração precisa corresponder a um repositório efetivamente publicado e acessível; não declarar depósito já realizado sem URL/commit público.
- O manuscrito apresenta conclusões sobre os grupos extremos como resultado. Enquanto a seleção e o bootstrap não forem reproduzidos, essas conclusões precisam ser suspensas junto com a tabela.

## 7. Histórico e escopo

Este bloqueio complementa `docs/AUDITORIA_RASTREABILIDADE_TABELAS_2_3_E_PAINEL_557_558.md`. Ele não altera o manuscrito, não altera os dados, não muda resultados e não toca a branch `main`. Seu propósito é impedir que uma análise de outro período/unidade territorial seja apresentada como validação da Tabela 2 V19.
