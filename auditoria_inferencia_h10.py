# -*- coding: utf-8 -*-
"""
AUDITORIA DE CALIBRACAO DO RUIDO — H10
Executar no PowerShell integrado do VS Code, a partir de C:\\EXPVIDA:

    python auditoria_inferencia_h10.py

Padrao: 1.000 simulacoes nulas por combinacao (6 periodos x 2 sexos).
Pode demorar. O script grava resultados brutos e checkpoints para permitir retomada.

Nao altera os dados, os scripts originais, o manuscrito nem o Git.
"""

from pathlib import Path
from datetime import datetime
import argparse
import csv
import json
import os
import sys
import time
import traceback

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
CODIGO_AUDITORIA = ROOT / "ENTREGA_H10" / "CODIGO_VALIDACAO"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(CODIGO_AUDITORIA))

import h10_independente as ind
import h10_shapley as original


def nome_seguro(texto):
    return (
        str(texto).lower()
        .replace(" ", "_")
        .replace("-", "_")
        .replace("ã", "a")
        .replace("ç", "c")
    )


def validar_entrada(d, py, periodo, sexo):
    if d.ndim != 3:
        raise ValueError(f"{periodo}/{sexo}: tensor de óbitos deveria ter 3 dimensões; shape={d.shape}")
    if py.ndim != 2:
        raise ValueError(f"{periodo}/{sexo}: exposição deveria ter 2 dimensões; shape={py.shape}")
    if d.shape[:2] != py.shape:
        raise ValueError(f"{periodo}/{sexo}: dimensões incompatíveis: óbitos={d.shape}, exposição={py.shape}")
    if not np.isfinite(d).all():
        raise ValueError(f"{periodo}/{sexo}: há NaN ou infinito nos óbitos.")
    if not np.isfinite(py).all():
        raise ValueError(f"{periodo}/{sexo}: há NaN ou infinito nas pessoas-ano.")
    if np.any(d < 0):
        raise ValueError(f"{periodo}/{sexo}: há óbitos negativos.")
    if np.any(py <= 0):
        raise ValueError(f"{periodo}/{sexo}: há pessoas-ano nulas ou negativas.")
    if d.shape[0] != 558 or d.shape[1] != 18 or d.shape[2] != 12:
        raise ValueError(
            f"{periodo}/{sexo}: estrutura inesperada; esperado [558,18,12], recebido {d.shape}."
        )


def ler_replicas_existentes(arquivo):
    if not arquivo.exists():
        return set()
    try:
        df = pd.read_csv(arquivo, sep=";")
        if "rep" not in df.columns or "grupo" not in df.columns:
            return set()
        contagem = df.groupby("rep").agg(
            linhas=("grupo", "size"), grupos=("grupo", "nunique")
        )
        completas = set(
            contagem[(contagem["linhas"] == 12) & (contagem["grupos"] == 12)].index.astype(int)
        )
        # Remove eventual réplica incompleta deixada por interrupção abrupta.
        limpo = df[df["rep"].astype(int).isin(completas)]
        limpo.to_csv(arquivo, sep=";", index=False, encoding="utf-8-sig")
        return completas
    except Exception:
        return set()


