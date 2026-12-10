## Correções da auditoria científica — Mosaico SUS

Implementa os seis pontos da auditoria científica mais recente. Nenhuma fórmula demográfica foi alterada (`_tabua_referencia`, `decompor`, `decompor_por_causa` e a simulação de Poisson estão intactos). Com as opções padrão, todos os resultados de períodos completos são idênticos aos de antes.

Branch: `correcoes-auditoria`, a partir de `origin/main` (`fd8797e`, versão 0.10.2).

### Validação

- Suíte offline: **136 testes passando** (eram 89; 47 novos). A suíte foi rodada em cada um dos 6 commits e passou em todos.
- Teste com rede (`-m rede`, baixa o SIM/POPSVS reais do DATASUS): **passou**. Acre 2015-2019 continua reproduzindo o e0 publicado pelo EXPVIDA (72,1677).
- A validação offline contra o EXPVIDA (27 UFs + Brasil, 6 períodos, 2 sexos, 2.016 comparações) continua passando.

### Commits

| Commit | Tema |
|---|---|
| `afcf171` | Valida a entrada da tábua de vida (NaN, infinito, negativos) — problema 3 |
| `d90543f` | Rejeita anos repetidos na lista de anos — problema 2 |
| `cd33e3e` | Calcula só períodos completos; opção explícita para os incompletos — problema 1 |
| `ecf59fe` | Permite configurar o número de simulações de Poisson — problema 6 |
| `87df5cd` | Expõe os registros descartados nos metadados — problema 4 |
| `9627fea` | Documenta os limites metodológicos e as novas opções — problema 5 |

### Problema 1 — períodos incompletos
- **Antes:** `_periodos_disponiveis` usava `any(a in anos for a in lista)`. Bastava um ano para o período aparecer com o nome completo. Isso aconteceu de fato: `artigos/recuperacao-e0/mosaico_br_2019.csv` traz `periodo = 2015-2019` com dados só de 2019.
- **Agora:** o período só é calculado quando todos os seus anos estão presentes. Os descartados geram `UserWarning` com os anos faltantes.
- **Compatibilidade:** a opção explícita `periodos_incompletos="incluir"` (em `agregar`, `expectativa_de_vida` e `procedencia`) ou `--incluir-periodos-incompletos` reproduz o comportamento anterior com os mesmos números.
- **Novas colunas:** linhas com dados anuais ganham `anos_periodo` (anos realmente somados) e `periodo_completo`. Dados sem ano (`periodo_total`) não mudam.
- **CLI:** quando não há resultado, a mensagem sugere a opção.

### Problema 2 — anos duplicados
**Decisão: rejeição explícita.** `anos=[2015, 2015]` levanta `ValueError` antes de qualquer download, tanto em `expectativa_de_vida` quanto em `procedencia`. Normalizar em silêncio esconderia um erro do usuário na lista de anos.

### Problema 3 — validação da tábua de vida
`tabua_de_vida` levanta `ValueError` com o nome do vetor e a faixa (por exemplo `obitos[5] = -1: óbitos não podem ser negativos`) nestes casos:
- NaN;
- infinito;
- valor não numérico (inclusive `bool`);
- óbitos negativos;
- população negativa.

**População zero continua devolvendo `None`.** Esse comportamento já estava documentado e testado, e `agregar()` depende dele para marcar áreas pequenas como não calculáveis.

### Problema 4 — registros descartados
`contar_obitos` já contava os registros descartados, mas `expectativa_de_vida` jogava esses contadores fora (`cont_ano, _ = ...`).
- **API:** `retornar_metadados=True` devolve `(linhas, metadados)`. O padrão continua devolvendo só as linhas.
- **Conteúdo de `metadados["registros_descartados"]`,** no total e por arquivo:
  - `lidos`;
  - descartados por `sexo`, `idade` e `municipio`;
  - `municipio_fora_das_ufs`, um contador novo para óbitos com município válido, mas fora das UFs pedidas no CADMUN;
  - `descartados`, a soma dos motivos.
- **Outros campos:** `metadados` também traz os períodos incompletos, `simulacoes` e `semente`.
- **CLI:** `--metadados arquivo.json`.
- **Cálculos:** não mudam. Há um teste que garante que as linhas são iguais com e sem metadados.

