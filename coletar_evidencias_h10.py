# -*- coding: utf-8 -*-
"""
COLETA DE EVIDENCIAS FALTANTES DA AUDITORIA H10
Executar no PowerShell integrado do VS Code:
    cd C:\EXPVIDA
    python coletar_evidencias_h10.py

Cria um ZIP novo com artefatos de auditoria e rastreabilidade.
Não altera nem move arquivos existentes e não inclui novamente as grandes bases brutas.
"""
from pathlib import Path
from datetime import datetime
import os, zipfile, hashlib, csv

ROOT = Path(__file__).resolve().parent
STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
ZIP_OUT = ROOT / f"EVIDENCIAS_COMPLEMENTARES_H10_{STAMP}.zip"

IGNORAR = {".git", ".venv", "venv", "__pycache__", "node_modules", ".pytest_cache"}
NOMES_EXATOS = {
    "MUNICIPIO_MICRORREGIAO.csv",
    "rodar_h10.py",
    "test_h10_shapley.py",
    "test_classificacao_causas.py",
    "test_causas_tau_periodos.py",
    "RELATORIO_TESTES.md",
    "RASTREABILIDADE_RESULTADOS.csv",
    "INVENTARIO_ARQUIVOS.md",
}
TERMOS_CLASSIFICACAO = ("u07.1", "u07.2", "b34.2")
EXTENSOES_TEXTO = {".py", ".r", ".rmd", ".sql", ".md", ".txt"}

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for bloco in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloco)
    return h.hexdigest()

def iter_files():
    for pasta, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in IGNORAR and not d.startswith("AUDITORIA_EXPVIDA_")]
        for nome in files:
            p = Path(pasta) / nome
            if p == Path(__file__) or p == ZIP_OUT:
                continue
            yield p

def main():
    candidatos = {}
    ausentes = []
    todos = list(iter_files())

    # 1) Artefatos com nomes conhecidos
    for nome in NOMES_EXATOS:
        achados = [p for p in todos if p.name.lower() == nome.lower()]
        if achados:
            for p in achados:
                candidatos[str(p.relative_to(ROOT))] = p
        else:
            ausentes.append(nome)

    # 2) Tabelas, figuras e scripts de validação da entrega H10
    for p in todos:
        rel = str(p.relative_to(ROOT)).replace("/", "\\")
        low = rel.lower()
        if "entrega_h10" in low and (
            "tabelas_figuras" in low or "codigo_validacao" in low
        ):
            if p.suffix.lower() in {".csv", ".png", ".py", ".md", ".txt", ".json"}:
                candidatos[str(p.relative_to(ROOT))] = p

    # 3) Código que implementa classificação de COVID / causa básica
    for p in todos:
        if p.suffix.lower() not in EXTENSOES_TEXTO:
            continue
        try:
            if p.stat().st_size > 5_000_000:
                continue
            conteudo = p.read_text(encoding="utf-8", errors="ignore").lower()
        except Exception:
            continue
        if any(t in conteudo for t in TERMOS_CLASSIFICACAO):
            # Só inclui scripts/documentação que pareçam tratar de causa/classificação/SIM.
            nome = p.name.lower()
            if any(k in nome or k in conteudo[:5000] for k in
                   ("causa", "classif", "sim", "obito", "óbito", "codific")):
                candidatos[str(p.relative_to(ROOT))] = p

    manifest = []
    with zipfile.ZipFile(ZIP_OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for rel, p in sorted(candidatos.items()):
            try:
                z.write(p, arcname=rel)
                manifest.append({
                    "arquivo": rel,
                    "bytes": p.stat().st_size,
                    "sha256": sha256(p),
                    "status": "INCLUIDO"
                })
            except Exception as e:
                manifest.append({"arquivo": rel, "bytes": "", "sha256": "", "status": "ERRO: " + repr(e)})

        # Manifesto dentro do ZIP
        linhas = [
            "COLETA COMPLEMENTAR H10",
            f"Data: {datetime.now().isoformat(timespec='seconds')}",
            f"Raiz: {ROOT}",
            f"Arquivos incluídos: {len(manifest)}",
            "",
            "ARQUIVOS AUSENTES PELOS NOMES ESPERADOS:"
        ] + [f"- {x}" for x in ausentes] + [
            "", "ARQUIVOS INCLUÍDOS:"
        ] + [f"- {x['arquivo']} | {x['bytes']} bytes | SHA256 {x['sha256']}" for x in manifest]
        z.writestr("MANIFESTO_COLETA.txt", "\n".join(linhas))

    print("\nCOLETA CONCLUÍDA")
    print("Arquivos incluídos:", len(manifest))
    print("Arquivos esperados ausentes:", len(ausentes))
    for x in ausentes:
        print("AUSENTE:", x)
    print("ZIP criado:", ZIP_OUT)
    print("Tamanho:", round(ZIP_OUT.stat().st_size / 1024 / 1024, 2), "MB")

if __name__ == "__main__":
    main()
