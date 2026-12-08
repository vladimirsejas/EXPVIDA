"""
Projeto: EXPVIDA (C:\\EXPVIDA), investigacao infantil pos-covid.
Covariaveis por microrregiao/municipio para o artigo sobre excesso respiratorio infantil.

Etapas (todas leem o FTP ftp.datasus.gov.br, um arquivo por vez, sem gravar dados individuais):
  1 populacao   IBGE/POPSVS POPSBR{AA}.zip, 2015-2025 -> dados\\POP_MICRORREGIAO_ANO_FAIXA.csv
  2 equipes     CNES EP{UF}{AA}12.dbc, 2010-2025       -> dados\\CNES_EQUIPES_ANUAL.csv
                (ativa = DT_DESAT 900001 ou vazio; qualquer outro valor = desativada)
  3 leitos      CNES LT{UF}{AA}12.dbc, 2010-2025       -> dados\\CNES_LEITOS_ANUAL.csv
  4 obitos      SIM/CID10/DORES DO{UF}{AAAA}.dbc, 2015-2024, 0-14 anos -> dados\\SIM_INFANTIL_ANO.csv
  5 nascimentos SINASC DNRES DN{UF}{AAAA}.dbc, 2015-2024  -> dados\\SINASC_NASCIDOS_ANO.csv
  6 vacinas     PNI CPNI{UF}{AA}.dbf (cobertura por municipio) -> dados\\PNI_COBERTURA_ANO.csv

Grupos de causa (SIM, CAUSABAS) SE SOBREPOEM DE PROPOSITO: TODAS, J_TOTAL (J00-J99), J09_J18, J20_J22,
J40_J47, U07 (COVID), A00_B99 (infecciosas). Nunca some grupos como se fossem obitos independentes.
Idade do SIM: IDADE de 3 digitos; primeiro digito 0-3 (min/h/dias/meses) = menor de 1 ano, 4 = anos, 5 = 100+ anos,
9 = ignorada (mesma regra de brasil_expectativa._grupo_bytes do EXPVIDA). Codigos de municipio com 6 digitos.

Partes por arquivo em dados\\partes (prefixo COV_), log em dados\\LOG_COVARIAVEIS.txt, checkpoint em
dados\\CHECKPOINT_COVARIAVEIS.jsonl. Interrompivel: rodar de novo retoma sem refazer arquivos concluidos.

Uso:  C:\\Python314\\python.exe investigacao_infantil_pos_covid\\baixar_covariaveis_infantil.py --etapa 1
      (--etapa 1..6 ou all; --max N processa so os N primeiros arquivos pendentes; --relatorio so imprime)
"""
import argparse
import ftplib
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import tempfile
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor, FIRST_COMPLETED, wait
from datetime import datetime

sys.dont_write_bytecode = True

import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
EXPVIDA = os.path.dirname(BASE)
DADOS = os.path.join(BASE, "dados")
PARTES = os.path.join(DADOS, "partes")
LOG = os.path.join(DADOS, "LOG_COVARIAVEIS.txt")
CHECKPOINT = os.path.join(DADOS, "CHECKPOINT_COVARIAVEIS.jsonl")
TABELA_MICRO = os.path.join(EXPVIDA, "MUNICIPIO_MICRORREGIAO.csv")
MODULO_DBC = os.path.join(EXPVIDA, "inventario_sim_ac.py")
SERVIDOR = "ftp.datasus.gov.br"
UFS = ["AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS", "MT", "PA", "PB", "PE",
       "PI", "PR", "RJ", "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO"]
MIN_LIVRE_GB = 5.0
QUEDA_MAX_GB = 2.0
FAIXAS = ["menor_1", "1_4", "5_9", "10_14", "15_19"]
GRUPOS_CAUSA = ["TODAS", "J_TOTAL", "J09_J18", "J20_J22", "J40_J47", "U07", "A00_B99"]

SAIDAS = {
    1: os.path.join(DADOS, "POP_MICRORREGIAO_ANO_FAIXA.csv"),
    2: os.path.join(DADOS, "CNES_EQUIPES_ANUAL.csv"),
    3: os.path.join(DADOS, "CNES_LEITOS_ANUAL.csv"),
    4: os.path.join(DADOS, "SIM_INFANTIL_ANO.csv"),
    5: os.path.join(DADOS, "SINASC_NASCIDOS_ANO.csv"),
    6: os.path.join(DADOS, "PNI_COBERTURA_ANO.csv"),
}
DIC_EQP = os.path.join(DADOS, "CNES_TIPO_EQP_DICIONARIO.csv")
COLS_SAIDA = {
    1: ["ano", "microrregiao", "faixa_etaria", "pessoas"],
    2: ["ano", "municipio", "tipo_eqp", "ativa", "equipes"],
    3: ["ano", "municipio", "tp_leito", "codleito", "qt_exist", "qt_sus"],
    4: ["ano", "microrregiao", "faixa_etaria", "grupo_causa", "obitos"],
    5: ["ano", "microrregiao", "nascidos"],
    6: ["ano", "municipio", "imuno", "doses", "pop_alvo", "cobertura"],
}
CHAVES = {1: ["ano", "microrregiao", "faixa_etaria"], 2: ["ano", "municipio", "tipo_eqp", "ativa"],
          3: ["ano", "municipio", "tp_leito", "codleito"], 4: ["ano", "microrregiao", "faixa_etaria", "grupo_causa"],
          5: ["ano", "microrregiao"]}
