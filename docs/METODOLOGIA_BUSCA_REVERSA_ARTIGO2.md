# Metodologia de busca reversa e reconstrução do Artigo 2

**Projeto:** EXPVIDA  
**Objeto:** reconstrução documental e computacional do Artigo 2 (manuscrito associado à investigação de mortalidade e esperança de vida).  
**Status deste registro:** documentação metodológica de recuperação. Não substitui a validação integral dos dados, das tabelas ou do manuscrito final.  
**Branch de documentação:** `documentacao-busca-reversa-artigo2`

---

## 1. Finalidade e princípio da investigação

Este documento registra como retomar a investigação que ficou conhecida no projeto como **busca reversa do Artigo 2**.

A estratégia não começou pela tentativa de localizar uma base perfeita e executar um roteiro conhecido. Começou pelos produtos observáveis do estudo — números, tabelas, gráficos, descrições metodológicas e arquivos do manuscrito — e percorreu o caminho de volta para identificar quais dados, transformações e operações poderiam ter produzido aqueles resultados.

O princípio operacional é:

> partir de um resultado documentado, formular a operação matemática que poderia gerá-lo, identificar os insumos necessários, localizar os arquivos candidatos e testar a reconstrução com rastreabilidade.

A busca reversa é uma estratégia de auditoria e reconstrução. **Uma coincidência numérica não prova, sozinha, que a cadeia original foi recuperada.** Cada correspondência precisa ser classificada como reproduzida, compatível, inconclusiva ou refutada.

## 2. O que esta investigação procura responder

1. Quais números do manuscrito podem ser reproduzidos a partir dos arquivos disponíveis?
2. Quais bases e versões populacionais foram utilizadas ou podem explicar as diferenças observadas?
3. Quais transformações são necessárias entre os dados brutos e os indicadores publicados?
4. Quais escolhas metodológicas alteram os resultados — por exemplo, referência populacional, período, faixa etária, classificação de causas e tratamento de causas mal definidas?
5. Quais resultados são efetivamente reproduzíveis e quais dependem de arquivos, rotinas ou decisões que ainda não foram recuperados?
6. Existem comparações externas ou valores atribuídos a terceiros sem documentação primária verificável? Se sim, devem ser isolados e não podem servir como validação.

## 3. Sequência de trabalho que deve ser preservada

### Etapa A — Inventariar os produtos finais e intermediários

Reunir, sem sobrescrever os originais:

- manuscrito principal e versões anteriores;
- material suplementar;
- tabelas em formatos editáveis;
- gráficos;
- scripts de geração;
- scripts de teste;
- arquivos de dados e dicionários;
- logs de execução;
- inventários de arquivos e tamanhos;
- registros de decisões metodológicas.

Registrar para cada item: caminho, tamanho, data disponível, hash SHA-256, origem, versão/branch e papel na análise. Não tratar um inventário de caminhos como se fosse uma base analítica.

### Etapa B — Extrair os resultados que precisam ser explicados

Para cada tabela, gráfico ou afirmação quantitativa, criar uma ficha com:

- identificador do resultado;
- valor publicado e unidade;
- população (sexo, idade, território);
- período;
- indicador e definição operacional;
- fonte citada no manuscrito;
- arquivo que contém o resultado;
- precisão/ arredondamento;
- informação necessária para reproduzi-lo.

Não misturar resultados de artigos ou manuscritos diferentes. O objeto aqui é o **Artigo 2**, não o manuscrito H10 nem outros produtos do EXPVIDA.

### Etapa C — Percorrer a conta no sentido inverso

Para cada resultado:

1. Escrever a definição matemática do indicador.
2. Identificar as variáveis que entram na fórmula.
3. Determinar o nível de agregação necessário (Brasil, UF, município, microrregião, sexo, idade e período).
4. Identificar denominadores e exposições populacionais.
5. Determinar se o resultado exige taxas específicas, tábuas de vida, padronização, decomposição ou outra transformação.
6. Registrar quais dados seriam suficientes para calcular o resultado.
7. Procurar esses dados nos arquivos existentes, sem presumir que um arquivo de nome semelhante seja a fonte correta.
8. Recalcular em script independente sempre que possível.
9. Comparar o valor recalculado com o valor publicado, considerando arredondamento e tolerância definidos previamente.

