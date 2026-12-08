# -*- coding: utf-8 -*-
"""
AUDITORIA INICIAL DO EXPVIDA
Uso no terminal PowerShell do VS Code:
    cd C:\EXPVIDA
    python auditoria_expvida.py

O script é somente leitura em relação ao projeto original.
Cria uma pasta AUDITORIA_EXPVIDA_<data_hora> com inventário,
hashes, inspeção dos CSVs H10 e relatório em Markdown.
Não altera arquivos, não executa pipelines e não usa Git.
"""

from pathlib import Path
from datetime import datetime
import csv
import hashlib
import json
import os
import sys
import traceback

ROOT = Path(__file__).resolve().parent
STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
OUT = ROOT / f"AUDITORIA_EXPVIDA_{STAMP}"

IGNORAR_DIRS = {
    ".git", ".venv", "venv", "__pycache__", ".pytest_cache",
    "node_modules", ".mypy_cache", ".ruff_cache"
}

ARQUIVOS_H10 = [
    "H10_RESULTADOS_V2.csv",
    "H10_DIAGNOSTICOS_V2.csv",
    "ARTIGO_TABELA1_H10_V2.csv",
    "ARTIGO_TABELA2_SENSIBILIDADE_V2.csv",
    "VALIDACAO_SIMULACAO.csv",
]

TERMOS_CODIGO = (
    "idade_inicial", "strict_closure", "_life_e0_80", "_life_e1_80",
    "versao_causas", "agrupamento", "fracao_indeterminada",
    "bootstrap", "poisson", "shapley", "moran", "lisa"
)


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for bloco in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloco)
    return h.hexdigest()


def arquivos_projeto():
    for pasta, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in IGNORAR_DIRS and not d.startswith("AUDITORIA_EXPVIDA_")]
        for nome in files:
            p = Path(pasta) / nome
            if p == Path(__file__) or OUT in p.parents:
                continue
            yield p


def ler_csv(path):
    # Tenta detectar separador e codificação sem exigir pandas.
    for encoding in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            with path.open("r", encoding=encoding, newline="") as f:
                amostra = f.read(8192)
                f.seek(0)
                try:
                    dialect = csv.Sniffer().sniff(amostra, delimiters=";,\\t|")
                except csv.Error:
                    dialect = csv.excel
                    dialect.delimiter = ";"
                reader = csv.reader(f, dialect)
                header = next(reader, [])
                n = sum(1 for _ in reader)
            return {"encoding": encoding, "separador": dialect.delimiter,
                    "colunas": header, "linhas_dados": n}
        except UnicodeDecodeError:
            continue
    raise RuntimeError("Não foi possível ler a codificação do CSV")


def auditar_fechamento_h10(path, info):
    # Usa apenas a biblioteca padrão; identifica automaticamente nomes de colunas.
    with path.open("r", encoding=info["encoding"], newline="") as f:
        reader = csv.DictReader(f, delimiter=info["separador"])
        rows = list(reader)

    def achar_coluna(opcoes):
        nomes = reader.fieldnames or []
        lower = {n.strip().lower(): n for n in nomes}
        for op in opcoes:
            if op in lower:
                return lower[op]
        return None

    c_periodo = achar_coluna(["periodo", "período"])
    c_sexo = achar_coluna(["sexo"])
    c_frac = achar_coluna(["fracao_indeterminada", "fração_indeterminada"])
    c_grupo = achar_coluna(["grupo"])
    c_contrib = achar_coluna(["contribuicao", "contribuição"])
    c_obs = achar_coluna(["variancia_observada", "variância_observada"])
    c_eq = achar_coluna(["variancia_todas_equalizadas", "variância_todas_equalizadas"])

    necessarias = [c_periodo, c_sexo, c_frac, c_grupo, c_contrib, c_obs, c_eq]
    if any(c is None for c in necessarias):
        return {"status": "NÃO CALCULADO", "motivo": "Colunas esperadas não identificadas",
                "colunas_encontradas": reader.fieldnames}

    grupos = {}
    for row in rows:
        chave = (row[c_periodo], row[c_sexo], row[c_frac])
        g = grupos.setdefault(chave, {
            "n": 0, "grupos": set(), "soma": 0.0,
            "observada": float(row[c_obs].replace(",", ".")),
            "equalizada": float(row[c_eq].replace(",", "."))
        })
        g["n"] += 1
        g["grupos"].add(row[c_grupo])
        g["soma"] += float(row[c_contrib].replace(",", "."))

    resultado = []
    for chave, g in sorted(grupos.items()):
        reducao = g["observada"] - g["equalizada"]
        erro = g["soma"] - reducao
        resultado.append({
            "periodo": chave[0], "sexo": chave[1], "fracao_indeterminada": chave[2],
            "linhas": g["n"], "grupos_distintos": len(g["grupos"]),
            "soma_contribuicoes": g["soma"], "reducao_variancia": reducao,
            "erro_fechamento": erro, "erro_absoluto": abs(erro),
            "status": "OK" if abs(erro) <= 1e-8 else "DIVERGÊNCIA"
        })
    return {"status": "CALCULADO", "combinacoes": resultado}


