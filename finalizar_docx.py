# -*- coding: utf-8 -*-
"""md -> docx (pandoc) e formatacao das tabelas (python-docx): fonte 8 pt, espacamento simples, larguras e filetes."""
import io, re, subprocess, sys
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
REF = '/mnt/user-data/uploads/0fc500a6-Artigo2_REBEP_novo_anonimo.docx'
TOP = ['Resumo', 'Abstract', 'Resumen', 'Introdução', 'Métodos', 'Resultados', 'Discussão', 'Considerações finais', 'Referências', 'Material suplementar']
SUB = ['Fontes de dados', 'Grupos de causas de morte', 'Correção do sub-registro e versões da análise', 'Medidas', 'Decomposição', 'Medidas de desigualdade territorial',
       'Verificação do efeito das causas mal definidas', 'Validação', 'Uso de ferramentas de inteligência artificial', 'Validação e escolha da correção',
       'Desigualdade entre as grandes regiões, 2000–2024', 'Esperança de vida e dispersão da idade à morte em 2008 e 2018', 'Decomposição da esperança de vida ao nascer, 2008–2018',
       'Decomposição da dispersão da idade à morte, 2008–2018', 'Pandemia e período posterior']
def prep(src, dst):
    out = []
    for i, ln in enumerate(io.open(src, encoding='utf-8').read().split('\n')):
        if ln in TOP: out.append('# ' + ln)
        elif ln in SUB: out.append('## ' + ln)
        elif re.match(r'^(TABELA|GRÁFICO|QUADRO) \d?S?\d? –', ln) or ln.startswith(('GRÁFICO', 'TABELA', 'QUADRO')) and ' – ' in ln[:14]: out.append('**' + ln + '**')
        else: out.append(ln)
    io.open(dst, 'w', encoding='utf-8').write('\n'.join(out))
def borda(cell, **kw):
    tcPr = cell._tc.get_or_add_tcPr(); b = tcPr.find(qn('w:tcBorders'))
    if b is None: b = OxmlElement('w:tcBorders'); tcPr.append(b)
    for k in ('top', 'bottom'):
        if kw.get(k):
            e = OxmlElement('w:' + k); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '6'); e.set(qn('w:color'), '000000'); b.append(e)
def formata(path):
    d = Document(path)
    for t in d.tables:
        n = len(t.columns); t.autofit = False
        primeira = {7: 2.25 if t.rows[0].cells[0].text.strip().startswith('Grupos') else 1.2, 8: 1.0, 5: 1.7}.get(n, 1.6)
        resto = (6.3 - primeira) / (n - 1)
        # remove larguras de grade antigas
        grid = t._tbl.tblGrid
        for gc, w in zip(grid.findall(qn('w:gridCol')), [primeira] + [resto] * (n - 1)): gc.set(qn('w:w'), str(int(w * 1440)))
        tblPr = t._tbl.tblPr; lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); tblPr.append(lay)
        for ri, r in enumerate(t.rows):
            if ri == 0:
                trPr = r._tr.get_or_add_trPr(); h = OxmlElement('w:tblHeader'); trPr.append(h)
            for ci, c in enumerate(r.cells):
                c.width = Inches(primeira if ci == 0 else resto)
                for p in c.paragraphs:
                    pf = p.paragraph_format; pf.space_before = Pt(0); pf.space_after = Pt(0); pf.line_spacing = 1.0
                    for run in p.runs: run.font.size = Pt(8)
                if ri == 0: borda(c, top=True, bottom=True)
                if ri == len(t.rows) - 1: borda(c, bottom=True)
    d.save(path)
if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    prep(src, '_tmp.md')
    subprocess.run(['pandoc', '_tmp.md', '-f', 'markdown+pipe_tables+tex_math_dollars', '-o', dst, '--reference-doc=' + REF, '--resource-path=.'], check=True)
    formata(dst); print('ok', dst)
