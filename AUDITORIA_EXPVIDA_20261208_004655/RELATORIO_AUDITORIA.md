# Auditoria inicial do EXPVIDA

- Execução: 2026-12-08T00:48:40
- Projeto: `C:\EXPVIDA`
- Arquivos inventariados: 7967
- Arquivos Python/código: 74
- Arquivos CSV: 7780
- Pistas metodológicas localizadas: 432

## Auditoria de fechamento H10

- Combinações verificadas: 36
- Divergências acima de 1e-8: 0
- Detalhes: `04_FECHAMENTO_SHAPLEY.csv`

## Arquivos gerados
- `01_INVENTARIO_ARQUIVOS.csv`: arquivos e hashes SHA-256.
- `02_INVENTARIO_CSV.csv`: dimensões e colunas dos CSVs.
- `03_PISTAS_METODOLOGICAS.csv`: linhas de código relacionadas aos métodos.
- `04_FECHAMENTO_SHAPLEY.csv`: fechamento matemático H10, se disponível.
- `05_RESUMO.json`: resumo estruturado.

## Limites desta execução
- Esta é uma auditoria inicial de inventário e consistência aritmética.
- Não valida a extração original do SIM/DATASUS nem a validade epidemiológica.
- Não recalcula tábuas de vida, bootstrap, modelos espaciais ou manuscritos.
- Nenhum arquivo original foi alterado.