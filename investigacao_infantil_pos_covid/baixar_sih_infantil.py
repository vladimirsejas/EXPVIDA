"""
Projeto: EXPVIDA (C:\\EXPVIDA), investigacao infantil pos-covid.
Base agregada de internacoes do SIH/SUS (arquivos RD) de 0 a 19 anos.

O que faz
  Para cada arquivo RD{UF}{AA}{MM}.dbc do FTP do DATASUS (/dissemin/publicos/SIHSUS/200801_/Dados/),
  de janeiro de 2008 ate o ultimo mes existente no servidor em 2026:
    1. confere individualmente se o arquivo existe (ausente = "indisponivel", nao "falha");
    2. baixa o .dbc para a pasta temporaria do Windows (um arquivo por vez; apagado logo apos a leitura,
       inclusive em caso de erro). O .dbf e descompactado apenas na memoria, nunca gravado em disco;
    3. le somente UF_ZI, MUNIC_RES, DT_INTER, IDADE, COD_IDADE, SEXO, DIAG_PRINC, MORTE, IDENT;
    4. mantem IDENT = 1 (AIH normal), DT_INTER entre 2008-01 e o fim do periodo, idade de 0 a 19 anos,
       e municipio de residencia com microrregiao conhecida;
    5. agrega por ano e mes de DT_INTER, microrregiao de residencia, sexo (codigo original),
       faixa etaria e grupo diagnostico; grava a parte em dados/partes/ (nome temporario -> renomeado).
  Ao final reune todas as partes, a partir de zero, em dados/SIH_INFANTIL_AGREGADO.csv.

Grupos diagnosticos (DIAG_PRINC, CID-10 sem ponto) SE SOBREPOEM DE PROPOSITO:
  TODAS   = qualquer diagnostico (contem todos os outros)
  J_TOTAL = qualquer codigo iniciado por J (contem os tres abaixo)
  J12_J18 = pneumonia; J20_J22 = bronquite e bronquiolite aguda; J45_J46 = asma
  Nunca some os grupos entre si como se fossem internacoes independentes.

Idade (dicionario SIH, campo COD_IDADE = unidade de IDADE):
  2 = dias, 3 = meses, 4 = anos, 5 = anos acima de 100 (IDADE + 100).
  Dias (0-365) e meses (0-11) -> menor de 1 ano. Anos: 0 -> menor de 1 ano; 1 a 19 preservados.
  Dias > 365, meses > 11, IDADE nao numerica ou COD_IDADE fora de {2,3,4,5} -> idade invalida (descartado).
  Anos >= 20 e COD_IDADE 5 -> fora da faixa 0-19 (descartado, contado a parte).

Como usar (PowerShell, na pasta C:\\EXPVIDA):
  C:\\Python314\\python.exe investigacao_infantil_pos_covid\\baixar_sih_infantil.py --teste
  C:\\Python314\\python.exe investigacao_infantil_pos_covid\\baixar_sih_infantil.py            (processa/retoma)
  C:\\Python314\\python.exe investigacao_infantil_pos_covid\\baixar_sih_infantil.py --reunir   (so reune e resume)
  Pode ser interrompido a qualquer momento (Ctrl+C); rodar de novo retoma sem refazer meses concluidos.

Descompactacao do .dbc: reaproveita, sem alterar, o leitor proprio do EXPVIDA (C:\\EXPVIDA\\inventario_sim_ac.py).
"""
import argparse
import ftplib
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import time
import traceback
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, FIRST_COMPLETED, wait
from datetime import datetime

sys.dont_write_bytecode = True  # nao grava .pyc em C:\EXPVIDA\__pycache__

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ caminhos e constantes
BASE = os.path.dirname(os.path.abspath(__file__))
EXPVIDA = os.path.dirname(BASE)
DADOS = os.path.join(BASE, "dados")
PARTES = os.path.join(DADOS, "partes")
LOG = os.path.join(DADOS, "LOG_PROCESSAMENTO_SIH.txt")
CHECKPOINT = os.path.join(DADOS, "CHECKPOINT_SIH.jsonl")
SAIDA = os.path.join(DADOS, "SIH_INFANTIL_AGREGADO.csv")
README = os.path.join(DADOS, "README_SIH_INFANTIL.md")
TABELA_MICRO = os.path.join(EXPVIDA, "MUNICIPIO_MICRORREGIAO.csv")
MODULO_DBC = os.path.join(EXPVIDA, "inventario_sim_ac.py")

