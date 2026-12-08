"""Gera tabelas/figuras revisadas, conferencia do manuscrito antigo, rastreabilidade e inventario.
Le somente CSV/MD existentes; escreve apenas em C:\\EXPVIDA\\ENTREGA_H10. Nao altera originais.
"""
import hashlib, os, re, sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = r"C:\EXPVIDA"
ENT = os.path.join(RAIZ, "ENTREGA_H10")
TF = os.path.join(ENT, "TABELAS_FIGURAS")
PER = ["2000-2004", "2005-2009", "2010-2014", "2015-2019", "2020-2021 pandemia", "2022-2024"]
PERL = ["2000–2004", "2005–2009", "2010–2014", "2015–2019", "2020–2021", "2022–2024"]
GRUPOS = ["agressoes_intervencao_legal", "intencao_indeterminada", "suicidio", "transporte", "externas_demais",
          "covid19", "infecciosas_sem_covid", "neoplasias", "circulatorias", "respiratorias",
          "mal_definidas_sem_causa", "demais_doencas"]
ROT = {"agressoes_intervencao_legal": "Agressões e intervenção legal", "intencao_indeterminada": "Intenção indeterminada",
       "suicidio": "Suicídio", "transporte": "Transporte", "externas_demais": "Demais causas externas",
       "covid19": "COVID-19", "infecciosas_sem_covid": "Infecciosas sem COVID-19", "neoplasias": "Neoplasias",
       "circulatorias": "Circulatórias", "respiratorias": "Respiratórias",
       "mal_definidas_sem_causa": "Mal definidas e sem causa", "demais_doencas": "Demais doenças"}


def rd(n):
    return pd.read_csv(os.path.join(TF, n), sep=";")


A5, A6, A7, A4, A4b = (rd("T_A5_contribuicoes_absolutas_e_percentuais.csv"), rd("T_A6_sensibilidade_ponderacao_e_agrupamento.csv"),
                       rd("T_A7_bootstrap_UF_intervalos.csv"), rd("T_A4_ruido_de_poisson_na_variancia.csv"),
                       rd("T_A4b_shapley_sob_hipotese_nula_so_ruido.csv"))

# ---------- 1. conferir tabelas do manuscrito antigo contra os CSV ----------
md = open(os.path.join(RAIZ, "MANUSCRITO_V0_2_2026-11-27.md"), encoding="utf-8").read()
inv_rot = {v: k for k, v in ROT.items()}
linhas_conf = []
bloco = None
for ln in md.splitlines():
    if ln.strip() == "**Homens**":
        bloco = "homens"
    elif ln.strip() == "**Mulheres**":
        bloco = "mulheres"
    elif ln.startswith("| ") and bloco and not ln.startswith("| Grupo") and not ln.startswith("|---"):
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if len(c) != 7:
            continue
        nome = c[0]
        if nome == "Variância observada":
            for j, p in enumerate(PER):
                v = float(c[1 + j].replace(",", "."))
                ref = A5[(A5.periodo == p) & (A5.sexo == bloco)].V0_anos2.iloc[0]
                linhas_conf.append((bloco, p, nome, v, round(ref, 2), abs(v - round(ref, 2)) < 0.006))
        elif nome in inv_rot:
            for j, p in enumerate(PER):
                v = float(c[1 + j].replace(",", "."))
                ref = A5[(A5.periodo == p) & (A5.sexo == bloco) & (A5.grupo == inv_rot[nome])].pct_da_variancia.iloc[0]
                linhas_conf.append((bloco, p, nome, v, round(ref, 2), abs(v - round(ref, 2)) < 0.006))
conf = pd.DataFrame(linhas_conf, columns=["sexo", "periodo", "linha", "valor_manuscrito_v0_2", "valor_recalculado_arredondado", "confere"])
conf.to_csv(os.path.join(TF, "T_A10_conferencia_tabela1_manuscrito_antigo.csv"), sep=";", index=False)
print("Tabela 1 antiga: celulas conferidas", len(conf), "divergentes", int((~conf.confere).sum()))