### Problema 5 — documentação metodológica
O README, `paper/paper.md`, as docstrings (`incerteza.py`, `arriaga_causas.py`) e `procedencia()["intervalos"]` agora dizem explicitamente que:
- os intervalos são **condicionais à população observada**;
- os **denominadores ficam fixos** (só os óbitos são sorteados), então os intervalos não incluem o erro populacional, a cobertura nem o sub-registro;
- a decomposição por causa é **descritiva**, **não corresponde** à decomposição clássica de Arriaga por causa e **não deve receber interpretação causal**;
- o mesmo aviso vale para `ganho_e0` da causa eliminada.

### Problema 6 — número de simulações
- **Onde:** `simulacoes=` em `agregar`, `expectativa_de_vida` e `procedencia`, e `--simulacoes` na CLI.
- **Validação:** inteiro com mínimo de 20, porque com menos `intervalo_95` devolve NaN.
- **Padrão:** continua 200, com a mesma semente e resultados idênticos.
- **Efeito:** mudar o número altera só os limites dos intervalos, nunca os indicadores pontuais.

### Arquivos alterados
- **Código:**
  - `src/mosaico_sus/tabua.py`
  - `src/mosaico_sus/territorio.py`
  - `src/mosaico_sus/expectativa.py`
  - `src/mosaico_sus/__main__.py`
  - `src/mosaico_sus/incerteza.py` (só docstring)
  - `src/mosaico_sus/arriaga_causas.py` (só docstring)
- **Testes novos:**
  - `test_validacao_entrada_tabua.py`
  - `test_anos_repetidos.py`
  - `test_periodos_completos.py`
  - `test_simulacoes_configuraveis.py`
  - `test_registros_descartados.py`
- **Testes existentes ajustados:** `test_territorio.py`, `test_ambos_sexos.py`, `test_causas.py`, `test_causa_quatro_caracteres.py` e `test_cobertura.py`. Eles usam dados de 1 ou 2 anos para testar *outros* recursos. Agora pedem `periodos_incompletos="incluir"` explicitamente; **nenhuma asserção mudou**.
- **Documentação:**
  - `README.md`
  - `CHANGELOG.md`
  - `paper/paper.md`
  - `artigos/recuperacao-e0/README.md` (nota sobre o rótulo de período dos CSVs; os CSVs não foram alterados)

### Impactos de compatibilidade
1. **Mudança de comportamento padrão (quebra):** pedidos com um único ano ou com período parcial (por exemplo `--anos 2019`, ou `anos="2015-2017"`) passam a não produzir linhas para esse período, com aviso. Para reproduzir os resultados anteriores, acrescente `--incluir-periodos-incompletos` / `periodos_incompletos="incluir"`. Os números serão os mesmos. Isso afeta o fluxo usado para gerar `artigos/recuperacao-e0/mosaico_*_ANO.csv`. Sugestão: lançar como **0.11.0**.
2. **Novas colunas** `anos_periodo` e `periodo_completo` nas linhas com dados anuais. Isso muda o cabeçalho do CSV; leitores que acessam colunas pelo nome não são afetados.
3. **`tabua_de_vida`** passa a levantar `ValueError` para entradas que antes produziam NaN ou resultados sem sentido em silêncio.
4. **`anos` com repetição** passa a levantar `ValueError`.
5. **Sem mudança:**
   - assinaturas antigas: os novos parâmetros são opcionais e só nomeados;
   - retorno padrão de `expectativa_de_vida`;
   - número padrão de simulações e semente;
   - resultados de períodos completos.

### Ponto para revisão humana
A auditoria pede que se diga que `decompor_por_causa` "não corresponde à decomposição clássica de Arriaga por causa", e isso foi documentado. Vale registrar, porém, que a fórmula central de alocação (contribuição da idade × Δtaxa da causa / Δtaxa total) é a mesma forma usada na decomposição por causa de Arriaga (1989) / Preston, Heuveline e Guillot. As diferenças concretas deste pacote, citadas no README, são:
- "outras" é calculada por diferença e truncada em zero;
- existe o `residuo_alocacao` para faixas sem diferença na taxa total;
- não há validação contra uma implementação de referência.

Convém confirmar a redação antes da submissão ao JOSS.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
