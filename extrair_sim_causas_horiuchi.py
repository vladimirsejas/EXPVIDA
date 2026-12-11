"""Extrai óbitos SIM/DATASUS por causa para 2008 e 2018.

Guarda apenas contagens agregadas por UF, ano, sexo, idade e causa. Nenhum
registro individual é gravado. Registros com sexo/idade ignorados são
redistribuídos pela estrutura conjunta dos registros completos dentro de cada
UF-ano; quando só um campo falta, usa-se a distribuição condicional do campo
ausente dado o campo conhecido.

Dependências já usadas no EXPVIDA: brasil_expectativa.py e inventario_sim_ac.py.
Execução: python extrair_sim_causas_horiuchi.py
"""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
YEARS = (2008, 2018)
AGE_STARTS = [0, 1, *range(5, 90, 5), 90]
SEXES = ("1", "2")


def is_non_fetal(raw: bytes) -> bool:
    return raw.decode("latin-1").strip() == "2"


def age_group_from_sim(raw: bytes) -> int | None:
    s = raw.decode("latin-1").strip()
    if len(s) != 3 or not s.isdigit() or s[0] == "9" or s == "000":
        return None
    prefix, value = s[0], int(s[1:])
    if prefix in "0123":
        years = 0
    elif prefix == "4":
        years = value
    elif prefix == "5":
        years = 100 + value
    else:
        return None
    if years < 1:
        return 0
    if years < 5:
        return 1
    if years >= 90:
        return 90
    return (years // 5) * 5


def classify_cause(raw: bytes) -> str:
    code = raw.decode("latin-1").strip().upper().replace(".", "").replace("-", "").replace(" ", "")
    if len(code) < 3 or not code[0].isalpha() or not code[1:3].isdigit():
        return "sem_causa"
    letter, number = code[0], int(code[1:3])
    if letter in "ABO":
        return "infecciosas_gravidez"
    if letter == "P":
        return "perinatais"
    if letter == "I":
        return "circulatorias"
    if letter == "K":
        return "digestivas"
    if letter == "E":
        return "endocrinas"
    if letter == "C" and number <= 97:
        return "neoplasias"
    if letter == "J":
        return "respiratorias"
    if letter == "R":
        return "mal_definidas"
    if letter == "V":
        return "transporte"
    if (letter == "X" and number >= 85) or (letter == "Y" and number <= 9):
        return "agressoes"
    if letter in "VWXY":
        return "externas_demais"
    return "outras"


def _normalise(dist: dict, keys: list) -> dict:
    total = sum(float(dist.get(k, 0.0)) for k in keys)
    if total <= 0:
        raise ValueError("não há distribuição observada para redistribuir registros ignorados")
    return {k: float(dist.get(k, 0.0)) / total for k in keys}


def redistribute_counts(valid: dict, sex_missing: dict, age_missing: dict, both_missing: dict):
    """Allocate missing sex/age fields using the complete-case structure.

    valid[(sex, age, cause)] -> integer count
    sex_missing[(age, cause)] -> integer count
    age_missing[(sex, cause)] -> integer count
    both_missing[cause] -> integer count
    """
    global_sex, global_age, joint = defaultdict(float), defaultdict(float), defaultdict(float)
    by_age, by_sex = defaultdict(lambda: defaultdict(float)), defaultdict(lambda: defaultdict(float))
    for (sex, age, cause), count in valid.items():
        global_sex[sex] += count
        global_age[age] += count
        joint[(sex, age)] += count
        by_age[age][sex] += count
        by_sex[sex][age] += count

    sex_dist = _normalise(global_sex, list(SEXES))
    age_dist = _normalise(global_age, AGE_STARTS)
    joint_dist = _normalise(joint, [(sex, age) for sex in SEXES for age in AGE_STARTS])
    out = defaultdict(float)
    for key, count in valid.items():
        out[key] += float(count)

    for (age, cause), count in sex_missing.items():
        dist = _normalise(by_age[age], list(SEXES)) if sum(by_age[age].values()) else sex_dist
        for sex, weight in dist.items():
            out[(sex, age, cause)] += count * weight

    for (sex, cause), count in age_missing.items():
        dist = _normalise(by_sex[sex], AGE_STARTS) if sum(by_sex[sex].values()) else age_dist
        for age, weight in dist.items():
            out[(sex, age, cause)] += count * weight

    for cause, count in both_missing.items():
        for (sex, age), weight in joint_dist.items():
            out[(sex, age, cause)] += count * weight
    return dict(out)


def count_dbf(dbf: bytes) -> tuple[dict, dict]:
    import inventario_sim_ac as inv

    n_records, header_size, record_size, columns = inv.ler_dbf(dbf)
    positions = {name: (start, end) for name, start, end in columns}
    required = ("TIPOBITO", "SEXO", "IDADE", "CAUSABAS")
    missing = [name for name in required if name not in positions]
    if missing:
        raise RuntimeError(f"campos ausentes no DBF: {missing}")
    t0, t1 = positions["TIPOBITO"]
    s0, s1 = positions["SEXO"]
    i0, i1 = positions["IDADE"]
    c0, c1 = positions["CAUSABAS"]
    valid, sex_missing = defaultdict(int), defaultdict(int)
    age_missing, both_missing = defaultdict(int), defaultdict(int)
    quality = {"registros_arquivo": 0, "fetais_excluidos": 0,
               "tipo_obito_invalido": 0, "total": 0,
               "sexo_ignorado": 0, "idade_ignorada": 0,
               "idade_000_ignorada": 0, "ambos_ignorados": 0,
               "registros_completos": 0, "sem_causa": 0}

    base = header_size
    for _ in range(n_records):
        if base + record_size > len(dbf):
            break
        if dbf[base] != 0x2A:
            quality["registros_arquivo"] += 1
            tipo_obito = dbf[base + t0:base + t1].strip()
            if tipo_obito == b"1":
                quality["fetais_excluidos"] += 1
                base += record_size
                continue
            if not is_non_fetal(tipo_obito):
                quality["tipo_obito_invalido"] += 1
                base += record_size
                continue
            quality["total"] += 1
            sex_raw = dbf[base + s0:base + s1].strip().decode("latin-1")
            age_raw = dbf[base + i0:base + i1].strip()
            age = age_group_from_sim(age_raw)
            if age_raw == b"000":
                quality["idade_000_ignorada"] += 1
            cause = classify_cause(dbf[base + c0:base + c1])
            if cause == "sem_causa":
                quality["sem_causa"] += 1
            sex = sex_raw if sex_raw in SEXES else None
            if sex is None:
                quality["sexo_ignorado"] += 1
            if age is None:
                quality["idade_ignorada"] += 1
            if sex is None and age is None:
                quality["ambos_ignorados"] += 1
                both_missing[cause] += 1
            elif sex is None:
                sex_missing[(age, cause)] += 1
            elif age is None:
                age_missing[(sex, cause)] += 1
            else:
                quality["registros_completos"] += 1
                valid[(sex, age, cause)] += 1
        base += record_size

    allocated = redistribute_counts(dict(valid), dict(sex_missing), dict(age_missing), dict(both_missing))
    allocated_total = sum(allocated.values())
    if abs(allocated_total - quality["total"]) > 1e-6:
        raise AssertionError(f"redistribuição não preservou o total: {allocated_total} vs {quality['total']}")
    quality["alocado_total"] = allocated_total
    return allocated, quality


def process_uf_year(uf: str, year: int):
    import brasil_expectativa as be
    import inventario_sim_ac as inv

    raw = be._baixar(be.CAMINHO_SIM % (uf, year))
    if raw is None:
        raise RuntimeError(f"arquivo SIM não encontrado: {uf} {year}")
    dbf = inv.dbc_para_dbf(raw)
    return count_dbf(dbf)


def main():
    import brasil_expectativa as be

    rows, quality_rows = [], []
    for year in YEARS:
        for uf in be.UFS:
            print(f"SIM {uf} {year} ...", flush=True)
            counts, quality = process_uf_year(uf, year)
            for (sex, age, cause), number in sorted(counts.items()):
                rows.append({"uf": uf, "ano": year, "sexo": sex, "idade_inicio": age,
                             "causa": cause, "obitos": number})
            quality_rows.append({"uf": uf, "ano": year, **quality})
            print(f"  lidos={quality['total']} completos={quality['registros_completos']} "
                  f"alocados={quality['alocado_total']:.6f}", flush=True)

    out_path = ROOT / "SIM_CAUSAS_2008_2018.csv"
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["uf", "ano", "sexo", "idade_inicio", "causa", "obitos"], delimiter=";")
        writer.writeheader()
        for row in rows:
            row["obitos"] = f"{row['obitos']:.10f}"
            writer.writerow(row)
    q_path = ROOT / "SIM_QUALIDADE_2008_2018.csv"
    with q_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(quality_rows[0]), delimiter=";")
        writer.writeheader()
        writer.writerows(quality_rows)
    print(f"Pronto: {out_path.name} e {q_path.name}")


if __name__ == "__main__":
    main()