# ---------- 2. tabelas revisadas ----------
def fmt(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def tabela_pct(sexo):
    cab = ["Grupo de causa"] + PERL
    linhas = []
    for g in GRUPOS:
        row = [ROT[g]]
        for p in PER:
            a = A5[(A5.periodo == p) & (A5.sexo == sexo) & (A5.grupo == g)].iloc[0]
            b = A7[(A7.periodo == p) & (A7.sexo == sexo) & (A7.grupo == g)].iloc[0]
            if g == "covid19" and p != "2020-2021 pandemia" and p != "2022-2024":
                row.append("0")
            else:
                row.append(f"{fmt(a.pct_da_variancia)} [{fmt(b.pct_ic95_inf)}; {fmt(b.pct_ic95_sup)}]")
        linhas.append(row)
    row = ["Variância observada V (anos², IC95%)"]
    for p in PER:
        b = A7[(A7.periodo == p) & (A7.sexo == sexo) & (A7.grupo == "V0_variancia_observada")].iloc[0]
        row.append(f"{fmt(b.pct_ponto, 2)} [{fmt(b.pct_ic95_inf, 2)}; {fmt(b.pct_ic95_sup, 2)}]")
    linhas.append(row)
    return cab, linhas


def tabela_abs(sexo):
    cab = ["Grupo de causa"] + PERL
    linhas = []
    for g in GRUPOS:
        row = [ROT[g]]
        for p in PER:
            a = A5[(A5.periodo == p) & (A5.sexo == sexo) & (A5.grupo == g)].iloc[0]
            row.append(fmt(a.phi_anos2, 3))
        linhas.append(row)
    row = ["Soma = V (variância observada)"]
    for p in PER:
        a = A5[(A5.periodo == p) & (A5.sexo == sexo)].iloc[0]
        row.append(fmt(a.V0_anos2, 3))
    linhas.append(row)
    return cab, linhas


T1h, T1m = tabela_pct("homens"), tabela_pct("mulheres")
T2h, T2m = tabela_abs("homens"), tabela_abs("mulheres")

# sensibilidade a intenção indeterminada (arquivo original, homens)
S = pd.read_csv(os.path.join(RAIZ, "ARTIGO_TABELA2_SENSIBILIDADE_V2.csv"), sep=";")

# ruído
T4 = A4.copy()

# robustez (agressões homens e mulheres; ponderada; fundidas) e e0 vs e1
A2 = rd("T_A2_e0_80_versus_e1_80.csv")

# ---------- 3. figuras revisadas ----------
cor = {"agressoes_intervencao_legal": "#b3261e", "circulatorias": "#1f4e79", "neoplasias": "#6a8caf",
       "demais_doencas": "#8a8a8a", "transporte": "#e08a1e", "mal_definidas_sem_causa": "#2e7d32"}
fig, ax = plt.subplots(2, 2, figsize=(11, 7.5), sharex=True)
x = np.arange(6)
for i, sexo in enumerate(["homens", "mulheres"]):
    for g, c in cor.items():
        y = [A5[(A5.periodo == p) & (A5.sexo == sexo) & (A5.grupo == g)].phi_anos2.iloc[0] for p in PER]
        ax[0, i].plot(x, y, marker="o", color=c, label=ROT[g], lw=1.6)
        yp = [A5[(A5.periodo == p) & (A5.sexo == sexo) & (A5.grupo == g)].pct_da_variancia.iloc[0] for p in PER]
        ax[1, i].plot(x, yp, marker="o", color=c, lw=1.6)
    v = [A5[(A5.periodo == p) & (A5.sexo == sexo)].V0_anos2.iloc[0] for p in PER]
    ax[0, i].plot(x, v, color="black", ls="--", lw=1.2, label="V (variância total)")
    ax[0, i].set_title(("Homens" if sexo == "homens" else "Mulheres") + " — contribuição absoluta (anos²)")
    ax[1, i].set_title(("Homens" if sexo == "homens" else "Mulheres") + " — contribuição relativa (% de V)")
    ax[1, i].axhline(0, color="#999", lw=0.8)
    ax[1, i].set_xticks(x, PERL, rotation=30, ha="right")
    for a_ in (ax[0, i], ax[1, i]):
        a_.grid(alpha=0.25)
ax[0, 0].legend(fontsize=8, frameon=False)
fig.suptitle("Figura 1. Contribuições de Shapley para a variância territorial de e1-80: valores absolutos e relativos", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(TF, "F_R1_absoluto_versus_relativo.png"), dpi=170)
plt.close(fig)

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for i, sexo in enumerate(["homens", "mulheres"]):
    g = "agressoes_intervencao_legal"
    b = A7[(A7.grupo == g) & (A7.sexo == sexo)].set_index("periodo").loc[PER]
    ax[i].errorbar(x, b.pct_ponto, yerr=[b.pct_ponto - b.pct_ic95_inf, b.pct_ic95_sup - b.pct_ponto], fmt="o-", color="#b3261e", capsize=3)
    ax[i].set_xticks(x, PERL, rotation=30, ha="right")
    ax[i].set_title(("Homens" if sexo == "homens" else "Mulheres") + " — agressões, % de V (IC95% bootstrap por UF)")
    ax[i].grid(alpha=0.25)
fig.suptitle("Figura 2. Contribuição relativa de agressões e intervenção legal com intervalos de bootstrap por UF (B=200)", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(TF, "F_R2_agressoes_com_IC.png"), dpi=170)
plt.close(fig)

# ---------- 4. rastreabilidade (valores citados no texto) ----------
reg = []


def R(rid, desc, valor, arq, local):
    reg.append(dict(id=rid, descricao=desc, valor=valor, arquivo_fonte=arq, localizacao=local))


def pct(p, s, g):
    return A5[(A5.periodo == p) & (A5.sexo == s) & (A5.grupo == g)].pct_da_variancia.iloc[0]


def ab(p, s, g):
    return A5[(A5.periodo == p) & (A5.sexo == s) & (A5.grupo == g)].phi_anos2.iloc[0]


for s in ["homens", "mulheres"]:
    for p in PER:
        R(f"V_{s}_{p}", f"Variância observada V de e1-80, {s}, {p} (anos²)", round(A5[(A5.periodo == p) & (A5.sexo == s)].V0_anos2.iloc[0], 6),
          "TABELAS_FIGURAS/T_A5 (recalculo independente = H10_RESULTADOS_V2.csv, dif. máx 0)", "V0_anos2")
        for g in GRUPOS:
            R(f"phi_{s}_{p}_{g}", f"Contribuição Shapley absoluta (anos²), {s}, {p}, {g}", round(ab(p, s, g), 6),
              "TABELAS_FIGURAS/T_A5_contribuicoes_absolutas_e_percentuais.csv", "phi_anos2")
            R(f"pct_{s}_{p}_{g}", f"Contribuição relativa (% de V), {s}, {p}, {g}", round(pct(p, s, g), 4),
              "TABELAS_FIGURAS/T_A5_contribuicoes_absolutas_e_percentuais.csv", "pct_da_variancia")
for _, r in A7.iterrows():
    R(f"ic_{r.sexo}_{r.periodo}_{r.grupo}", f"IC95% bootstrap por UF (B=200, semente 20261205): {r.grupo}, {r.sexo}, {r.periodo}",
      f"{r.pct_ic95_inf:.4f};{r.pct_ic95_sup:.4f}", "TABELAS_FIGURAS/T_A7_bootstrap_UF_intervalos.csv", "pct_ic95_inf;pct_ic95_sup")
for _, r in A4.iterrows():
    R(f"ruido_{r.sexo}_{r.periodo}", f"Fração de V atribuível a ruído de Poisson, {r.sexo}, {r.periodo}", round(r.fracao_ruido_de_V, 6),
      "TABELAS_FIGURAS/T_A4_ruido_de_poisson_na_variancia.csv", "fracao_ruido_de_V")
for _, r in S.iterrows():
    for f in ["fracao_0.0", "fracao_0.5", "fracao_1.0"]:
        R(f"sens_homens_{r.periodo}_{f}", f"Agressões, % de V, homens, {r.periodo}, {f}", round(r[f], 4), "ARTIGO_TABELA2_SENSIBILIDADE_V2.csv (original) = H10_RESULTADOS_V2.csv", f)
regdf = pd.DataFrame(reg)
regdf.to_csv(os.path.join(ENT, "RASTREABILIDADE_RESULTADOS.csv"), sep=";", index=False, encoding="utf-8-sig")
print("rastreabilidade:", len(regdf), "linhas")

# ---------- 5. inventario ----------
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


import datetime
orig = ["h10_shapley.py", "rodar_h10.py", "test_h10_shapley.py", "test_classificacao_causas.py", "divergencia_modelo.py",
        "tabelas_figuras_artigo.py", "MANUSCRITO_V0_2_2026-11-27.md", "ESPECIFICACAO_H10_SHAPLEY_VARIANCIA_TERRITORIAL_2026-11-27.md",
        "DECISOES_METODO_H10_2026-11-27.md", "EXECUCAO_LOCAL_FECHAMENTO_CLAUDE_2026-11-27.md", "CAUSAS_OBITOS_2015_2019_V2.csv",
        "CAUSAS_OBITOS_OUTROS_PERIODOS_V2.csv", "CAUSAS_QUALIDADE_V2.csv", "CAUSAS_QUALIDADE_OUTROS_V2.csv",
        "CAUSAS_CONFERENCIA_PERIODOS_V2.csv", "H10_RESULTADOS_V2.csv", "H10_DIAGNOSTICOS_V2.csv", "ARTIGO_TABELA1_H10_V2.csv",
        "ARTIGO_TABELA2_SENSIBILIDADE_V2.csv", "ARTIGO_TABELA3_TAU_HOMICIDIO_V2.csv", "ARTIGO_TABELA4_COVID_V2.csv",
        "MUNICIPIO_MICRORREGIAO.csv", "BRASIL_taxas_por_idade.csv", "REFERENCIAS_CONFERIDAS_2026-11-27.md",
        "AUDITORIA_INDEPENDENTE_CHATGPT_2026-11-27.md", "AUDITORIA_COMPLEMENTAR_IMPLEMENTACAO_2026-11-27.md"]
rows = []
for n in orig:
    p = os.path.join(RAIZ, n)
    if os.path.exists(p):
        st = os.stat(p)
        rows.append(("original (somente leitura)", n, st.st_size, datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M"), sha(p)))
    else:
        rows.append(("original (NÃO ENCONTRADO)", n, 0, "", ""))
for d, _, fs in os.walk(ENT):
    for n in sorted(fs):
        p = os.path.join(d, n)
        if n in ("INVENTARIO_ARQUIVOS.md",):
            continue
        st = os.stat(p)
        rows.append(("criado nesta auditoria", os.path.relpath(p, ENT), st.st_size, datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M"), sha(p)))
with open(os.path.join(ENT, "INVENTARIO_ARQUIVOS.md"), "w", encoding="utf-8") as f:
    f.write("# Inventário de arquivos — auditoria H10\n\nGerado por `CODIGO_VALIDACAO/gerar_entrega.py` em " + datetime.datetime.now().strftime("%Y-%m-%d %H:%M") + ".\n")
    f.write("Os hashes SHA-256 dos originais permitem confirmar que não foram alterados (comparar com uma segunda execução).\n\n")
    f.write("| Situação | Arquivo | Bytes | Modificado | SHA-256 |\n|---|---|---:|---|---|\n")
    for r in rows:
        f.write(f"| {r[0]} | `{r[1]}` | {r[2]:,} | {r[3]} | `{r[4][:16]}…` |\n".replace(",", "."))
    f.write("\nDependências: h10_shapley.py ← rodar_h10.py → H10_RESULTADOS_V2.csv / H10_DIAGNOSTICOS_V2.csv; "
            "entradas: CAUSAS_*_V2.csv, BRASIL_taxas_por_idade.csv, MUNICIPIO_MICRORREGIAO.csv. "
            "Auditoria: h10_independente.py → testes_h10_auditoria.py, analises_auditoria.py → TABELAS_FIGURAS/T_A*; gerar_entrega.py → T_A10, F_R*, rastreabilidade.\n")
print("inventario:", len(rows))

# exporta blocos para o gerador do manuscrito
import pickle
pickle.dump(dict(T1h=T1h, T1m=T1m, T2h=T2h, T2m=T2m), open(os.path.join(TF, "_blocos_tabelas.pkl"), "wb"))