VALORES = {1: ["pessoas"], 2: ["equipes"], 3: ["qt_exist", "qt_sus"], 4: ["obitos"], 5: ["nascidos"]}


def definir_etapa(e):
    if e == 1:
        return dict(dir="/dissemin/publicos/IBGE/POPSVS/",
                    tarefas=[("POP%d" % a, "POPSBR%02d.zip" % (a % 100), a, "-") for a in range(2015, 2026)])
    if e == 2:
        return dict(dir="/dissemin/publicos/CNES/200508_/Dados/EP/",
                    tarefas=[("EP%s%02d" % (u, a % 100), "EP%s%02d12.dbc" % (u, a % 100), a, u)
                             for a in range(2010, 2026) for u in UFS])
    if e == 3:
        return dict(dir="/dissemin/publicos/CNES/200508_/Dados/LT/",
                    tarefas=[("LT%s%02d" % (u, a % 100), "LT%s%02d12.dbc" % (u, a % 100), a, u)
                             for a in range(2010, 2026) for u in UFS])
    if e == 4:
        return dict(dir="/dissemin/publicos/SIM/CID10/DORES/",
                    tarefas=[("SIM%s%d" % (u, a), "DO%s%d.dbc" % (u, a), a, u) for a in range(2015, 2025) for u in UFS])
    if e == 5:
        return dict(dir="/dissemin/publicos/SINASC/1996_/Dados/DNRES/",
                    tarefas=[("SINASC%s%d" % (u, a), "DN%s%d.dbc" % (u, a), a, u) for a in range(2015, 2025) for u in UFS])
    if e == 6:
        return dict(dir="/dissemin/publicos/PNI/DADOS/",
                    tarefas=[("PNI%s%02d" % (u, a % 100), "CPNI%s%02d.dbf" % (u, a % 100), a, u)
                             for a in range(2015, 2020) for u in UFS])
    raise ValueError(e)