A direção inversa gera **hipóteses de reconstrução**. A confirmação exige evidência documental e computacional.

### Etapa D — Localizar e qualificar os insumos

Para cada arquivo candidato, registrar:

- nome e caminho exatos;
- formato e codificação;
- colunas e tipos;
- unidade de observação;
- cobertura temporal e territorial;
- sexo e grupos etários disponíveis;
- fonte institucional;
- versão da fonte;
- regras de limpeza e exclusão;
- duplicidades e ausências;
- totalizações de controle;
- hash do arquivo.

Classificar cada arquivo como:
- **fonte primária identificada**;
- **arquivo derivado com linhagem conhecida**;
- **candidato ainda não confirmado**;
- **arquivo auxiliar/inventário**;
- **material descartado**.

Não promover um candidato a fonte confirmada apenas porque produz um número parecido.

### Etapa E — Reconstruir a cadeia computacional

A cadeia deve ser representada explicitamente, com entradas, saídas e transformações. A hipótese geral a ser testada para indicadores de mortalidade é:

`dados de óbitos + população exposta → taxas específicas → indicador/tábua de vida → decomposição ou comparação → tabela/gráfico do manuscrito`

Essa expressão é um mapa de investigação, não uma afirmação de que todos os resultados do Artigo 2 foram produzidos exatamente dessa maneira. A cadeia concreta deve ser confirmada para cada tabela.

Para cada transformação, registrar:
- script e função;
- parâmetros;
- versão das bibliotecas;
- arquivo de entrada;
- arquivo de saída;
- comando de execução;
- controles de consistência;
- log e resultado.

### Etapa F — Comparar versões e especificações

Quando houver versões diferentes de insumos ou decisões metodológicas, executar comparações controladas. Alterar uma dimensão por vez, sempre que possível, por exemplo:

- versão da população de referência;
- período de observação;
- faixa etária e limite superior;
- classificação e agrupamento de causas;
- tratamento de causas mal definidas;
- redistribuições;
- denominadores e regras de exposição;
- arredondamento.

Registrar o efeito de cada alteração sobre o resultado, sem escolher a especificação apenas porque ela aproxima o número publicado.

## 4. Evidências recuperadas até esta documentação

Os registros disponíveis na investigação anterior apontam para os seguintes elementos. Eles são pistas documentais; a presença de um nome em um inventário não comprova, por si só, conteúdo, origem ou uso efetivo.

### 4.1 Arquivos e registros citados

- `C:\EXPVIDA\BUSCA_REVERSA_ARTIGO2.txt` — arquivo de registro da busca reversa citado nos materiais da investigação. O arquivo não foi localizado na árvore das branches do GitHub verificadas nesta etapa.
- `inventario_artigo2.csv` — inventário de caminhos/tamanhos referido na investigação. Não deve ser tratado como base analítica.
- `artigo2_rebep_final.docx` — manuscrito citado nos registros.
- `artigo2_suplementar.docx` — suplemento citado nos registros.
- `montar_artigo2.py` — script de montagem/geração encontrado no repositório.
- `grafico1_artigo2.png` e `grafico2_artigo2.png` — arquivos gráficos encontrados em branches consultadas.
- `test_artigo2_numeros.py` — script de teste encontrado em branches consultadas; sua presença não comprova que todos os testes foram executados nem que os dados de entrada estão disponíveis.

### 4.2 Localização no GitHub verificada

Repositório: `vladimirsejas/EXPVIDA`.

Na consulta à árvore recursiva de `main`, foram encontrados:
- `montar_artigo2.py`;
- `grafico1_artigo2.png`;
- `grafico2_artigo2.png`.

