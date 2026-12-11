# Reconstrução independente das Tabelas 2 e 3 — Artigo 2 / REBEP

Esta branch contém uma implementação nova e independente. Ela não lê valores
arredondados do DOCX, não usa arquivos ou resultados atribuídos ao estudo
externo descartado e não reutiliza antigos arquivos de contribuição.

## Componentes criados

- horiuchi_decomposition.py: integração numérica das contribuições de cada taxa
  específica por idade e causa pelo método de mudança contínua de Horiuchi,
  Wilmoth e Pletcher (2008).
- life_table_measures.py: cálculo de e0 e e-dagger a partir de 18 faixas etárias:
  0, 1–4, 5–9, ..., 85–89 e 90+.
- extrair_sim_causas_horiuchi.py: baixa novamente os microdados SIM de 2008 e
  2018 e grava apenas contagens agregadas por UF, sexo, idade e causa.
  Redistribui sexo/idade ignorados dentro de cada UF-ano a partir da estrutura
  dos registros completos.
- gerar_tabelas_artigo2_horiuchi.py: calcula taxas específicas por causa,
  executa 50 passos de Horiuchi e grava a Tabela 2 (e0), a Tabela 3 (causas
  externas masculinas), uma decomposição suplementar de e-dagger, a
  decomposição por idade e causa, medidas de endpoint e relatório de fechamento.
- inspecionar_ibge_2024.py: baixa e inspeciona as planilhas oficiais de
  população por idade simples e tábuas de mortalidade da revisão 2024. O
  relatório de inspeção é necessário para mapear as colunas reais sem
  presumir a estrutura dos arquivos.

## Especificação matemática

Para cada sexo, região e ano, a taxa por causa c e idade a é construída como:

mx(c,a) = mx_IBGE(a) * D_SIM(c,a) / D_SIM(total,a)

A taxa total regional do IBGE é agregada a partir das UFs por ponderação pela
população da mesma revisão e ano. As contribuições são calculadas sobre o vetor
completo de taxas causa × idade, usando o caminho linear entre 2008 e 2018:

X(t) = X_2008 + t * (X_2018 - X_2008)

c_i = (x_i,2018 - x_i,2008) * integral_0^1 [partial f(X(t))/partial x_i] dt

A integral é aproximada em 50 passos, com diferenças finitas centradas no
ponto médio de cada passo. A soma das contribuições é comparada com a mudança
direta da medida; o script grava o erro de fechamento sem o ocultar.

## Definição operacional de e-dagger

A implementação calcula e† = integral d(a)e(a) da. Para tornar explícita a
interpolação entre faixas quinquenais, interpreta cada nMx como força de
mortalidade constante dentro da faixa e usa uma cauda exponencial no grupo
aberto 90+. A integral é resolvida analiticamente por faixa. Essa é uma
convenção computacional explícita; antes de declarar reprodução final do
manuscrito, os valores de e0 nos endpoints precisam ser comparados com as
tábuas oficiais do IBGE e a convenção de e† precisa ser conferida com a
especificação integral que será adotada no artigo.

## Bases esperadas

Depois da inspeção das planilhas IBGE, o arquivo normalizado
IBGE2024_TAXAS_POPULACAO_2008_2018.csv deverá conter:

uf;sexo;idade_inicio;ano;mx;pop

O extrator SIM gera SIM_CAUSAS_2008_2018.csv com:

uf;ano;sexo;idade_inicio;causa;obitos

Grupos de causa: infecciosas/gravidez; perinatais; circulatórias; digestivas;
endócrinas; agressões; transporte; demais externas; neoplasias malignas;
respiratórias; mal definidas; outras.

## Execução prevista

1. python inspecionar_ibge_2024.py
2. Mapear o layout efetivo das duas planilhas e gerar
   IBGE2024_TAXAS_POPULACAO_2008_2018.csv.
3. python extrair_sim_causas_horiuchi.py
4. python -m pytest -q
5. python gerar_tabelas_artigo2_horiuchi.py

Os arquivos finais são gravados em SAIDA_HORIUCI_ARTIGO2/:
- TABELA2_HORIUCI.md e TABELA2_HORIUCI_E0.csv;\n- tab2.md (cópia no nome esperado por montar_artigo2.py);
- TABELA3_HORIUCI.md e TABELA3_HORIUCI_EXTERNAS_HOMENS_E0.csv;
- TABELA_SUPLEMENTAR_EDAGGER_HORIUCI.md e .csv;
- CONTRIBUICOES_HORIUCI_IDADE_CAUSA.csv;
- AUDITORIA_FECHAMENTO_HORIUCI.csv;
- MEDIDAS_ENDPOINTES_2008_2018.csv.

## Critério de aceitação

- Todas as células de taxas e contagens precisam estar presentes e válidas.
- A soma das participações das causas por idade deve ser 1, salvo erro de
  arredondamento numérico.
- Nenhuma faixa etária sem óbitos será preenchida por uma participação
  inventada; o script interrompe e aponta a célula.
- O erro absoluto de fechamento de cada decomposição deve ser inferior a
  0,0001 ano.
- O e0 de cada endpoint deve ser confrontado com o indicador correspondente
  da tábua oficial antes de certificar a tabela.
- A decomposição de e† deve ser validada em teste independente da fórmula e
  da convenção de interpolação adotada.

Os testes unitários verificam a matemática do integrador, a propriedade de
fechamento em funções conhecidas, a definição operacional de e†, o mapeamento
etário do SIM, a conservação dos totais após redistribuição e a agregação
regional ponderada. Eles não substituem a execução com os microdados reais.