def escrever_replicacao(arquivo, linhas):
    existe = arquivo.exists()
    with arquivo.open("a", newline="", encoding="utf-8-sig") as f:
        campos = [
            "periodo", "sexo", "rep", "grupo",
            "phi_nulo_anos2", "pct_da_variancia_observada",
            "V_nulo", "erro_fechamento"
        ]
        w = csv.DictWriter(f, fieldnames=campos, delimiter=";")
        if not existe:
            w.writeheader()
        w.writerows(linhas)
        f.flush()
        os.fsync(f.fileno())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--null-reps", type=int, default=1000,
                        help="Número de simulações nulas por período/sexo (padrão: 1000).")
    parser.add_argument("--seed", type=int, default=20261208,
                        help="Semente aleatória (padrão: 20261208).")
    parser.add_argument("--resume", type=str, default="",
                        help="Caminho de uma pasta AUDITORIA_RUIDO_H10 existente para retomar.")
    args = parser.parse_args()

    if args.null_reps < 100:
        raise SystemExit("Use pelo menos 100 simulações. Para inferência mais estável, prefira 1000 ou mais.")

    if args.resume:
        OUT = Path(args.resume).expanduser().resolve()
        if not OUT.exists() or not OUT.is_dir():
            raise SystemExit(f"Pasta de retomada não encontrada: {OUT}")
    else:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        OUT = ROOT / f"AUDITORIA_RUIDO_H10_{stamp}"
        OUT.mkdir(parents=True, exist_ok=False)

    print("=" * 72)
    print("AUDITORIA DE CALIBRACAO DO RUIDO — H10")
    print("Projeto:", ROOT)
    print("Saída:", OUT)
    print("Simulações nulas por combinação:", args.null_reps)
    print("Semente-base:", args.seed)
    print("Estimando: e1-80; 558 microrregiões; pesos iguais; 12 grupos.")
    print("=" * 72, flush=True)

    t_inicio = time.time()
    base, codigos = ind.carregar_base()
    causas = ind.carregar_causas("v2")

    if len(codigos) != 558:
        raise RuntimeError(f"Esperadas 558 microrregiões; encontradas {len(codigos)}.")

    combinacoes = [(p, s) for s in (1, 2) for p in ind.PERIODOS]
    observados = []
    erros = []

    for combo_idx, (periodo, sexo) in enumerate(combinacoes):
        sexo_nome = "homens" if sexo == 1 else "mulheres"
        d, py = ind.tensor_causas(causas, base, codigos, periodo, sexo, fracao_indet=0.0)
        d = np.asarray(d, dtype=float)
        py = np.asarray(py, dtype=float)
        validar_entrada(d, py, periodo, sexo_nome)

        # Resultado observado, calculado pelo módulo original que gerou o H10 V2.
        r_obs = original.shapley_variance(
            d, py, sexo, list(ind.GRUPOS_12), idade_inicial=1
        )
        phi_obs = np.asarray(r_obs["contributions"], dtype=float)
        V_obs = float(r_obs["variance_observed"])
        reducao_obs = float(r_obs["variance_reduction"])
        if not np.isfinite(phi_obs).all() or not np.isfinite(V_obs) or V_obs <= 0:
            raise RuntimeError(f"Resultado observado inválido em {periodo}/{sexo_nome}.")

        for k, grupo in enumerate(ind.GRUPOS_12):
            observados.append({
                "periodo": periodo, "sexo": sexo_nome, "grupo": grupo,
                "phi_observado_anos2": float(phi_obs[k]),
                "pct_observado_de_V": float(100 * phi_obs[k] / reducao_obs),
                "V_observada": V_obs
            })

        # Hipótese nula: todas as microrregiões têm a mesma taxa por idade e causa.
        # A taxa nacional é estimada pela soma dos óbitos / soma das pessoas-ano.
        taxa_nacional = d.sum(axis=0) / py.sum(axis=0)[:, None]
        if not np.isfinite(taxa_nacional).all():
            raise RuntimeError(f"Taxas nacionais inválidas em {periodo}/{sexo_nome}.")

        arquivo_raw = OUT / f"NULO_{nome_seguro(periodo)}_{sexo_nome}.csv"
        concluidas = ler_replicas_existentes(arquivo_raw)
        faltam = [rep for rep in range(args.null_reps) if rep not in concluidas]

        print(
            f"\n[{combo_idx + 1}/12] {periodo} — {sexo_nome}: "
            f"{len(concluidas)} já concluídas; faltam {len(faltam)}.",
            flush=True
        )
        t_combo = time.time()

        for pos, rep in enumerate(faltam, start=1):
            # Semente determinística por combinação e réplica: permite retomar sem alterar a sequência.
            seed_rep = args.seed + combo_idx * 10_000_000 + rep
            rng = np.random.default_rng(seed_rep)

            d_nulo = rng.poisson(
                py[:, :, None] * taxa_nacional[None, :, :]
            ).astype(float)

            if not np.isfinite(d_nulo).all():
                raise RuntimeError(f"Simulação gerou valor não finito em {periodo}/{sexo_nome}, réplica {rep}.")

            r = original.shapley_variance(
                d_nulo, py, sexo, list(ind.GRUPOS_12), idade_inicial=1
            )
            phi = np.asarray(r["contributions"], dtype=float)
            V_nulo = float(r["variance_observed"])
            erro = float(r["closure_error"])

            if not np.isfinite(phi).all() or not np.isfinite(V_nulo):
                raise RuntimeError(f"Resultado não finito em {periodo}/{sexo_nome}, réplica {rep}.")

            linhas = []
            for k, grupo in enumerate(ind.GRUPOS_12):
                linhas.append({
                    "periodo": periodo,
                    "sexo": sexo_nome,
                    "rep": rep,
                    "grupo": grupo,
                    "phi_nulo_anos2": float(phi[k]),
                    "pct_da_variancia_observada": float(100 * phi[k] / V_obs),
                    "V_nulo": V_nulo,
                    "erro_fechamento": erro
                })
            escrever_replicacao(arquivo_raw, linhas)

            if pos % 10 == 0 or pos == len(faltam):
                decorrido = time.time() - t_combo
                print(
                    f"  {periodo}/{sexo_nome}: {pos}/{len(faltam)} novas "
                    f"({rep + 1}/{args.null_reps} índice); {decorrido/60:.1f} min.",
                    flush=True
                )

        print(
            f"  concluído {periodo}/{sexo_nome} em {(time.time()-t_combo)/60:.1f} min.",
            flush=True
        )

    # Resumo por grupo: distribuição nula, quantis e p empírico unilateral.
    obs_df = pd.DataFrame(observados)
    obs_df.to_csv(OUT / "01_CONTRIBUICOES_OBSERVADAS.csv", sep=";", index=False, encoding="utf-8-sig")

    raw_parts = []
    for periodo, sexo in combinacoes:
        sexo_nome = "homens" if sexo == 1 else "mulheres"
        arq = OUT / f"NULO_{nome_seguro(periodo)}_{sexo_nome}.csv"
        if not arq.exists():
            raise RuntimeError(f"Arquivo bruto ausente: {arq}")
        df = pd.read_csv(arq, sep=";")
        df = df[df["rep"] < args.null_reps].copy()
        raw_parts.append(df)

    raw = pd.concat(raw_parts, ignore_index=True)
    raw.to_csv(OUT / "02_SIMULACOES_NULAS_TODAS.csv", sep=";", index=False, encoding="utf-8-sig")

    resumo = []
    for o in observados:
        sub = raw[
            (raw.periodo == o["periodo"]) &
            (raw.sexo == o["sexo"]) &
            (raw.grupo == o["grupo"])
        ]["pct_da_variancia_observada"].to_numpy(float)
        if len(sub) < args.null_reps:
            raise RuntimeError(
                f"Simulações incompletas para {o['periodo']}/{o['sexo']}/{o['grupo']}: {len(sub)}."
            )
        obs_pct = o["pct_observado_de_V"]
        p_emp = (1 + int(np.sum(sub >= obs_pct))) / (len(sub) + 1)
        resumo.append({
            **o,
            "n_simulacoes_nulas": len(sub),
            "media_nula_pct": float(np.mean(sub)),
            "dp_nula_pct": float(np.std(sub, ddof=1)),
            "q95_nulo_pct": float(np.quantile(sub, 0.95)),
            "q99_nulo_pct": float(np.quantile(sub, 0.99)),
            "maximo_nulo_pct": float(np.max(sub)),
            "p_empirico_unilateral_nao_ajustado": float(p_emp)
        })

    resumo_df = pd.DataFrame(resumo)

    # Max-T global: em cada réplica, registra o maior valor positivo e o maior
    # valor absoluto entre as 144 contribuições. O máximo absoluto permite
    # avaliar contribuições positivas e negativas sob a hipótese nula global.
    max_por_rep = raw.groupby("rep")["pct_da_variancia_observada"].max()
    max_abs_por_rep = raw.groupby("rep")["pct_da_variancia_observada"].apply(
        lambda x: float(np.max(np.abs(x.to_numpy())))
    )
    if len(max_por_rep) != args.null_reps or len(max_abs_por_rep) != args.null_reps:
        raise RuntimeError(
            f"Não há {args.null_reps} réplicas completas para calcular o Max-T global; "
            f"foram encontradas {len(max_por_rep)}."
        )
    q95_max = float(max_por_rep.quantile(0.95))
    q99_max = float(max_por_rep.quantile(0.99))
    q95_abs = float(max_abs_por_rep.quantile(0.95))
    q99_abs = float(max_abs_por_rep.quantile(0.99))
    resumo_df["limite_global_maxT_positivo_q95_pct"] = q95_max
    resumo_df["limite_global_maxT_positivo_q99_pct"] = q99_max
    resumo_df["limite_global_maxT_absoluto_q95_pct"] = q95_abs
    resumo_df["limite_global_maxT_absoluto_q99_pct"] = q99_abs
    resumo_df["p_maxT_global_absoluto"] = resumo_df["pct_observado_de_V"].apply(
        lambda x: float((1 + int(np.sum(max_abs_por_rep.to_numpy() >= abs(x)))) / (len(max_abs_por_rep) + 1))
    )
    resumo_df["p_empirico_direcional"] = resumo_df.apply(
        lambda row: float(
            (1 + int(np.sum(
                raw[
                    (raw.periodo == row["periodo"]) &
                    (raw.sexo == row["sexo"]) &
                    (raw.grupo == row["grupo"])
                ]["pct_da_variancia_observada"].to_numpy() >= row["pct_observado_de_V"]
            ))) / (args.null_reps + 1)
        ) if row["pct_observado_de_V"] >= 0 else float(
            (1 + int(np.sum(
                raw[
                    (raw.periodo == row["periodo"]) &
                    (raw.sexo == row["sexo"]) &
                    (raw.grupo == row["grupo"])
                ]["pct_da_variancia_observada"].to_numpy() <= row["pct_observado_de_V"]
            ))) / (args.null_reps + 1)
        ),
        axis=1
    )

    resumo_df.to_csv(OUT / "03_RESUMO_CALIBRACAO_NULA.csv", sep=";", index=False, encoding="utf-8-sig")
    pd.DataFrame({
        "rep": max_por_rep.index.astype(int),
        "maximo_positivo_pct_nulo_entre_144": max_por_rep.values,
        "maximo_absoluto_pct_nulo_entre_144": max_abs_por_rep.reindex(max_por_rep.index).values
    }).to_csv(OUT / "04_DISTRIBUICAO_MAXT_GLOBAL.csv", sep=";", index=False, encoding="utf-8-sig")

    meta = {
        "data_execucao": datetime.now().isoformat(timespec="seconds"),
        "raiz": str(ROOT),
        "pasta_saida": str(OUT),
        "null_reps_por_combinacao": args.null_reps,
        "seed_base": args.seed,
        "periodos": list(ind.PERIODOS),
        "sexos": {"1": "homens", "2": "mulheres"},
        "microrregioes": len(codigos),
        "grupos": list(ind.GRUPOS_12),
        "idade_inicial": 1,
        "metodo": "Poisson paramétrico sob taxa nacional comum por idade e causa; Shapley exato em 4096 cenários",
        "limite_global_maxT_positivo_q95_pct": q95_max,
        "limite_global_maxT_positivo_q99_pct": q99_max,
        "limite_global_maxT_absoluto_q95_pct": q95_abs,
        "limite_global_maxT_absoluto_q99_pct": q99_abs,
        "tempo_total_minutos": round((time.time() - t_inicio) / 60, 2),
        "observacao": "O Max-T é calibrado sob a hipótese nula global; p_empirico_unilateral_nao_ajustado não controla multiplicidade."
    }
    (OUT / "05_METADADOS.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [
        "# Calibração do ruído — H10",
        "",
        f"- Data: {meta['data_execucao']}",
        f"- Simulações por combinação: {args.null_reps}",
        f"- Combinações: 12 (6 períodos × 2 sexos)",
        f"- Contribuições observadas comparadas: 144",
        f"- Max-T global positivo, percentil 95%: **{q95_max:.4f}% de V observada**",
        f"- Max-T global positivo, percentil 99%: **{q99_max:.4f}% de V observada**",
        f"- Max-T global absoluto, percentil 95%: **{q95_abs:.4f}% de V observada**",
        f"- Max-T global absoluto, percentil 99%: **{q99_abs:.4f}% de V observada**",
        f"- Tempo total: {meta['tempo_total_minutos']} minutos",
        "",
        "## Interpretação",
        "",
        "O Max-T é o percentil do maior valor positivo (ou do maior valor absoluto) gerado pelo ruído em cada réplica, considerando simultaneamente os 144 grupos/períodos/sexos. Ele substitui a leitura incorreta de uma única média de apenas 10 simulações como se fosse um limite de ruído.",
        "",
        "O p empírico direcional é específico de cada grupo e não ajusta multiplicidade. Para uma avaliação conservadora sob a hipótese nula global, consultar `p_maxT_global_absoluto`.",
        "",
        "## Arquivos",
        "",
        "- `01_CONTRIBUICOES_OBSERVADAS.csv`: contribuições reais H10.",
        "- `02_SIMULACOES_NULAS_TODAS.csv`: todas as simulações nulas.",
        "- `03_RESUMO_CALIBRACAO_NULA.csv`: médias, desvios, quantis e p-valores.",
        "- `04_DISTRIBUICAO_MAXT_GLOBAL.csv`: distribuição do máximo nulo global.",
        "- `NULO_*.csv`: arquivos brutos por período/sexo; servem como checkpoints.",
        "- `05_METADADOS.json`: parâmetros e rastreabilidade.",
        "",
        "## Limitações",
        "",
        "- A simulação é paramétrica e condicionada às taxas nacionais observadas e às exposições fornecidas.",
        "- Ela avalia ruído de contagem Poisson sob taxas territoriais iguais; não captura erro de classificação, sub-registro diferencial ou erro das exposições.",
        "- O Max-T controla a multiplicidade sob a hipótese nula global especificada, não resolve todos os problemas de inferência espacial.",
        "- Nenhum arquivo original é alterado."
    ]
    (OUT / "RELATORIO_CALIBRACAO_NULA.md").write_text("\n".join(md), encoding="utf-8")

    print("\n" + "=" * 72)
    print("CALIBRAÇÃO CONCLUÍDA")
    print(f"Max-T positivo global 95%: {q95_max:.4f}%")
    print(f"Max-T positivo global 99%: {q99_max:.4f}%")
    print(f"Max-T absoluto global 95%: {q95_abs:.4f}%")
    print(f"Max-T absoluto global 99%: {q99_abs:.4f}%")
    print("Relatório:", OUT / "RELATORIO_CALIBRACAO_NULA.md")
    print("Pasta:", OUT)
    print("=" * 72)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExecução interrompida pelo usuário. Os CSVs parciais foram preservados.")
        print("Para retomar, informe --resume com o caminho da pasta de saída.")
        raise
    except Exception:
        print("\nERRO NA AUDITORIA:")
        traceback.print_exc()
        raise