def _carregar_modulo_dbc():
    spec = importlib.util.spec_from_file_location("inventario_sim_ac", MODULO_DBC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


inv = _carregar_modulo_dbc()


def livre_gb():
    return shutil.disk_usage("C:\\").free / 1024 ** 3


def agora():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def caminho_parte(tid):
    return os.path.join(PARTES, "COV_%s.csv" % tid)


# ------------------------------------------------------------------ tabela municipio -> microrregiao
def carregar_micro():
    t = pd.read_csv(TABELA_MICRO, sep=";", dtype=str, keep_default_na=False)
    t = t[t["municipio"].str.fullmatch(r"\d{6}") & t["microrregiao"].str.fullmatch(r"\d{5}")]
    t = t[~t["microrregiao"].str.endswith("000")]
    if len(t) < 5000:
        raise SystemExit("PARADO: tabela de microrregioes com poucos municipios (%d)" % len(t))
    return dict(zip(t["municipio"], t["microrregiao"]))


MAPA = {}


def _init(mapa):
    global MAPA
    MAPA = mapa


# ------------------------------------------------------------------ leitura de DBF
def ler_campos(dbf, nomes, opcionais=()):
    n_reg, tam_cab, tam_reg, cols = inv.ler_dbf(dbf)
    pos = {c.upper(): (a, b) for c, a, b in cols}
    faltam = [c for c in nomes if c not in pos]
    if faltam:
        raise ValueError("colunas ausentes no DBF: %s (ha: %s)" % (",".join(faltam), ",".join(pos)))
    n = min(n_reg, (len(dbf) - tam_cab) // tam_reg)
    if n != n_reg:
        raise ValueError("DBF truncado: cabecalho diz %d registros, ha %d" % (n_reg, n))
    arr = np.frombuffer(dbf, dtype=np.uint8, count=n * tam_reg, offset=tam_cab).reshape(n, tam_reg)
    excl = pd.Series(arr[:, 0] == ord("*"))
    campos = {}
    for c in list(nomes) + [o for o in opcionais if o in pos]:
        a, b = pos[c]
        s = np.ascontiguousarray(arr[:, a:b]).view("S%d" % (b - a)).ravel()
        campos[c] = pd.Series(s).str.decode("latin-1").str.strip()
    return n, excl, campos, [o for o in opcionais if o not in pos]


def faixa_de_anos(anos):
    f = pd.cut(anos, bins=[-1, 0, 4, 9, 14, 19], labels=FAIXAS)
    return f.astype("object")


def inteiro_se_possivel(s):
    if len(s) and (s - s.round()).abs().max() < 1e-9:
        return s.round().astype("int64")
    return s.round(4)


def fechar(n, desc, agg, extra=None):
    st = {"lidos": int(n), "descartados": {k: int(v) for k, v in desc.items()}, "linhas_agregadas": int(len(agg))}
    st["mantidos"] = st["lidos"] - sum(st["descartados"].values())
    if extra:
        st.update(extra)
    return agg, st


# ------------------------------------------------------------------ trabalhadores por etapa
def w_pop(bruto, ano, uf):
    with zipfile.ZipFile(io.BytesIO(bruto)) as z:
        dbf = z.read(z.namelist()[0])
    n, excl, c, _ = ler_campos(dbf, ["COD_MUN", "ANO", "SEXO", "IDADE", "POP"])
    desc = {}
    vivo = ~excl
    desc["excluido_no_dbf"] = int(excl.sum())
    m = vivo & ~c["SEXO"].isin(["1", "2"]); desc["sexo_diferente_de_1_2"] = int(m.sum()); vivo &= ~m
    m = vivo & (c["ANO"] != str(ano)); desc["ano_diferente_do_arquivo"] = int(m.sum()); vivo &= ~m
    idade = pd.to_numeric(c["IDADE"].where(c["IDADE"].str.fullmatch(r"\d+"), None), errors="coerce")
    m = vivo & idade.isna(); desc["idade_invalida"] = int(m.sum()); vivo &= ~m
    m = vivo & (idade > 19); desc["idade_acima_19"] = int(m.sum()); vivo &= ~m
    pop = pd.to_numeric(c["POP"].str.replace(",", ".", regex=False), errors="coerce")
    m = vivo & pop.isna(); desc["pop_invalida"] = int(m.sum()); vivo &= ~m
    micro = c["COD_MUN"].str[:6].map(MAPA)
    m = vivo & micro.isna(); desc["sem_microrregiao"] = int(m.sum()); pop_sem = float(pop[m].sum()); vivo &= ~m
    df = pd.DataFrame({"microrregiao": micro[vivo], "faixa_etaria": faixa_de_anos(idade[vivo]), "pessoas": pop[vivo]})
    agg = df.groupby(["microrregiao", "faixa_etaria"], as_index=False)["pessoas"].sum()
    agg.insert(0, "ano", ano)
    agg["pessoas"] = inteiro_se_possivel(agg["pessoas"])
    return fechar(n, desc, agg, {"pop_sem_microrregiao": pop_sem})


def w_ep(bruto, ano, uf):
    dbf = inv.dbc_para_dbf(bruto)
    n, excl, c, ausentes = ler_campos(dbf, ["CODUFMUN", "TIPO_EQP"], ["DT_DESAT"])
    desc = {}
    vivo = ~excl
    desc["excluido_no_dbf"] = int(excl.sum())
    mun = c["CODUFMUN"].str[:6]
    m = vivo & ~mun.str.fullmatch(r"\d{6}"); desc["municipio_invalido"] = int(m.sum()); vivo &= ~m
    dt = c["DT_DESAT"] if "DT_DESAT" in c else pd.Series("", index=mun.index)
    ativa = dt.isin(["", "900001"]).astype("int64")
    df = pd.DataFrame({"municipio": mun[vivo], "tipo_eqp": c["TIPO_EQP"][vivo], "ativa": ativa[vivo]})
    agg = df.groupby(["municipio", "tipo_eqp", "ativa"], as_index=False).size().rename(columns={"size": "equipes"})
    agg.insert(0, "ano", ano)
    return fechar(n, desc, agg, {"colunas_ausentes": ausentes, "desativadas": int((ativa[vivo] == 0).sum())})


def w_lt(bruto, ano, uf):
    dbf = inv.dbc_para_dbf(bruto)
    n, excl, c, _ = ler_campos(dbf, ["CODUFMUN", "TP_LEITO", "CODLEITO", "QT_EXIST", "QT_SUS"])
    desc = {}
    vivo = ~excl
    desc["excluido_no_dbf"] = int(excl.sum())
    mun = c["CODUFMUN"].str[:6]
    m = vivo & ~mun.str.fullmatch(r"\d{6}"); desc["municipio_invalido"] = int(m.sum()); vivo &= ~m
    ex = pd.to_numeric(c["QT_EXIST"], errors="coerce")
    su = pd.to_numeric(c["QT_SUS"], errors="coerce")
    m = vivo & (ex.isna() | su.isna()); desc["quantidade_invalida"] = int(m.sum()); vivo &= ~m
    df = pd.DataFrame({"municipio": mun[vivo], "tp_leito": c["TP_LEITO"][vivo], "codleito": c["CODLEITO"][vivo],
                       "qt_exist": ex[vivo], "qt_sus": su[vivo]})
    agg = df.groupby(["municipio", "tp_leito", "codleito"], as_index=False)[["qt_exist", "qt_sus"]].sum()
    agg.insert(0, "ano", ano)
    agg[["qt_exist", "qt_sus"]] = agg[["qt_exist", "qt_sus"]].astype("int64")
    return fechar(n, desc, agg)


def w_sim(bruto, ano, uf):
    dbf = inv.dbc_para_dbf(bruto)
    n, excl, c, _ = ler_campos(dbf, ["CODMUNRES", "DTOBITO", "IDADE", "CAUSABAS", "TIPOBITO"])
    desc = {}
    vivo = ~excl
    desc["excluido_no_dbf"] = int(excl.sum())
    m = vivo & (c["TIPOBITO"] == "1"); desc["obito_fetal"] = int(m.sum()); vivo &= ~m
    ano_obito = pd.to_numeric(c["DTOBITO"].str[4:8].where(c["DTOBITO"].str.fullmatch(r"\d{8}"), None), errors="coerce")
    m = vivo & ~ano_obito.between(2015, 2024); desc["data_obito_invalida_ou_fora_2015_2024"] = int(m.sum()); vivo &= ~m
    s = c["IDADE"]
    ok3 = s.str.fullmatch(r"\d{3}")
    u = s.str[:1]
    v = pd.to_numeric(s.str[1:], errors="coerce")
    ign = ~ok3 | (u == "9")
    m = vivo & ign; desc["idade_ignorada_ou_invalida"] = int(m.sum()); vivo &= ~m
    anos = pd.Series(np.where(u == "4", v, np.where(u == "5", 100 + v, 0)), index=s.index)
    m = vivo & (anos > 14); desc["idade_acima_14"] = int(m.sum()); vivo &= ~m
    micro = c["CODMUNRES"].str[:6].map(MAPA)
    m = vivo & micro.isna(); desc["sem_microrregiao"] = int(m.sum()); vivo &= ~m
    cb = c["CAUSABAS"].str.upper()
    d3 = cb.str[:3]
    masc = {
        "TODAS": pd.Series(True, index=cb.index),
        "J_TOTAL": cb.str.startswith("J"),
        "J09_J18": d3.isin(["J%02d" % k for k in range(9, 19)]),
        "J20_J22": d3.isin(["J20", "J21", "J22"]),
        "J40_J47": d3.isin(["J%02d" % k for k in range(40, 48)]),
        "U07": cb.str.startswith("U07"),
        "A00_B99": cb.str[:1].isin(["A", "B"]),
    }
    base = pd.DataFrame({"ano": ano_obito[vivo].astype("int64"), "microrregiao": micro[vivo],
                         "faixa_etaria": faixa_de_anos(anos[vivo])})
    pedacos = []
    for g in GRUPOS_CAUSA:
        sub = base[masc[g][vivo].to_numpy()]
        if sub.empty:
            continue
        ag = sub.groupby(["ano", "microrregiao", "faixa_etaria"], as_index=False).size().rename(columns={"size": "obitos"})
        ag.insert(3, "grupo_causa", g)
        pedacos.append(ag)
    agg = pd.concat(pedacos, ignore_index=True) if pedacos else pd.DataFrame(columns=COLS_SAIDA[4])
    return fechar(n, desc, agg, {"idade_000": int((s == "000").sum()), "sem_causa": int((cb == "").sum())})


def w_sinasc(bruto, ano, uf):
    dbf = inv.dbc_para_dbf(bruto)
    n, excl, c, _ = ler_campos(dbf, ["CODMUNRES", "DTNASC"])
    desc = {}
    vivo = ~excl
    desc["excluido_no_dbf"] = int(excl.sum())
    a = pd.to_numeric(c["DTNASC"].str[4:8].where(c["DTNASC"].str.fullmatch(r"\d{8}"), None), errors="coerce")
    m = vivo & ~a.between(2015, 2024); desc["data_nasc_invalida_ou_fora_2015_2024"] = int(m.sum()); vivo &= ~m
    micro = c["CODMUNRES"].str[:6].map(MAPA)
    m = vivo & micro.isna(); desc["sem_microrregiao"] = int(m.sum()); vivo &= ~m
    df = pd.DataFrame({"ano": a[vivo].astype("int64"), "microrregiao": micro[vivo]})
    agg = df.groupby(["ano", "microrregiao"], as_index=False).size().rename(columns={"size": "nascidos"})
    return fechar(n, desc, agg)


def w_pni(bruto, ano, uf):
    n, excl, c, _ = ler_campos(bruto, ["ANO", "MUNIC", "IMUNO", "QT_DOSE", "POP", "COBERT"])
    desc = {}
    vivo = ~excl
    desc["excluido_no_dbf"] = int(excl.sum())
    m = vivo & ~c["MUNIC"].str.fullmatch(r"\d{6}"); desc["municipio_invalido"] = int(m.sum()); vivo &= ~m
    m = vivo & (c["ANO"] != str(ano)); desc["ano_diferente_do_arquivo"] = int(m.sum()); vivo &= ~m
    num = lambda col: pd.to_numeric(c[col].str.replace(",", ".", regex=False), errors="coerce")
    doses, pop, cob = num("QT_DOSE"), num("POP"), num("COBERT")
    df = pd.DataFrame({"ano": ano, "municipio": c["MUNIC"][vivo], "imuno": c["IMUNO"][vivo],
                       "doses": doses[vivo], "pop_alvo": pop[vivo], "cobertura": cob[vivo]})
    return fechar(n, desc, df.reset_index(drop=True))


TRABALHADORES = {1: w_pop, 2: w_ep, 3: w_lt, 4: w_sim, 5: w_sinasc, 6: w_pni}


def trabalhar(etapa, tid, bruto, ano, uf):
    t0 = time.time()
    agg, st = TRABALHADORES[etapa](bruto, ano, uf)
    st["segundos"] = round(time.time() - t0, 1)
    return tid, agg, st


# ------------------------------------------------------------------ FTP
class Ftp:
    def __init__(self, diretorio):
        self.dir = diretorio
        self.ftp = None

    def conn(self):
        if self.ftp is None:
            f = ftplib.FTP(SERVIDOR, timeout=180)
            f.login()
            f.set_pasv(True)
            f.voidcmd("TYPE I")
            f.cwd(self.dir)
            self.ftp = f
        return self.ftp

    def fechar(self):
        if self.ftp is not None:
            try:
                self.ftp.quit()
            except Exception:
                try:
                    self.ftp.close()
                except Exception:
                    pass
        self.ftp = None

    def tentar(self, fn, tentativas=4):
        ultimo = None
        for k in range(tentativas):
            try:
                return fn(self.conn())
            except ftplib.error_perm:
                raise
            except Exception as e:
                ultimo = e
                self.fechar()
                time.sleep(5 * (k + 1))
        raise ultimo

    def listar(self):
        linhas = []
        self.tentar(lambda f: f.retrlines("LIST", linhas.append))
        return {l.split()[-1].upper(): l.split()[-1] for l in linhas if l.strip() and "<DIR>" not in l}

    def tamanho(self, nome):
        try:
            return self.tentar(lambda f: f.size(nome))
        except ftplib.error_perm as e:
            if str(e).startswith("550"):
                return None
            raise

    def baixar(self, nome, destino):
        def _b(f):
            with open(destino, "wb") as arq:
                f.retrbinary("RETR " + nome, arq.write, blocksize=1 << 16)
        self.tentar(_b)


# ------------------------------------------------------------------ log e checkpoint
CAB_LOG = """LOG DE PROCESSAMENTO - COVARIAVEIS EXPVIDA (investigacao infantil pos-covid)
Criado em {data}. Etapas: 1 populacao POPSVS; 2 equipes CNES EP; 3 leitos CNES LT; 4 obitos SIM 0-14;
5 nascidos SINASC; 6 cobertura vacinal PNI. Municipios com 6 digitos; microrregiao via {tab}.
GRUPOS DE CAUSA (SIM) SE SOBREPOEM DE PROPOSITO: TODAS contem todos; J_TOTAL contem J09_J18, J20_J22 e J40_J47
(parcialmente); U07 e A00_B99 tambem se sobrepoem a TODAS. Nunca somar grupos como se fossem independentes.
Situacoes: concluido | indisponivel (nao existe no servidor) | falha
Colunas: data_hora | etapa | arquivo | situacao | lidos | mantidos | descartados | descartes_por_motivo | linhas | erro
"""


def _append(caminho, texto):
    with open(caminho, "a", encoding="utf-8") as f:
        f.write(texto)
        f.flush()
        os.fsync(f.fileno())


def iniciar_log():
    if not os.path.exists(LOG):
        with open(LOG, "w", encoding="utf-8") as f:
            f.write(CAB_LOG.format(data=agora(), tab=TABELA_MICRO))
            f.write("=" * 110 + "\n")


def registrar(etapa, tid, arquivo, situacao, st=None, erro=""):
    st = st or {}
    d = st.get("descartados", {})
    _append(LOG, " | ".join([agora(), str(etapa), arquivo, situacao, str(st.get("lidos", "")),
                             str(st.get("mantidos", "")), str(sum(d.values())) if d else "",
                             ",".join("%s=%d" % (k, v) for k, v in d.items() if v) if d else "",
                             str(st.get("linhas_agregadas", "")), erro.replace("\n", " ")[:500]]) + "\n")
    _append(CHECKPOINT, json.dumps({"etapa": etapa, "tid": tid, "arquivo": arquivo, "situacao": situacao,
                                    "data_hora": agora(), "stats": st, "erro": erro[:500]}, ensure_ascii=False) + "\n")


def ler_checkpoint():
    estado = {}
    if os.path.exists(CHECKPOINT):
        with open(CHECKPOINT, encoding="utf-8") as f:
            for l in f:
                try:
                    r = json.loads(l)
                except ValueError:
                    continue
                estado[(r["etapa"], r["tid"])] = r
    return estado


def log_concluidos():
    feitos = set()
    if os.path.exists(LOG):
        with open(LOG, encoding="utf-8") as f:
            for l in f:
                p = l.split(" | ")
                if len(p) >= 4 and p[3] == "concluido":
                    feitos.add((int(p[1]), p[2]))
    return feitos


def esta_concluido(etapa, tid, arquivo, estado, log_ok):
    r = estado.get((etapa, tid))
    return (r is not None and r["situacao"] == "concluido" and (etapa, r["arquivo"]) in log_ok
            and os.path.exists(caminho_parte(tid)))


def gravar_parte(tid, agg):
    destino = caminho_parte(tid)
    tmp = destino + ".tmp"
    agg.to_csv(tmp, sep=";", index=False, encoding="utf-8", lineterminator="\n")
    os.replace(tmp, destino)


class Pausa(Exception):
    pass


# ------------------------------------------------------------------ execucao de uma etapa
def processar(etapa, fila, ftp, nomes_servidor, base_livre, processos, rotulo):
    falhas = []
    tmpdir = tempfile.gettempdir()
    pendentes = {}
    pausa = []
    with ProcessPoolExecutor(max_workers=processos, initializer=_init, initargs=(carregar_micro(),)) as pool:
        def recolher(bloquear):
            if not pendentes:
                return
            prontos, _ = wait(list(pendentes), timeout=None if bloquear else 0, return_when=FIRST_COMPLETED)
            for fut in prontos:
                tid, arquivo = pendentes.pop(fut)
                try:
                    _, agg, st = fut.result()
                    gravar_parte(tid, agg)
                    registrar(etapa, tid, arquivo, "concluido", st)
                    print("  %s concluido: %d lidos, %d mantidos, %d linhas (%.0fs)" % (
                        arquivo, st["lidos"], st["mantidos"], st["linhas_agregadas"], st["segundos"]), flush=True)
                except Exception as e:
                    registrar(etapa, tid, arquivo, "falha", erro="%s: %s" % (type(e).__name__, e))
                    falhas.append((tid, arquivo))
                    print("  %s FALHA: %s" % (arquivo, e), flush=True)

        for i, (tid, arquivo, ano, uf) in enumerate(fila, 1):
            recolher(False)
            while len(pendentes) >= processos:
                recolher(True)
            livre = livre_gb()
            if livre < MIN_LIVRE_GB or livre < base_livre - QUEDA_MAX_GB:
                pausa.append("espaco livre %.2f GB (inicio da etapa %.2f GB)" % (livre, base_livre))
                break
            real = nomes_servidor.get(arquivo.upper())
            tmp = os.path.join(tmpdir, "expvida_cov_" + arquivo)
            try:
                tam = ftp.tamanho(real) if real else None
                if tam is None:
                    registrar(etapa, tid, arquivo, "indisponivel", erro="arquivo nao existe no servidor")
                    print("  %s indisponivel" % arquivo, flush=True)
                    continue
                print("[%s %d/%d] %s (%.1f MB) livre=%.1fGB" % (rotulo, i, len(fila), arquivo, tam / 1e6, livre), flush=True)
                try:
                    ftp.baixar(real, tmp)
                    with open(tmp, "rb") as f:
                        bruto = f.read()
                finally:
                    if os.path.exists(tmp):
                        os.remove(tmp)
                if len(bruto) != tam:
                    raise IOError("download incompleto: %d de %d bytes" % (len(bruto), tam))
                pendentes[pool.submit(trabalhar, etapa, tid, bruto, ano, uf)] = (tid, arquivo)
                del bruto
            except Exception as e:
                registrar(etapa, tid, arquivo, "falha", erro="%s: %s" % (type(e).__name__, e))
                falhas.append((tid, arquivo))
                print("  %s FALHA: %s" % (arquivo, e), flush=True)
        while pendentes:
            recolher(True)
    if pausa:
        raise Pausa(pausa[0])
    return falhas


def executar_etapa(etapa, processos, maximo):
    os.makedirs(PARTES, exist_ok=True)
    iniciar_log()
    d = definir_etapa(etapa)
    base_livre = livre_gb()
    print("=== ETAPA %d === livre em C: %.2f GB" % (etapa, base_livre), flush=True)
    if base_livre < MIN_LIVRE_GB:
        raise SystemExit("PARADO: menos de %.0f GB livres" % MIN_LIVRE_GB)
    ftp = Ftp(d["dir"])
    try:
        nomes = ftp.listar()
        estado, log_ok = ler_checkpoint(), log_concluidos()
        fila = [t for t in d["tarefas"] if not esta_concluido(etapa, t[0], t[1], estado, log_ok)]
        print("Arquivos previstos: %d; concluidos: %d; a processar: %d" % (
            len(d["tarefas"]), len(d["tarefas"]) - len(fila), len(fila)), flush=True)
        if maximo:
            fila = fila[:maximo]
        falhas = processar(etapa, fila, ftp, nomes, base_livre, processos, "1a")
        if falhas:
            print("Reprocessando uma vez %d arquivo(s) que falharam..." % len(falhas), flush=True)
            ftp.fechar()
            por_tid = {t[0]: t for t in d["tarefas"]}
            processar(etapa, [por_tid[tid] for tid, _ in falhas], ftp, nomes, base_livre, processos, "re")
    finally:
        ftp.fechar()
    if not maximo:
        reunir(etapa)


# ------------------------------------------------------------------ dicionarios
def parse_cnv(texto):
    """Linhas '  n  nome   codigo[,codigo]' -> {codigo: nome}."""
    out = {}
    for l in texto.splitlines():
        m = re.match(r"^\s*\d+\s+(.*?)\s{2,}([\d,]+)\s*$", l)
        if m:
            for cod in m.group(2).split(","):
                out.setdefault(cod.strip(), m.group(1).strip())
    return out


def baixar_texto(diretorio, nome):
    f = Ftp(diretorio)
    try:
        b = io.BytesIO()
        f.tentar(lambda x: x.retrbinary("RETR " + nome, b.write))
        return b.getvalue()
    finally:
        f.fechar()


def dicionario_tipo_eqp():
    if os.path.exists(DIC_EQP):
        return
    tmp = os.path.join(tempfile.gettempdir(), "expvida_cov_TAB_CNES.zip")
    ftp = Ftp("/dissemin/publicos/CNES/200508_/Auxiliar/")
    try:
        print("Baixando TAB_CNES.zip (dicionario CNES) para o temporario...", flush=True)
        ftp.baixar("TAB_CNES.zip", tmp)
        with zipfile.ZipFile(tmp) as z:
            alvo = [n for n in z.namelist() if re.search(r"tipoeqpc?\.cnv$", n, re.I)]
            if not alvo:
                print("AVISO: TIPOEQP.CNV nao encontrado no TAB_CNES.zip", flush=True)
                return
            alvo.sort(key=lambda n: (0 if n.lower().endswith("tipoeqpc.cnv") else 1))
            dic = parse_cnv(z.read(alvo[0]).decode("latin-1"))
        with open(DIC_EQP, "w", encoding="utf-8", newline="") as f:
            f.write("tipo_eqp;nome\n")
            for k in sorted(dic):
                f.write("%s;%s\n" % (k, dic[k]))
        print("Dicionario TIPO_EQP: %d codigos" % len(dic), flush=True)
    finally:
        ftp.fechar()
        if os.path.exists(tmp):
            os.remove(tmp)


# ------------------------------------------------------------------ consolidacao
def reunir(etapa):
    d = definir_etapa(etapa)
    estado, log_ok = ler_checkpoint(), log_concluidos()
    feitos = [t for t in d["tarefas"] if esta_concluido(etapa, t[0], t[1], estado, log_ok)]
    total, lote = None, []
    for k, t in enumerate(feitos, 1):
        lote.append(pd.read_csv(caminho_parte(t[0]), sep=";", dtype=str, keep_default_na=False))
        if len(lote) >= 200 or k == len(feitos):
            bloco = pd.concat(([total] if total is not None else []) + lote, ignore_index=True)
            if etapa in CHAVES:
                for v in VALORES[etapa]:
                    bloco[v] = pd.to_numeric(bloco[v])
                total = bloco.groupby(CHAVES[etapa], sort=False, as_index=False)[VALORES[etapa]].sum()
            else:
                total = bloco
            lote = []
    if total is None:
        total = pd.DataFrame(columns=COLS_SAIDA[etapa])
    if etapa == 6:
        nomes = parse_cnv(baixar_texto("/dissemin/publicos/PNI/AUXILIARES/", "COBIMUNO.CNV").decode("latin-1"))
        total["nome_imuno"] = total["imuno"].map(lambda x: nomes.get(str(int(x)) if x.isdigit() else x, "sem_nome_no_cnv"))
        total = total[["ano", "municipio", "imuno", "nome_imuno", "doses", "pop_alvo", "cobertura"]]
        total = total.sort_values(["ano", "municipio", "imuno"], kind="mergesort")
    else:
        total = total.sort_values(CHAVES[etapa], kind="mergesort")
        if etapa == 1:
            total["pessoas"] = inteiro_se_possivel(pd.to_numeric(total["pessoas"]))
    tmp = SAIDAS[etapa] + ".tmp"
    total.to_csv(tmp, sep=";", index=False, encoding="utf-8", lineterminator="\n")
    os.replace(tmp, SAIDAS[etapa])
    print("Etapa %d: %d partes reunidas -> %s (%d linhas, %.2f MB)" % (
        etapa, len(feitos), SAIDAS[etapa], len(total), os.path.getsize(SAIDAS[etapa]) / 1024 ** 2), flush=True)
    if etapa == 2:
        dicionario_tipo_eqp()


# ------------------------------------------------------------------ relatorio
def relatorio():
    estado = ler_checkpoint()
    out = ["=" * 70, "RELATORIO %s" % agora()]
    nome_etapa = {1: "Populacao (POPSVS)", 2: "Equipes CNES (EP)", 3: "Leitos CNES (LT)", 4: "Obitos SIM 0-14",
                  5: "Nascidos SINASC", 6: "Cobertura vacinal PNI"}
    for e in range(1, 7):
        d = definir_etapa(e)
        sit = {"concluido": [], "indisponivel": [], "falha": [], "pendente": []}
        for t in d["tarefas"]:
            r = estado.get((e, t[0]))
            s = r["situacao"] if r else "pendente"
            if s == "concluido" and not os.path.exists(caminho_parte(t[0])):
                s = "pendente"
            sit[s].append(t[1])
        out.append("")
        out.append("--- ETAPA %d: %s ---" % (e, nome_etapa[e]))
        anos = sorted({t[2] for t in d["tarefas"] if t[1] in sit["concluido"]})
        out.append("Anos obtidos: %s" % (", ".join(map(str, anos)) or "nenhum"))
        out.append("Arquivos previstos %d; concluidos %d; indisponiveis %d; falhos %d; pendentes %d" % (
            len(d["tarefas"]), len(sit["concluido"]), len(sit["indisponivel"]), len(sit["falha"]), len(sit["pendente"])))
        for k in ("indisponivel", "falha"):
            if sit[k]:
                out.append("%s: %s" % (k.capitalize(), ", ".join(sit[k])))
        if not os.path.exists(SAIDAS[e]):
            out.append("(saida ainda nao gerada)")
            continue
        df = pd.read_csv(SAIDAS[e], sep=";", dtype=str, keep_default_na=False)
        out.append("Saida %s: %d linhas, %.2f MB" % (SAIDAS[e], len(df), os.path.getsize(SAIDAS[e]) / 1024 ** 2))
        if e == 1:
            df["pessoas"] = pd.to_numeric(df["pessoas"])
            p = df[df["faixa_etaria"].isin(["menor_1", "1_4", "5_9", "10_14"])].groupby("ano")["pessoas"].sum()
            out.append("Populacao 0-14 anos, Brasil: " + "; ".join("%s=%d" % (a, v) for a, v in p.items()))
        if e == 2:
            df["equipes"] = pd.to_numeric(df["equipes"])
            a = df[df["ativa"] == "1"].groupby("ano")["equipes"].sum()
            x = df[df["ativa"] == "0"].groupby("ano")["equipes"].sum()
            out.append("Equipes ativas, Brasil (todos os TIPO_EQP): " + "; ".join("%s=%d" % (k, v) for k, v in a.items()))
            out.append("Equipes desativadas (registradas em dezembro): " + "; ".join("%s=%d" % (k, v) for k, v in x.items()))
            if os.path.exists(DIC_EQP):
                dic = dict(pd.read_csv(DIC_EQP, sep=";", dtype=str, keep_default_na=False).values)
            else:
                dic = {}
            cont = df.groupby("tipo_eqp")["equipes"].sum()
            out.append("Codigos TIPO_EQP encontrados (codigo = nome no CNES; total de linhas-equipe 2010-2025):")
            for k, v in cont.items():
                out.append("   %s = %s (%d)" % (k, dic.get(k, dic.get(k.lstrip("0"), "(sem nome no dicionario)")), v))
        if e == 3:
            for c in ("qt_exist", "qt_sus"):
                df[c] = pd.to_numeric(df[c])
            g = df.groupby("ano")[["qt_exist", "qt_sus"]].sum()
            out.append("Leitos existentes / SUS, Brasil: " + "; ".join("%s=%d/%d" % (a, r.qt_exist, r.qt_sus) for a, r in g.iterrows()))
        if e == 4:
            df["obitos"] = pd.to_numeric(df["obitos"])
            j = df[df["grupo_causa"] == "J_TOTAL"].groupby("ano")["obitos"].sum()
            out.append("Obitos J_TOTAL 0-14 anos por ano: " + "; ".join("%s=%d" % (a, v) for a, v in j.items()))
            s1 = int(j[[a for a in j.index if "2015" <= a <= "2019"]].sum())
            s2 = int(j[[a for a in j.index if "2022" <= a <= "2024"]].sum())
            out.append("Soma J_TOTAL 0-14: 2015-2019 = %d; 2022-2024 = %d" % (s1, s2))
            for g in GRUPOS_CAUSA:
                out.append("   total do grupo %s (2015-2024): %d" % (g, df[df["grupo_causa"] == g]["obitos"].sum()))
        if e == 5:
            df["nascidos"] = pd.to_numeric(df["nascidos"])
            n = df.groupby("ano")["nascidos"].sum()
            out.append("Nascidos vivos por ano: " + "; ".join("%s=%d" % (a, v) for a, v in n.items()))
        if e == 6:
            out.append("Imunobiologicos (codigo=nome): " + "; ".join(
                "%s=%s" % kv for kv in sorted(set(zip(df["imuno"], df["nome_imuno"])))))
    out.append("")
    out.append("Espaco livre final em C: %.2f GB" % livre_gb())
    texto = "\n".join(out)
    print(texto, flush=True)
    return texto


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--etapa", default="all")
    ap.add_argument("--max", type=int, default=0, help="processa so os N primeiros arquivos pendentes (teste)")
    ap.add_argument("--processos", type=int, default=3)
    ap.add_argument("--reunir", action="store_true", help="apenas reune as partes da etapa")
    ap.add_argument("--relatorio", action="store_true")
    a = ap.parse_args()
    os.makedirs(PARTES, exist_ok=True)
    if a.relatorio:
        relatorio()
        sys.exit(0)
    etapas = range(1, 7) if a.etapa == "all" else [int(a.etapa)]
    for e in etapas:
        try:
            if a.reunir:
                reunir(e)
            else:
                executar_etapa(e, max(1, a.processos), a.max)
        except Pausa as p:
            print("PAUSADO: %s. Nada foi apagado; rode de novo para retomar." % p, flush=True)
            sys.exit(3)
