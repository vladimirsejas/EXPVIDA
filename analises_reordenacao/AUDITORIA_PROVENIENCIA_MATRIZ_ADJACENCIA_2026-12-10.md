# Auditoria da proveniência da matriz de adjacência — EXPVIDA

**Data:** 10/12/2026  
**Arquivo auditado:** `MICRORREGIOES_VIZINHAS.csv`  
**SHA do blob:** `aa3fe5fae9ae8a00b3708c8e97b1c02840096469`

## O que foi confirmado

- 1.556 linhas de arestas.
- 1.556 arestas não direcionadas únicas após normalizar a ordem dos pares.
- Nenhuma aresta duplicada e nenhum autoenlace.
- 555 códigos distintos de microrregião na lista de arestas.
- Os 555 códigos formam um único componente conectado.
- O arquivo `MICRORREGIOES_CENTROIDES.csv` contém 558 códigos.
- Três códigos dos centroides não aparecem na lista de arestas: 26019, 33013 e 35054.
- O código 26019 não é estável nos seis períodos para nenhum dos dois sexos e, portanto, não pertence ao painel fixo.
- Os códigos 33013 e 35054 são estáveis nos seis períodos para ambos os sexos, mas não possuem arestas no arquivo; foram mantidos como unidades isoladas (singleton blocks) na construção das partições.

## O que a documentação permite afirmar sobre a origem

O cabeçalho de documentação de `validacao_tau.py` afirma que `MICRORREGIOES_VIZINHAS.csv` e `MICRORREGIOES_CENTROIDES.csv` foram feitos a partir do mapa dos municípios e da tabela CADMUN.

A árvore versionada não contém, entretanto, o arquivo cartográfico municipal original nem um script identificável que gere esses dois arquivos. Também não foi possível recuperar:

- URL ou instituição provedora do mapa municipal;
- edição/ano ou versão da malha cartográfica;
- sistema de referência de coordenadas (CRS);
- procedimento de dissolução dos municípios em microrregiões;
- regra de contiguidade usada para definir vizinhos (por exemplo, contato de borda ou contato de vértice);
- tratamento de ilhas, fronteiras costeiras, polígonos inválidos ou pequenas lacunas;
- script e parâmetros que produziram a lista de arestas.

O histórico do GitHub mostra que o arquivo de adjacência já estava versionado no commit de 25/11/2026 (`4392075a75bc48c841e4b12fbadd077b97b6acb1`), mas esse commit não fornece a proveniência cartográfica necessária.

## Conclusão para o manuscrito

A matriz pode ser usada como um grafo fornecido e estruturalmente consistente, e os resultados do bootstrap são reproduzíveis condicionalmente a essa lista de arestas. Não é correto, com a documentação atualmente versionada, atribuir uma fonte cartográfica específica, um ano/versão de malha ou uma regra rook/queen.

O manuscrito deve declarar essa limitação de rastreabilidade. Para uma reprodução independente desde a geometria original, ainda é necessário recuperar o mapa municipal utilizado e o procedimento que gerou a matriz.
