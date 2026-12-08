"""
Projeto EXPVIDA (C:\\EXPVIDA) - publica a auditoria tecnica numa branch propria, sem tocar na main.

Cria a branch "auditoria-tecnica" a partir da branch atual, adiciona SO os quatro documentos da
auditoria, faz o commit e envia para o GitHub (vladimirsejas/EXPVIDA). Nao apaga nada.
"""
import os
import subprocess

PASTA = os.path.dirname(os.path.abspath(__file__))
RAMO = "auditoria-tecnica"
DOCS = ["AUDITORIA_TECNICA_EXPVIDA.md", "MAPA_PIPELINE_EXPVIDA.md", "AUDITORIA_DADOS_H10.md", "PENDENCIAS_EXPVIDA.md"]
MSG = ("Auditoria tecnica do EXPVIDA: inventario, mapa do pipeline, dados para a H10 e pendencias\n\n"
       "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\n"
       "Claude-Session: https://claude.ai/code/session_01BHsHXwHKV5kuqGTui3hX9Z")


def git(*args):
    r = subprocess.run(["git", *args], cwd=PASTA, capture_output=True, text=True)
    print("> git", " ".join(args))
    print((r.stdout + r.stderr).strip())
    return r.returncode


print("branch atual:")
git("branch", "--show-current")
if git("checkout", "-b", RAMO) != 0:
    git("checkout", RAMO)
git("add", *DOCS)
git("commit", "-m", MSG)
codigo = git("push", "-u", "origin", RAMO)
git("log", "--oneline", "-3")
print("\nPRONTO: auditoria enviada para a branch %s" % RAMO if codigo == 0 else "\nATENCAO: o envio falhou (veja acima)")
