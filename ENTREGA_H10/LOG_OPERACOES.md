# Log de operacoes - ENTREGA_H10

Cada linha: data/hora | operacao | arquivos tocados. Nenhum arquivo original de C:\EXPVIDA foi modificado; leituras apenas.

- 2026-12-06 20:55:03 | Criada pasta ENTREGA_H10 com subpastas CODIGO_VALIDACAO e TABELAS_FIGURAS (unica pasta nova de escrita).
- 2026-12-06 20:55:03 | Leitura (somente) de h10_shapley.py, rodar_h10.py, test_h10_shapley.py, divergencia_modelo.py, tabelas_figuras_artigo.py, MANUSCRITO_V0_2, especificacao e decisoes H10, resultados V2.
- 2026-12-06 20:55:03 | Executado: python -B -m unittest test_h10_shapley (11 testes OK) e test_classificacao_causas (17 testes OK), PYTHONDONTWRITEBYTECODE=1 para nao gravar .pyc.
- 2026-12-06 20:55:03 | Versoes: Python 3.14.3; numpy 2.4.3; pandas 3.0.1; scipy 1.18.1; matplotlib 3.11.2; Word COM disponivel para DOCX/PDF.
- 2026-12-06 21:01:17 | Criados CODIGO_VALIDACAO\h10_independente.py (reimplementacao independente) e testes_h10_auditoria.py (31 testes).
- 2026-12-06 21:01:17 | Execucao 1 da suite: 29 OK, 2 falhas do proprio teste (conversao escalar NumPy 2.4; tolerancia Monte Carlo 5,7% com 20000 permutacoes). Log guardado como saida_testes_auditoria_execucao1_*.txt. Corrigidos no codigo de teste (nao no modulo original); reproducao dos 36 conjuntos V2: diferenca maxima 4,4e-16.
- 2026-12-06 21:05:29 | Suite de auditoria reexecutada: 31 testes, OK (235 s). Diferenca maxima original x independente nos 36 conjuntos V2: 4,4e-16.
- 2026-12-06 21:05:29 | Iniciado analises_auditoria.py (bootstrap por UF B=200, semente 20261205) em segundo plano; saidas em TABELAS_FIGURAS.
- 2026-12-06 21:35:39 | analises_auditoria.py concluido (1790 s): tabelas T_A1..T_A9 e figuras F_A1 gravadas em TABELAS_FIGURAS.
- 2026-12-06 21:44:55 | gerar_entrega.py: T_A10 (156 celulas da Tabela 1 do V0.2 conferem, 0 divergencias), F_R1/F_R2, RASTREABILIDADE_RESULTADOS.csv (486 linhas), INVENTARIO_ARQUIVOS.md (SHA-256).
- 2026-12-06 21:44:55 | gerar_manuscrito.py: MANUSCRITO_H10_REVISADO.html (numeros inseridos a partir dos CSV). Word COM: DOCX (formato 12) e PDF (17), 11 paginas em layout de impressao; 2 figuras e 6 tabelas inseridas. Conferencia visual do PDF nao foi possivel no ambiente; revisao humana pendente.
- 2026-12-06 21:44:55 | Escritos RELATORIO_TESTES.md, DIAGNOSTICO_FECHAMENTO.md, RELATORIO_AUDITORIA_METODOLOGICA.md.
- 2026-12-06 21:44:55 | Conferencia final: git diff vazio (nenhum arquivo rastreado alterado); 11 .pyc em C:\EXPVIDA\__pycache__ sao anteriores a esta sessao (27-28/11/2026). Itens nao rastreados fora de ENTREGA_H10 (Claude outputs, PACOTE_CONTINUIDADE_H10, etc.) nao foram criados por esta auditoria.