SERVIDOR = "ftp.datasus.gov.br"
DIR_FTP = "/dissemin/publicos/SIHSUS/200801_/Dados/"
UFS = ["AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS", "MT", "PA", "PB", "PE",
       "PI", "PR", "RJ", "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO"]
ANO_INI = 2008
ANO_MAX = 2026
COLUNAS = ["UF_ZI", "MUNIC_RES", "DT_INTER", "IDADE", "COD_IDADE", "SEXO", "DIAG_PRINC", "MORTE", "IDENT"]
CHAVES = ["ano", "mes", "microrregiao", "sexo", "faixa_etaria", "grupo_diagnostico"]
GRUPOS = ["TODAS", "J_TOTAL", "J12_J18", "J20_J22", "J45_J46"]
FAIXAS = ["menor_1", "1_4", "5_9", "10_14", "15_19"]
MOTIVOS = ["excluido_no_dbf", "ident_diferente_de_1", "dt_inter_invalida", "dt_inter_antes_2008",
           "dt_inter_apos_fim_periodo", "idade_invalida", "idade_acima_19", "sem_microrregiao"]
SIGNIFICADO_COD_IDADE = {"0": "?", "1": "?", "2": "dias", "3": "meses", "4": "anos", "5": "anos (+100)"}
SIGNIFICADO_SEXO = {"1": "masculino", "3": "feminino", "0": "ignorado", "9": "ignorado", "2": "?(nao previsto)"}
SIGNIFICADO_IDENT = {"1": "AIH normal", "3": "AIH de continuacao", "5": "AIH de longa permanencia"}
MIN_LIVRE_GB = 5.0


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


# ------------------------------------------------------------------ tabela municipio -> microrregiao
def carregar_micro():
    if not os.path.exists(TABELA_MICRO):
        raise SystemExit("PARADO: tabela %s nao existe." % TABELA_MICRO)
    t = pd.read_csv(TABELA_MICRO, sep=";", dtype=str, keep_default_na=False)
    if not {"municipio", "microrregiao"} <= set(t.columns):
        raise SystemExit("PARADO: tabela %s sem colunas municipio/microrregiao." % TABELA_MICRO)
    t = t[t["municipio"].str.fullmatch(r"\d{6}") & t["microrregiao"].str.fullmatch(r"\d{5}")]
    t = t[~t["microrregiao"].str.endswith("000")]  # xx000 = municipio ignorado / exterior
    if len(t) < 5000:
        raise SystemExit("PARADO: tabela %s com poucos municipios validos (%d)." % (TABELA_MICRO, len(t)))
    return dict(zip(t["municipio"], t["microrregiao"]))


# ------------------------------------------------------------------ leitura e agregacao de um arquivo
def _col(arr, pos, nome):
    a, b = pos[nome]
    s = np.ascontiguousarray(arr[:, a:b]).view("S%d" % (b - a)).ravel()
    return pd.Series(s).str.decode("latin-1").str.strip()