def main():
    OUT.mkdir(exist_ok=False)
    print("\nAUDITORIA INICIAL — EXPVIDA")
    print("Projeto:", ROOT)
    print("Resultados:", OUT)

    inventario = []
    codigos = []
    for p in arquivos_projeto():
        try:
            rel = str(p.relative_to(ROOT))
            stat = p.stat()
            registro = {
                "arquivo": rel, "bytes": stat.st_size,
                "modificado": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
                "sha256": sha256(p)
            }
            inventario.append(registro)
            if p.suffix.lower() in {".py", ".ipynb", ".r", ".rmd", ".sql"}:
                codigos.append(p)
        except Exception as e:
            inventario.append({"arquivo": str(p), "erro": repr(e)})

    with (OUT / "01_INVENTARIO_ARQUIVOS.csv").open("w", newline="", encoding="utf-8-sig") as f:
        campos = ["arquivo", "bytes", "modificado", "sha256", "erro"]
        w = csv.DictWriter(f, fieldnames=campos, delimiter=";")
        w.writeheader()
        for r in inventario:
            w.writerow(r)

    print(f"Arquivos inventariados: {len(inventario)}")
    print(f"Arquivos de código encontrados: {len(codigos)}")

    # Estrutura e tamanho dos CSVs do projeto
    csvs = []
    for r in inventario:
        nome = r["arquivo"]
        if nome.lower().endswith(".csv"):
            p = ROOT / nome
            try:
                info = ler_csv(p)
                csvs.append({
                    "arquivo": nome, "linhas_dados": info["linhas_dados"],
                    "numero_colunas": len(info["colunas"]),
                    "colunas": " | ".join(info["colunas"]),
                    "encoding": info["encoding"], "separador": info["separador"]
                })
            except Exception as e:
                csvs.append({"arquivo": nome, "erro": repr(e)})

    with (OUT / "02_INVENTARIO_CSV.csv").open("w", newline="", encoding="utf-8-sig") as f:
        campos = ["arquivo", "linhas_dados", "numero_colunas", "colunas", "encoding", "separador", "erro"]
        w = csv.DictWriter(f, fieldnames=campos, delimiter=";")
        w.writeheader()
        w.writerows(csvs)

    # Busca parâmetros e métodos relevantes nos scripts, sem executar código.
    achados = []
    for p in codigos:
        if p.suffix.lower() != ".py":
            continue
        try:
            linhas = p.read_text(encoding="utf-8", errors="replace").splitlines()
            for numero, linha in enumerate(linhas, 1):
                if any(t in linha.lower() for t in TERMOS_CODIGO):
                    achados.append({
                        "arquivo": str(p.relative_to(ROOT)),
                        "linha": numero, "texto": linha.strip()
                    })
        except Exception:
            pass

    with (OUT / "03_PISTAS_METODOLOGICAS.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["arquivo", "linha", "texto"], delimiter=";")
        w.writeheader()
        w.writerows(achados)

    # Auditoria de fechamento matemático do H10, se o arquivo existir.
    h10_result = None
    candidatos = list(ROOT.rglob("H10_RESULTADOS_V2.csv"))
    candidatos = [p for p in candidatos if OUT not in p.parents]
    if candidatos:
        p = candidatos[0]
        try:
            info = ler_csv(p)
            h10_result = auditar_fechamento_h10(p, info)
            if h10_result.get("status") == "CALCULADO":
                resultados = h10_result["combinacoes"]
                with (OUT / "04_FECHAMENTO_SHAPLEY.csv").open("w", newline="", encoding="utf-8-sig") as f:
                    campos = list(resultados[0].keys()) if resultados else []
                    w = csv.DictWriter(f, fieldnames=campos, delimiter=";")
                    if campos:
                        w.writeheader()
                        w.writerows(resultados)
                divergencias = sum(x["status"] == "DIVERGÊNCIA" for x in resultados)
                print(f"Combinações H10 verificadas: {len(resultados)}")
                print(f"Divergências de fechamento: {divergencias}")
        except Exception as e:
            h10_result = {"status": "ERRO", "erro": repr(e), "traceback": traceback.format_exc()}
    else:
        h10_result = {"status": "ARQUIVO NÃO ENCONTRADO"}

    # Relatório simples e legível.
    resumo = {
        "data_execucao": datetime.now().isoformat(timespec="seconds"),
        "raiz_projeto": str(ROOT),
        "arquivos_inventariados": len(inventario),
        "arquivos_codigo": len(codigos),
        "arquivos_csv": len(csvs),
        "pistas_metodologicas": len(achados),
        "auditoria_fechamento_h10": h10_result
    }
    (OUT / "05_RESUMO.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    linhas = [
        "# Auditoria inicial do EXPVIDA",
        "",
        f"- Execução: {resumo['data_execucao']}",
        f"- Projeto: `{ROOT}`",
        f"- Arquivos inventariados: {len(inventario)}",
        f"- Arquivos Python/código: {len(codigos)}",
        f"- Arquivos CSV: {len(csvs)}",
        f"- Pistas metodológicas localizadas: {len(achados)}",
        "",
        "## Auditoria de fechamento H10",
        ""
    ]
    if h10_result and h10_result.get("status") == "CALCULADO":
        resultados = h10_result["combinacoes"]
        div = [x for x in resultados if x["status"] == "DIVERGÊNCIA"]
        linhas += [
            f"- Combinações verificadas: {len(resultados)}",
            f"- Divergências acima de 1e-8: {len(div)}",
            "- Detalhes: `04_FECHAMENTO_SHAPLEY.csv`"
        ]
    else:
        linhas.append(f"- Situação: {h10_result}")
    linhas += [
        "",
        "## Arquivos gerados",
        "- `01_INVENTARIO_ARQUIVOS.csv`: arquivos e hashes SHA-256.",
        "- `02_INVENTARIO_CSV.csv`: dimensões e colunas dos CSVs.",
        "- `03_PISTAS_METODOLOGICAS.csv`: linhas de código relacionadas aos métodos.",
        "- `04_FECHAMENTO_SHAPLEY.csv`: fechamento matemático H10, se disponível.",
        "- `05_RESUMO.json`: resumo estruturado.",
        "",
        "## Limites desta execução",
        "- Esta é uma auditoria inicial de inventário e consistência aritmética.",
        "- Não valida a extração original do SIM/DATASUS nem a validade epidemiológica.",
        "- Não recalcula tábuas de vida, bootstrap, modelos espaciais ou manuscritos.",
        "- Nenhum arquivo original foi alterado."
    ]
    (OUT / "RELATORIO_AUDITORIA.md").write_text("\n".join(linhas), encoding="utf-8")

    print("\nCONCLUÍDO.")
    print("Abra esta pasta no VS Code:", OUT)
    print("Arquivo principal:", OUT / "RELATORIO_AUDITORIA.md")


if __name__ == "__main__":
    main()