Nas branches `artigo-mortalidade-2000-2025`, `auditoria-cientifica-chatgpt-20261209` e `revisao-artigo-v0.4-2026-12`, também foram encontrados esses elementos e `test_artigo2_numeros.py`.

O arquivo `BUSCA_REVERSA_ARTIGO2.txt` não apareceu na árvore de `main` nem nas branches consultadas. Portanto, **não afirmar que o log original está versionado no GitHub**. O caminho local foi recuperado de registros da investigação, mas sua disponibilidade atual no computador precisa ser confirmada.

### 4.3 Comparação de tábuas/versões populacionais registrada

Um registro anterior apresentou a seguinte comparação para homens no Brasil:

| Indicador | Original, IBGE 2013 | Revisado, IBGE 2024 |
|---|---:|---:|
| e₀ em 2008 | 69,46 | 70,22 |
| e₀ em 2018 | 72,74 | 72,45 |
| Ganho no período | 3,28 | 2,23 |

Esses valores são transcritos como resultado registrado na investigação anterior. Antes de utilizá-los no manuscrito, é obrigatório recuperar as tabelas/arquivos que os originaram, identificar a publicação e a versão exatas do IBGE e reproduzir os cálculos. Não tratar esta tabela isolada como comprovação independente.

Também foi registrada uma diferença entre o comportamento de e₀ e e†: a proximidade observada para a esperança de vida não se repetia da mesma forma na dispersão da idade à morte. A afirmação precisa ser reconferida nas saídas originais antes de ser usada como conclusão.

## 5. Integridade, proveniência e exclusão de material não verificável

A investigação anterior identificou material atribuído a Calazans cuja procedência não foi demonstrada pelos arquivos disponíveis. A regra para esta documentação é inequívoca:

- não usar valores atribuídos a Calazans como dados, resultados, benchmark ou validação;
- não reconstruir valores ausentes por aproximação;
- não apresentar teste sintético como reprodução de resultado empírico;
- preservar avisos históricos de invalidação para explicar por que determinado material foi descartado;
- manter separado o que foi observado, o que foi recalculado e o que é hipótese.

A retirada de uma referência não prova automaticamente que todas as tabelas e conclusões estejam livres de dependência dela. Cada número do manuscrito deve ser rastreado até sua fonte e rotina.

## 6. Critérios de classificação dos resultados

Use uma das seguintes categorias para cada resultado auditado:

| Estado | Significado | Evidência mínima |
|---|---|---|
| Reproduzido | O resultado foi recalculado a partir de insumos identificados e bate dentro da tolerância definida. | Dados, script, parâmetros, log e comparação. |
| Compatível | A reconstrução é plausível, mas falta evidência para afirmar que foi a cadeia original. | Insumos candidatos e correspondência numérica, com lacunas explicitadas. |
| Inconclusivo | Não há dados ou documentação suficientes para testar. | Registro do que falta e tentativas realizadas. |
| Refutado | A reconstrução ou afirmação não se sustenta nos dados/documentos verificados. | Teste reproduzível que demonstra a divergência. |
| Descartado por proveniência | O material não possui origem verificável e não pode sustentar afirmações científicas. | Registro da ausência de fonte/linhagem e decisão de exclusão. |

## 7. Estrutura recomendada para registrar cada reconstrução

Criar uma ficha por tabela/figura:

```text
ID do resultado:
Arquivo e página/tabela/figura:
Valor publicado:
Definição do indicador:
População / sexo / idade / território:
Período:
Fonte declarada:
Arquivo(s) candidato(s):
Colunas utilizadas:
Transformações necessárias:
Fórmula e parâmetros:
Script de reconstrução:
Comando executado:
Resultado recalculado:
Diferença absoluta e relativa:
Tolerância definida:
Controles de consistência:
Classificação:
Pendências:
Responsável/data:
```

## 8. Como repetir a busca reversa no VS Code

1. Abrir a pasta local do projeto EXPVIDA no VS Code.
2. Confirmar a branch e o estado do Git antes de qualquer alteração:
   `git status --short --branch`