def ler_campos(dbf):
    n_reg, tam_cab, tam_reg, cols = inv.ler_dbf(dbf)
    pos = {nome.upper(): (a, b) for nome, a, b in cols}
    faltam = [c for c in COLUNAS if c not in pos]
    if faltam:
        raise ValueError("colunas ausentes no DBF: %s" % ",".join(faltam))
    n = min(n_reg, (len(dbf) - tam_cab) // tam_reg)
    if n != n_reg:
        raise ValueError("DBF truncado: cabecalho diz %d registros, ha %d" % (n_reg, n))
    arr = np.frombuffer(dbf, dtype=np.uint8, count=n * tam_reg, offset=tam_cab).reshape(n, tam_reg)
    excluido = pd.Series(arr[:, 0] == ord("*"))
    campos = {c: _col(arr, pos, c) for c in COLUNAS}
    return n, excluido, campos


def classificar(n, excluido, c, mapa_micro, fim_ym):
    """Aplica filtros na ordem dos MOTIVOS; cada registro descartado conta em um unico motivo."""
    desc = Counter()
    vivo = ~excluido
    desc["excluido_no_dbf"] = int(excluido.sum())

    m = vivo & (c["IDENT"] != "1")
    desc["ident_diferente_de_1"] = int(m.sum())
    vivo &= ~m
    sexo_ident1 = Counter(c["SEXO"][vivo].replace("", "(branco)").value_counts().to_dict())
    codidade_ident1 = Counter(c["COD_IDADE"][vivo].replace("", "(branco)").value_counts().to_dict())

    dt = pd.to_numeric(c["DT_INTER"].where(c["DT_INTER"].str.fullmatch(r"\d{8}"), None), errors="coerce")
    ym = dt // 100
    mes = ym % 100
    dt_ok = dt.notna() & mes.between(1, 12)
    m = vivo & ~dt_ok
    desc["dt_inter_invalida"] = int(m.sum())
    vivo &= ~m
    m = vivo & (ym < ANO_INI * 100 + 1)
    desc["dt_inter_antes_2008"] = int(m.sum())
    vivo &= ~m
    m = vivo & (ym > fim_ym)
    desc["dt_inter_apos_fim_periodo"] = int(m.sum())
    vivo &= ~m

    cod = c["COD_IDADE"]
    idade = pd.to_numeric(c["IDADE"].where(c["IDADE"].str.fullmatch(r"\d+"), None), errors="coerce")
    faixa = pd.Series(pd.NA, index=cod.index, dtype="object")
    valida = pd.Series(False, index=cod.index)
    acima = pd.Series(False, index=cod.index)
    dias = (cod == "2") & idade.between(0, 365)
    meses = (cod == "3") & idade.between(0, 11)
    anos = (cod == "4") & idade.notna()
    faixa[dias | meses] = "menor_1"
    valida |= dias | meses
    for rot, a, b in [("menor_1", 0, 0), ("1_4", 1, 4), ("5_9", 5, 9), ("10_14", 10, 14), ("15_19", 15, 19)]:
        k = anos & idade.between(a, b)
        faixa[k] = rot
        valida |= k
    acima |= (anos & (idade >= 20) & (idade <= 130)) | ((cod == "5") & idade.notna())
    m = vivo & ~valida & ~acima
    desc["idade_invalida"] = int(m.sum())
    vivo &= ~m
    m = vivo & acima
    desc["idade_acima_19"] = int(m.sum())
    vivo &= ~m

    micro = c["MUNIC_RES"].str[:6].map(mapa_micro)
    m = vivo & micro.isna()
    desc["sem_microrregiao"] = int(m.sum())
    vivo &= ~m

    base = pd.DataFrame({
        "ano": (ym[vivo] // 100).astype("int64"),
        "mes": (ym[vivo] % 100).astype("int64"),
        "microrregiao": micro[vivo],
        "sexo": c["SEXO"][vivo],
        "faixa_etaria": faixa[vivo],
        "obito": (c["MORTE"][vivo] == "1").astype("int64"),
    })
    diag = c["DIAG_PRINC"][vivo].str.upper().str.replace(".", "", regex=False)
    d3 = diag.str[:3]
    mascaras = {
        "TODAS": pd.Series(True, index=diag.index),
        "J_TOTAL": diag.str.startswith("J"),
        "J12_J18": d3.isin(["J%02d" % k for k in range(12, 19)]),
        "J20_J22": d3.isin(["J20", "J21", "J22"]),
        "J45_J46": d3.isin(["J45", "J46"]),
    }
    pedacos = []
    for g in GRUPOS:
        sub = base[mascaras[g].to_numpy()]
        if sub.empty:
            continue
        ag = (sub.groupby(["ano", "mes", "microrregiao", "sexo", "faixa_etaria"], sort=True)
                 .agg(internacoes=("obito", "size"), obitos_hosp=("obito", "sum")).reset_index())
        ag.insert(5, "grupo_diagnostico", g)
        pedacos.append(ag)
    agg = pd.concat(pedacos, ignore_index=True) if pedacos else pd.DataFrame(columns=CHAVES + ["internacoes", "obitos_hosp"])
    stats = {
        "lidos": int(n),
        "mantidos": int(vivo.sum()),
        "descartados": {k: int(desc[k]) for k in MOTIVOS},
        "linhas_agregadas": int(len(agg)),
        "sexo_ident1": dict(sexo_ident1),
        "cod_idade_ident1": dict(codidade_ident1),
    }
    assert stats["mantidos"] + sum(stats["descartados"].values()) == stats["lidos"]
    return agg, stats


def trabalhar(nome, bruto, mapa_micro, fim_ym):
    """Executado num processo auxiliar: descompacta em memoria e agrega. Nada vai para o disco."""
    t0 = time.time()
    dbf = inv.dbc_para_dbf(bruto)
    del bruto
    n, excl, campos = ler_campos(dbf)
    del dbf
    agg, stats = classificar(n, excl, campos, mapa_micro, fim_ym)
    stats["segundos"] = round(time.time() - t0, 1)
    return nome, agg, stats


# ------------------------------------------------------------------ FTP
class Ftp:
    def __init__(self):
        self.ftp = None

    def conn(self):
        if self.ftp is None:
            f = ftplib.FTP(SERVIDOR, timeout=180)
            f.login()
            f.set_pasv(True)
            f.voidcmd("TYPE I")
            f.cwd(DIR_FTP)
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
            except Exception as e:  # conexao caiu: reconecta e tenta de novo
                ultimo = e
                self.fechar()
                time.sleep(5 * (k + 1))
        raise ultimo

    def listar_rd(self):
        linhas = []
        self.tentar(lambda f: f.retrlines("LIST", linhas.append))
        nomes = {}
        for l in linhas:
            nome = l.split()[-1]
            if re.fullmatch(r"RD[A-Z]{2}\d{4}\.dbc", nome, re.I):
                nomes[nome[:8].upper()] = nome
        return nomes

    def tamanho(self, nome):
        """Confere a existencia de um arquivo individualmente. None = nao existe."""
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
CAB_LOG = """LOG DE PROCESSAMENTO - SIH/SUS RD, internacoes de 0 a 19 anos (EXPVIDA, investigacao infantil pos-covid)
Criado em {data} por baixar_sih_infantil.py
Fonte: ftp://{srv}{dir} arquivos RD{{UF}}{{AA}}{{MM}}.dbc (27 UFs), jan/2008 ate o ultimo mes existente em 2026.
Filtros: IDENT = 1 (AIH normal); data = DT_INTER (mes da internacao, nunca a competencia);
         DT_INTER de 2008-01 ate o fim do periodo; idade 0-19 (COD_IDADE 2=dias, 3=meses, 4=anos, 5=anos+100);
         municipio de residencia (MUNIC_RES) com microrregiao na tabela {tab}.
SEXO mantido com o codigo original do SIH (1 = masculino, 3 = feminino; 0/9 = ignorado).
GRUPOS DIAGNOSTICOS SE SOBREPOEM DE PROPOSITO: TODAS contem todas as internacoes; J_TOTAL contem J12_J18,
J20_J22 e J45_J46. NUNCA somar grupos como se fossem internacoes independentes. Internacoes nao sao pessoas.
Motivos de descarte (cada registro conta em um so motivo, na ordem): {motivos}
Situacoes: concluido | indisponivel (arquivo nao existe no servidor) | falha
Colunas: data_hora | uf | ano | mes | arquivo | situacao | lidos | mantidos | descartados | descartes_por_motivo | linhas_agregadas | erro
"""


def iniciar_log():
    if not os.path.exists(LOG):
        with open(LOG, "w", encoding="utf-8") as f:
            f.write(CAB_LOG.format(data=agora(), srv=SERVIDOR, dir=DIR_FTP, tab=TABELA_MICRO,
                                   motivos=", ".join(MOTIVOS)))
            f.write("=" * 110 + "\n")


def _append(caminho, texto):
    with open(caminho, "a", encoding="utf-8") as f:
        f.write(texto)
        f.flush()
        os.fsync(f.fileno())


def registrar(chave, situacao, stats=None, erro=""):
    uf, ano, mes = chave
    nome = nome_arquivo(chave)
    st = stats or {}
    d = st.get("descartados", {})
    linha = " | ".join([
        agora(), uf, str(ano), "%02d" % mes, nome + ".dbc", situacao,
        str(st.get("lidos", "")), str(st.get("mantidos", "")),
        str(sum(d.values())) if d else "",
        ",".join("%s=%d" % (k, v) for k, v in d.items() if v) if d else "",
        str(st.get("linhas_agregadas", "")), erro.replace("\n", " ")[:500],
    ])
    _append(LOG, linha + "\n")
    _append(CHECKPOINT, json.dumps({"arquivo": nome, "uf": uf, "ano": ano, "mes": mes, "situacao": situacao,
                                    "data_hora": agora(), "stats": st, "erro": erro[:500]},
                                   ensure_ascii=False) + "\n")


def ler_checkpoint():
    estado = {}
    if os.path.exists(CHECKPOINT):
        with open(CHECKPOINT, encoding="utf-8") as f:
            for l in f:
                try:
                    r = json.loads(l)
                except ValueError:
                    continue  # linha incompleta de uma interrupcao: ignorada
                estado[r["arquivo"]] = r
    return estado


def concluidos_no_log():
    feitos = set()
    if os.path.exists(LOG):
        with open(LOG, encoding="utf-8") as f:
            for l in f:
                p = l.split(" | ")
                if len(p) >= 6 and p[5] == "concluido":
                    feitos.add(p[4][:8])
    return feitos


def nome_arquivo(chave):
    uf, ano, mes = chave
    return "RD%s%02d%02d" % (uf, ano % 100, mes)


def caminho_parte(chave):
    uf, ano, mes = chave
    return os.path.join(PARTES, "RD_%s_%d_%02d.csv" % (uf, ano, mes))


def concluido(chave, estado, log_ok):
    nome = nome_arquivo(chave)
    r = estado.get(nome)
    return (r is not None and r["situacao"] == "concluido" and nome in log_ok
            and os.path.exists(caminho_parte(chave)))


def gravar_parte(chave, agg):
    destino = caminho_parte(chave)
    tmp = destino + ".tmp"
    agg[CHAVES + ["internacoes", "obitos_hosp"]].to_csv(tmp, sep=";", index=False, encoding="utf-8",
                                                         lineterminator="\n")
    os.replace(tmp, destino)


# ------------------------------------------------------------------ ordem e periodo
def periodo_fim(nomes):
    meses = [(2000 + int(n[4:6]), int(n[6:8])) for n in nomes
             if ANO_INI <= 2000 + int(n[4:6]) <= ANO_MAX and 1 <= int(n[6:8]) <= 12]
    return max(meses)


def ordem(fim):
    anos = list(range(2015, fim[0] + 1)) + list(range(2014, ANO_INI - 1, -1))
    for ano in anos:
        for uf in UFS:
            for mes in range(1, 13):
                if (ano, mes) <= fim:
                    yield (uf, ano, mes)


# ------------------------------------------------------------------ execucao
def processar(fila, ftp, estado, mapa_micro, fim_ym, processos, rotulo):
    """Baixa um arquivo por vez (temporario apagado logo apos a leitura) e agrega em processos auxiliares."""
    falhas = []
    tmpdir = tempfile.gettempdir()
    pendentes = {}
    with ProcessPoolExecutor(max_workers=processos) as pool:
        def recolher(bloquear):
            if not pendentes:
                return
            prontos, _ = wait(list(pendentes), timeout=None if bloquear else 0, return_when=FIRST_COMPLETED)
            for fut in prontos:
                chave = pendentes.pop(fut)
                try:
                    _, agg, stats = fut.result()
                    gravar_parte(chave, agg)
                    registrar(chave, "concluido", stats)
                    print("  %s concluido: %d lidos, %d mantidos, %d linhas (%.0fs)" % (
                        nome_arquivo(chave), stats["lidos"], stats["mantidos"], stats["linhas_agregadas"],
                        stats["segundos"]), flush=True)
                except Exception as e:
                    registrar(chave, "falha", erro="%s: %s" % (type(e).__name__, e))
                    falhas.append(chave)
                    print("  %s FALHA: %s" % (nome_arquivo(chave), e), flush=True)

        for i, chave in enumerate(fila, 1):
            recolher(False)
            while len(pendentes) >= processos:
                recolher(True)
            if livre_gb() < MIN_LIVRE_GB:
                print("PARADO: menos de %.0f GB livres em C:." % MIN_LIVRE_GB, flush=True)
                break
            nome = nome_arquivo(chave)
            arq = nome + ".dbc"
            tmp = os.path.join(tmpdir, "expvida_sih_" + arq)
            try:
                tam = ftp.tamanho(arq)
                if tam is None:
                    registrar(chave, "indisponivel", erro="arquivo nao existe no servidor")
                    print("  %s indisponivel" % nome, flush=True)
                    continue
                print("[%s %d/%d] %s (%.1f MB) livre=%.1fGB" % (rotulo, i, len(fila), nome, tam / 1e6,
                                                                 livre_gb()), flush=True)
                try:
                    ftp.baixar(arq, tmp)
                    with open(tmp, "rb") as f:
                        bruto = f.read()
                finally:
                    if os.path.exists(tmp):
                        os.remove(tmp)
                if len(bruto) != tam:
                    raise IOError("download incompleto: %d de %d bytes" % (len(bruto), tam))
                pendentes[pool.submit(trabalhar, nome, bruto, mapa_micro, fim_ym)] = chave
                del bruto
            except Exception as e:
                registrar(chave, "falha", erro="%s: %s" % (type(e).__name__, e))
                falhas.append(chave)
                print("  %s FALHA: %s" % (nome, e), flush=True)
        while pendentes:
            recolher(True)
    return falhas


def executar(processos):
    os.makedirs(PARTES, exist_ok=True)
    iniciar_log()
    mapa_micro = carregar_micro()
    ftp = Ftp()
    try:
        nomes = ftp.listar_rd()
        fim = periodo_fim(nomes)
        fim_ym = fim[0] * 100 + fim[1]
        print("Periodo: %d-01 a %d-%02d. Livre em C: %.1f GB" % (ANO_INI, fim[0], fim[1], livre_gb()), flush=True)
        estado, log_ok = ler_checkpoint(), concluidos_no_log()
        todos = list(ordem(fim))
        fila = [c for c in todos if not concluido(c, estado, log_ok)]
        print("Arquivos no periodo: %d; ja concluidos: %d; a processar: %d" % (
            len(todos), len(todos) - len(fila), len(fila)), flush=True)
        falhas = processar(fila, ftp, estado, mapa_micro, fim_ym, processos, "1a")
        if falhas:
            print("Reprocessando uma vez %d arquivo(s) que falharam..." % len(falhas), flush=True)
            ftp.fechar()
            processar(falhas, ftp, estado, mapa_micro, fim_ym, processos, "re")
    finally:
        ftp.fechar()
    reunir(fim)


# ------------------------------------------------------------------ reunir e resumir
def reunir(fim=None):
    estado, log_ok = ler_checkpoint(), concluidos_no_log()
    if fim is None:
        fim = max((r["ano"], r["mes"]) for r in estado.values())
    todos = list(ordem(fim))
    feitos = [c for c in todos if concluido(c, estado, log_ok)]
    tipos = {"ano": "int64", "mes": "int64", "microrregiao": "str", "sexo": "str", "faixa_etaria": "str",
             "grupo_diagnostico": "str", "internacoes": "int64", "obitos_hosp": "int64"}
    total = None
    lote = []
    for k, chave in enumerate(feitos, 1):
        lote.append(pd.read_csv(caminho_parte(chave), sep=";", dtype=tipos, keep_default_na=False))
        if len(lote) >= 300 or k == len(feitos):
            bloco = pd.concat(([total] if total is not None else []) + lote, ignore_index=True)
            total = bloco.groupby(CHAVES, sort=False, as_index=False)[["internacoes", "obitos_hosp"]].sum()
            lote = []
    if total is None:
        total = pd.DataFrame({c: pd.Series(dtype=t) for c, t in tipos.items()})
    total = total.sort_values(CHAVES, kind="mergesort").reset_index(drop=True)
    tmp = SAIDA + ".tmp"
    total[CHAVES + ["internacoes", "obitos_hosp"]].to_csv(tmp, sep=";", index=False, encoding="utf-8",
                                                          lineterminator="\n")
    os.replace(tmp, SAIDA)
    escrever_readme(fim)
    resumo(total, todos, estado, log_ok, fim)


def escrever_readme(fim):
    texto = """# SIH_INFANTIL_AGREGADO.csv

Internacoes do SIH/SUS (arquivos RD do DATASUS) de 0 a 19 anos, jan/2008 a {a}-{m:02d} (mes de DT_INTER),
agregadas por microrregiao de residencia. Gerado por `baixar_sih_infantil.py` (pasta acima).

Separador `;`, UTF-8, com cabecalho. Leitura: `pd.read_csv(caminho, sep=";", dtype={{"microrregiao": str, "sexo": str}}, keep_default_na=False)`.

| coluna | significado |
|---|---|
| ano, mes | ano e mes de DT_INTER (data da internacao, nao a competencia) |
| microrregiao | codigo IBGE da microrregiao de residencia (MUNIC_RES via C:\\EXPVIDA\\MUNICIPIO_MICRORREGIAO.csv) |
| sexo | codigo original do SIH: 1 = masculino, 3 = feminino (0/9 = ignorado, se aparecer) |
| faixa_etaria | menor_1, 1_4, 5_9, 10_14, 15_19 (COD_IDADE 2=dias e 3=meses -> menor_1; 4=anos) |
| grupo_diagnostico | TODAS, J_TOTAL, J12_J18 (pneumonia), J20_J22 (bronquite/bronquiolite aguda), J45_J46 (asma) |
| internacoes | numero de AIH normais (IDENT = 1); internacoes nao sao pessoas |
| obitos_hosp | internacoes com MORTE = 1 |

**Os grupos se sobrepoem de proposito**: TODAS contem todas as internacoes e J_TOTAL contem os tres grupos J
especificos. Nunca some grupos diferentes como se fossem internacoes independentes; filtre um grupo por vez.

Excluidos: AIH de continuacao/longa permanencia (IDENT != 1), DT_INTER fora do periodo, idade invalida,
idade acima de 19 anos e municipio sem microrregiao. Contagens por arquivo em `LOG_PROCESSAMENTO_SIH.txt`.
Como o SIH e organizado pelo mes de processamento, os meses finais do periodo podem estar incompletos.
Partes por arquivo em `partes/`; estado da execucao em `CHECKPOINT_SIH.jsonl`.
""".format(a=fim[0], m=fim[1])
    with open(README, "w", encoding="utf-8") as f:
        f.write(texto)


def resumo(total, todos, estado, log_ok, fim):
    sit = {}
    for c in todos:
        r = estado.get(nome_arquivo(c))
        sit[c] = "concluido" if concluido(c, estado, log_ok) else (r["situacao"] if r else "pendente")
    cont = Counter(sit.values())
    desc = Counter()
    sexos, cods = Counter(), Counter()
    for c in todos:
        if sit[c] == "concluido":
            st = estado[nome_arquivo(c)]["stats"]
            desc.update(st["descartados"])
            sexos.update(st.get("sexo_ident1", {}))
            cods.update(st.get("cod_idade_ident1", {}))
    out = []
    out.append("=" * 70)
    out.append("RESUMO %s" % agora())
    out.append("Periodo: %d-01 a %d-%02d" % (ANO_INI, fim[0], fim[1]))
    out.append("Linhas de dados no CSV (sem cabecalho): %d" % len(total))
    out.append("")
    out.append("%-5s %14s %12s %14s %12s" % ("ano", "TODAS_intern", "TODAS_obit", "J_TOTAL_int", "J_TOTAL_obit"))
    for ano in range(ANO_INI, ANO_MAX + 1):
        t = total[(total["ano"] == ano) & (total["grupo_diagnostico"] == "TODAS")]
        j = total[(total["ano"] == ano) & (total["grupo_diagnostico"] == "J_TOTAL")]
        out.append("%-5d %14d %12d %14d %12d" % (ano, t["internacoes"].sum(), t["obitos_hosp"].sum(),
                                                 j["internacoes"].sum(), j["obitos_hosp"].sum()))
    out.append("")
    out.append("Arquivos mensais: %d no periodo; concluidos %d; falhos %d; indisponiveis %d; pendentes %d" % (
        len(todos), cont["concluido"], cont["falha"], cont["indisponivel"], cont["pendente"]))
    out.append("Falhos: %s" % (", ".join(nome_arquivo(c) for c in todos if sit[c] == "falha") or "nenhum"))
    out.append("Indisponiveis: %s" % (", ".join(nome_arquivo(c) for c in todos if sit[c] == "indisponivel") or "nenhum"))
    out.append("Pendentes: %s" % (", ".join(nome_arquivo(c) for c in todos if sit[c] == "pendente")[:2000] or "nenhum"))
    ufs_arq = sorted({c[0] for c in todos if sit[c] == "concluido"})
    ufs_res = sorted(total["microrregiao"].str[:2].unique()) if len(total) else []
    out.append("UFs com arquivos concluidos: %d; UFs de residencia (codigo IBGE) no CSV: %d" % (len(ufs_arq), len(ufs_res)))
    out.append("Descartes (arquivos concluidos): " + ", ".join("%s=%d" % (k, desc[k]) for k in MOTIVOS))
    out.append("  idade invalida: %d | data fora do periodo: %d (invalida %d, antes de 2008 %d, apos o fim %d) | sem microrregiao: %d" % (
        desc["idade_invalida"], desc["dt_inter_invalida"] + desc["dt_inter_antes_2008"] + desc["dt_inter_apos_fim_periodo"],
        desc["dt_inter_invalida"], desc["dt_inter_antes_2008"], desc["dt_inter_apos_fim_periodo"], desc["sem_microrregiao"]))
    out.append("SEXO (IDENT=1, todas as idades): " + ", ".join("%s=%d" % kv for kv in sorted(sexos.items())))
    out.append("COD_IDADE (IDENT=1): " + ", ".join("%s=%d" % kv for kv in sorted(cods.items())))
    for g in ["J12_J18", "J20_J22", "J45_J46"]:
        out.append("Internacoes %s: %d" % (g, total.loc[total["grupo_diagnostico"] == g, "internacoes"].sum()))
    out.append("Tamanho do CSV: %.2f MB" % (os.path.getsize(SAIDA) / 1024 ** 2))
    out.append("Arquivos: %s | %s | %s | %s | %s (%d partes)" % (SAIDA, LOG, CHECKPOINT, README, PARTES,
                                                                len([f for f in os.listdir(PARTES) if f.endswith(".csv")])))
    texto = "\n".join(out)
    print(texto, flush=True)
    _append(LOG, texto + "\n")


# ------------------------------------------------------------------ teste com um arquivo
def teste(nome="RDAC1501"):
    mapa_micro = carregar_micro()
    ftp = Ftp()
    tmp = os.path.join(tempfile.gettempdir(), "expvida_sih_teste_" + nome + ".dbc")
    try:
        tam = ftp.tamanho(nome + ".dbc")
        if tam is None:
            raise SystemExit("%s nao existe no servidor" % nome)
        t0 = time.time()
        ftp.baixar(nome + ".dbc", tmp)
        with open(tmp, "rb") as f:
            bruto = f.read()
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
        ftp.fechar()
    t1 = time.time()
    dbf = inv.dbc_para_dbf(bruto)
    t2 = time.time()
    n, excl, c = ler_campos(dbf)
    print("Arquivo %s: %.2f MB compactado, %.1f MB descompactado, %d registros" % (nome, len(bruto) / 1e6, len(dbf) / 1e6, n))
    print("Tempo: download %.1fs, descompactacao %.1fs (%.1f MB/s)" % (t1 - t0, t2 - t1, len(dbf) / 1e6 / max(t2 - t1, 1e-9)))
    for col, sig in [("IDENT", SIGNIFICADO_IDENT), ("COD_IDADE", SIGNIFICADO_COD_IDADE), ("SEXO", SIGNIFICADO_SEXO)]:
        print("\n%s:" % col)
        for v, q in c[col][~excl].value_counts().sort_index().items():
            print("  %-8s %8d  %s" % (repr(v), q, sig.get(v, "INESPERADO")))
    print("\nIDADE por COD_IDADE (min-max):")
    idade = pd.to_numeric(c["IDADE"], errors="coerce")
    for v in sorted(c["COD_IDADE"].unique()):
        s = idade[c["COD_IDADE"] == v]
        print("  COD_IDADE=%s: IDADE %s a %s" % (v, s.min(), s.max()))
    agg, stats = classificar(n, excl, c, mapa_micro, 209912)
    print("\nFiltros (sem limite superior de data no teste):", json.dumps(stats["descartados"]))
    print("Mantidos %d de %d; linhas agregadas %d" % (stats["mantidos"], stats["lidos"], stats["linhas_agregadas"]))
    print(agg.groupby("grupo_diagnostico")["internacoes"].sum().to_string())
    inesperado = (set(c["COD_IDADE"][~excl].unique()) - {"2", "3", "4", "5"},
                  set(c["SEXO"][~excl].unique()) - {"1", "3"})
    if any(inesperado):
        print("\nATENCAO: codigos inesperados COD_IDADE=%s SEXO=%s" % inesperado)
        return 2
    print("\nCodigos conforme o esperado.")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--teste", nargs="?", const="RDAC1501", help="testa um unico arquivo (padrao RDAC1501)")
    ap.add_argument("--reunir", action="store_true", help="apenas reune as partes concluidas e imprime o resumo")
    ap.add_argument("--processos", type=int, default=3, help="processos de descompactacao (padrao 3)")
    a = ap.parse_args()
    print("Espaco livre em C:: %.2f GB" % livre_gb(), flush=True)
    if livre_gb() < MIN_LIVRE_GB:
        raise SystemExit("PARADO: menos de %.0f GB livres em C:." % MIN_LIVRE_GB)
    if a.teste:
        sys.exit(teste(a.teste))
    os.makedirs(PARTES, exist_ok=True)
    if a.reunir:
        reunir()
    else:
        executar(max(1, a.processos))
