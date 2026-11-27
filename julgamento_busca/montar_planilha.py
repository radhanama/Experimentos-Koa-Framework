# -*- coding: utf-8 -*-
"""Monta a planilha de julgamento da busca: 34 perguntas x os 3 primeiros de cada KB.

Cada linha é um par (pergunta, docente). A planilha não diz de qual KB o docente veio
(julgamento às cegas); a chave fica em chave.json. Dois juízes preenchem 0, 1 ou 2.
    python3 julgamento_busca/montar_planilha.py
"""
import json, os
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

AQUI = os.path.dirname(os.path.abspath(__file__))
DADOS = os.path.join(AQUI, "..", "dados")
E2E = [("prod", "e2e_prod.json", 0), ("25lite_padrao", "e2e_25lite_padrao.json", 0),
       ("25lite_top3", "e2e_25lite_top3.json", 0), ("31lite_central_nenhum", "e2e_31lite_central_nenhum.json", 0),
       ("gemma4e4b", "e2e_gemma4e4b.json", 0)]

texto = json.load(open(os.path.join(AQUI, "perguntas.json")))
pares, chave = {}, {}
for rot, arq, i in E2E:
    for r in json.load(open(os.path.join(DADOS, arq)))["rodadas"][i]["respostas"]:
        for pos, nome in enumerate(r["top"][:3], 1):
            pares.setdefault(r["id"], set()).add(nome)
            chave.setdefault(f'{r["id"]}|{nome}', {})[rot] = pos

wb = Workbook()
ws = wb.active
ws.title = "julgar"
ws.append(["id", "pergunta", "docente", "juiz 1 (0/1/2)", "juiz 2 (0/1/2)", "observação"])
for c in ws[1]:
    c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="DDDDDD")
dv = DataValidation(type="list", formula1='"0,1,2"', allow_blank=True)
ws.add_data_validation(dv)
n = 1
for qid in sorted(pares, key=lambda q: (q[0], int(q[1:]) if q[1:].isdigit() else 0)):
    for nome in sorted(pares[qid]):
        n += 1
        ws.append([qid, texto.get(qid, ""), nome, None, None, None])
        dv.add(f"D{n}"); dv.add(f"E{n}")
for col, w in zip("ABCDEF", (6, 70, 42, 14, 14, 40)):
    ws.column_dimensions[col].width = w
for row in ws.iter_rows(min_row=2, max_col=2):
    row[1].alignment = Alignment(wrap_text=True, vertical="top")
ws.freeze_panes = "A2"

wi = wb.create_sheet("instruções")
for linha in [
    "Para cada linha, julgue se o docente é uma resposta correta para a pergunta.",
    "2 = correto: o docente tem produção, orientação ou projeto claramente no tema pedido (e cumpre os filtros da pergunta).",
    "1 = parcial: tem relação com o tema, mas marginal, ou cumpre só parte da pergunta.",
    "0 = incorreto: não há evidência de que atue no tema, ou viola um filtro da pergunta.",
    "Fonte para conferir: o currículo Lattes público do docente. Não use o QuemPUC para decidir.",
    "Cada juiz preenche a sua coluna sem ver a do outro. As divergências são discutidas depois.",
    "A planilha não diz de qual configuração veio cada docente; a ordem é alfabética.",
]:
    wi.append([linha])
wi.column_dimensions["A"].width = 120

wb.save(os.path.join(AQUI, "julgamento_busca.xlsx"))
json.dump(chave, open(os.path.join(AQUI, "chave.json"), "w"), ensure_ascii=False, indent=1)
print(f"{len(pares)} perguntas, {n - 1} pares; sem texto: {[q for q in pares if not texto.get(q)]}")