3. Localizar os registros e arquivos sem sobrescrevê-los:
   `Get-ChildItem -Path . -Recurse -File | Where-Object { $_.Name -match 'BUSCA_REVERSA|inventario_artigo2|artigo2' } | Select-Object FullName,Length,LastWriteTime`
4. Confirmar a existência do log original:
   `Test-Path .\BUSCA_REVERSA_ARTIGO2.txt`
5. Gerar hashes dos insumos recuperados:
   `Get-FileHash .\caminho\arquivo.csv -Algorithm SHA256`
6. Copiar os arquivos originais para uma pasta de evidências sem modificá-los.
7. Trabalhar em scripts de reconstrução separados dos scripts de geração do manuscrito.
8. Registrar comandos, versões e saídas em logs.
9. Comparar os resultados com as tabelas do manuscrito e preencher as fichas da seção 7.
10. Fazer commit da documentação e dos scripts reproduzíveis. Não incluir bases grandes, dados sensíveis ou arquivos de terceiros sem verificar licença, tamanho e política de versionamento.

### Comandos Git para obter esta documentação

Depois que a branch estiver disponível no remoto:

```powershell
git fetch origin
git switch documentacao-busca-reversa-artigo2
git pull --ff-only origin documentacao-busca-reversa-artigo2
```

## 9. Pendências obrigatórias antes de declarar a reconstrução concluída

- [ ] Confirmar se `C:\EXPVIDA\BUSCA_REVERSA_ARTIGO2.txt` ainda existe e preservar uma cópia íntegra.
- [ ] Recuperar o conteúdo completo do log, não apenas trechos ou inventários.
- [ ] Recuperar o `inventario_artigo2.csv` e conferir os caminhos apontados.
- [ ] Localizar e inspecionar o manuscrito principal e o suplemento exatos.
- [ ] Inspecionar integralmente `montar_artigo2.py` e `test_artigo2_numeros.py`.
- [ ] Identificar os arquivos de dados efetivamente utilizados em cada tabela.
- [ ] Reproduzir cada resultado numérico relevante em ambiente limpo.
- [ ] Documentar diferenças entre versões de dados e especificações.
- [ ] Fazer busca explícita por qualquer dependência remanescente de material sem proveniência, inclusive valores, tabelas, referências e conclusões.
- [ ] Distinguir no manuscrito resultados próprios, resultados reproduzidos da literatura e comparações apenas contextuais.
- [ ] Atualizar esta documentação com comandos, hashes, logs e resultados reais da reprodução.

## 10. Limites deste documento

Este arquivo registra o método de trabalho, as pistas que foram recuperadas e o estado da evidência disponível na elaboração. Não afirma que o Artigo 2 foi integralmente reproduzido. Não substitui os dados brutos, o log original, os scripts executados nem os arquivos finais.

A regra de encerramento é simples: **nenhum resultado entra como validado sem linhagem identificável e reprodução verificável.**

---

**Registro de manutenção:** atualizar este documento sempre que uma nova tabela for reconstruída, um arquivo-fonte for confirmado, uma hipótese for refutada ou uma pendência for encerrada. Preservar versões anteriores por commits; não apagar o histórico das decisões.


## 11. Auditoria específica das Tabelas 2 e 3 e do painel 557/558

A auditoria específica foi registrada em [`AUDITORIA_RASTREABILIDADE_TABELAS_2_3_E_PAINEL_557_558.md`](AUDITORIA_RASTREABILIDADE_TABELAS_2_3_E_PAINEL_557_558.md). Ela separa a decomposição Horiuchi regional de 2008–2018 (com scripts, insumos e saídas versionados) da Tabela 2 do manuscrito V19 (comparação microrregional 2010–2014 versus 2022–2024), cujo código final de seleção dos grupos e bootstrap ainda precisa ser ligado aos resultados publicados. Também registra as contagens recuperadas de 558, 557 homens e 554 mulheres para o painel `e1–80`, sem presumir que as exclusões sejam idênticas na análise de e₀ do V19.
