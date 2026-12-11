"""Baixa e inspeciona as planilhas oficiais IBGE Revisão 2024.

Gera IBGE2024_LAYOUT_INSPECAO.txt com nomes das abas, dimensões e primeiras
linhas de cada planilha. Esta etapa documenta a estrutura real antes de criar
um conversor; não tenta adivinhar colunas ou converter taxas sem validar o
layout do arquivo.
"""
from pathlib import Path
from urllib.request import urlretrieve
import pandas as pd

ROOT = Path(__file__).resolve().parent
FILES = {
    "populacao": (
        "projecoes_2024_tab1_idade_simples.xlsx",
        "https://ftp.ibge.gov.br/Projecao_da_Populacao/Projecao_da_Populacao_2024/"
        "projecoes_2024_tab1_idade_simples.xlsx",
    ),
    "tabuas": (
        "projecoes_2024_tab5_tabuas_mortalidade.xlsx",
        "https://ftp.ibge.gov.br/Projecao_da_Populacao/Projecao_da_Populacao_2024/"
        "projecoes_2024_tab5_tabuas_mortalidade.xlsx",
    ),
}


def main():
    output = []
    for label, (filename, url) in FILES.items():
        path = ROOT / filename
        if not path.exists():
            print(f"Baixando {filename} ...", flush=True)
            urlretrieve(url, path)
        book = pd.ExcelFile(path)
        output.append(f"=== {label.upper()} | {filename} ===")
        output.append(f"Abas: {book.sheet_names}")
        for sheet in book.sheet_names:
            frame = pd.read_excel(path, sheet_name=sheet, header=None, nrows=24)
            output.append(f"\n--- ABA: {sheet} | preview={frame.shape} ---")
            output.append(frame.to_string(index=False, header=False, max_cols=24))
    target = ROOT / "IBGE2024_LAYOUT_INSPECAO.txt"
    target.write_text("\n".join(output), encoding="utf-8")
    print(f"Inspeção salva em: {target}")


if __name__ == "__main__":
    main()
