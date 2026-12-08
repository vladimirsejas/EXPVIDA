# Relatório de auditoria metodológica — H10 (Shapley da variância territorial)

6 de dezembro de 2026. Prioridade: validade científica. Resultados desfavoráveis estão reportados.

## 1. O que foi auditado
Código (`h10_shapley.py`, `rodar_h10.py`, `divergencia_modelo.py`, `tabelas_figuras_artigo.py`), dados V2 de causas, resultados e diagnósticos H10, tabelas do manuscrito V0.2, especificação e decisões H10, auditorias prévias e referências. Reescrita independente + 31 testes + análises de robustez (ver `RELATORIO_TESTES.md`). Originais não modificados.

## 2. Estimando
V = Var(e1-80) entre 558 microrregiões, pesos iguais, divisor N, por sexo e período. φ_c = Shapley exato sobre 2¹² = 4.096 cenários de substituição das taxas locais do grupo pela taxa nacional (Σóbitos/Σpessoas-ano). Soma φ = V (eficiência), V(todas) = 0. É decomposição **aritmética, contrafactual e descritiva**.

## 3. Auditoria matemática da implementação

| Propriedade | Resultado |
|---|---|
| Eficiência | validada (erro ~10⁻¹⁶, 36/36 conjuntos) |
| Simetria / jogador nulo / linearidade | validadas em jogos abstratos e em dados sintéticos |
| Permutações × subconjuntos × Monte Carlo (K = 12) | equivalentes (Monte Carlo com 100.000 permutações, tolerância 5%) |
| Invariância à ordem de territórios e grupos, escala de exposição | validada |
| Denominador zero / óbitos negativos | rejeitados com erro |
| **NaN** | **não detectado pelo original** (propaga NaN em silêncio); sem efeito nos resultados V2 |
| Arredondamento | ±1 óbito por célula não altera as casas reportadas |
| Reprodutibilidade | independente = original, diferença máxima 4,4 × 10⁻¹⁶ |

**Conclusão: a implementação é matematicamente correta e reproduzível.**

## 4. Problemas encontrados

| # | Problema | Gravidade | Situação |
|---|---|---|---|
| 1 | Manuscrito dizia e0-80; o código calcula e1-80 | **alta (rótulo do estimando)** | corrigido no texto; e0-80 em T_A2 (até 9,6 p.p. de diferença) |
| 2 | Contribuições percentuais interpretadas sem as absolutas: a alta de agressões entre homens (18% → 47% → 37%) vem do denominador | **alta (interpretação)** | absolutas e V adicionados (Tabela 2, Fig. 1); redigido no texto |
| 3 | Contribuição negativa de “mal definidas” em 2000–2004 sem explicação | média | artefato de registro documentado (T_A9, T_A6) |
| 4 | Ruído de Poisson em V: 1,9–8,0% (homens), 4,7–13,5% (mulheres) | média | quantificado (T_A4, T_A4b); não corrigido nas tabelas principais |
| 5 | Intervalos: manuscrito V0.2 não trazia IC para H10 | média | bootstrap por UF (B = 200) adicionado; só para %, não para valores absolutos |
| 6 | Ponderação igual por microrregião não é a única leitura | média | variante ponderada (agressões, homens: 32–57%) em T_A6 |
| 7 | 37 óbitos a mais nas causas, microrregião 43016, 2000–2004 | baixa | efeito ≤ 0,09 p.p. (`DIAGNOSTICO_FECHAMENTO.md`) |
| 8 | Validação do módulo não pega NaN | baixa | registrado; correção só em cópia, se desejada |
| 9 | 558 × 586 sem reconciliação | baixa | reconciliado por código (T_A8) |
| 10 | Seção “[ESCOLHA DO AUTOR]” e mistura de três estimandos (H10, τ, B34.2) | média (estrutural) | removida; τ e B34.2 fora do manuscrito |
| 11 | Frase “contribuição circulatória maior em todos os períodos” seria falsa para mulheres em 2020–2021 (COVID-19 maior) | baixa | evitada no texto revisado |

Tabelas do V0.2: **156/156 células da Tabela 1 e todas da Tabela 2 conferem** com o recálculo. Tabelas 3 (τ) e 4 (B34.2): **não reestimadas** nesta auditoria.

## 5. Auditoria científica

**O que os resultados permitem:** descrever a dispersão territorial de e1-80 e como o registro por causa a reparte em um cenário de equalização; comparar sexos e períodos; mostrar que a dispersão caiu ~70% (homens) e ~65% (mulheres) e que a composição mudou.

**O que não permitem:** afirmar causalidade; afirmar que intervir em uma causa reduziria a desigualdade; separar desigualdade real de diferenças de qualidade de registro e de denominadores; inferir sobre áreas menores que microrregiões ou sobre pessoas.

**Vieses e fragilidades:** qualidade heterogênea de registro (forte em 2000–2004); erros dos denominadores POPSVS; classificação por causa básica; mal definidas absorvem parte do problema; e1-80 exclui menores de 1 ano e 80+; pesos iguais; ruído de Poisson; 27 blocos de UF no bootstrap; intervalos percentil sem correção.

**Alternativas já exploradas:** ponderação por exposição; e0-80; fusão de mal definidas; redistribuição de intenção indeterminada. **Não exploradas:** decomposição por idade além de causa; decomposição de diferenças entre dois grupos de microrregiões; modelo hierárquico bayesiano para encolher ruído; variância em escala logarítmica.

**Achado científico central:** a desigualdade territorial de e1-80 caiu cerca de dois terços; a participação de agressões entre homens subiu sobretudo porque o denominador encolheu, não porque a contribuição absoluta tenha crescido de forma sustentada (0,71 → 0,42 anos²). É o achado que resiste à robustez e que corrige uma leitura ingênua da Tabela 1.

## 6. Pendências que bloqueiam a submissão
1. Autoria, afiliação, financiamento, conflitos, ética, escolha de periódico.
2. Busca bibliográfica sistemática para sustentar a alegação de lacuna (hoje, só as 13 referências conferidas).
3. Leitura integral dos artigos mais próximos (as referências foram conferidas por metadados).
4. Repetir a extração a partir dos microdados do SIM para fechar a cadeia de proveniência (partiu-se dos CSV V2).
5. Intervalos para as contribuições absolutas e teste para diferenças entre períodos.
6. Decisão do autor sobre ponderação (territorial × populacional) e idade inicial (e1-80 × e0-80) como análise principal.
7. Congelar versões do código/dados com hash (inventário gerado; falta versão em repositório, que não foi alterado por regra da missão).
8. τ e B34.2 (V0.2): reestimar e confirmar antes de qualquer uso em outro artigo; manter τ separado da decomposição de sobrevivência.
9. Revisão humana do PDF/DOCX (formatação das tabelas) e de pronomes/linguagem.

## 7. Veredito
**Matemática e código: aprovados. Interpretação: corrigida. Manuscrito: revisado, mas ainda não pronto para submissão** — os itens 1–6 acima precisam ser resolvidos.
