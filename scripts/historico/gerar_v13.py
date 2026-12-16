# -*- coding: utf-8 -*-
"""Gera a v13 das bases a partir da v12, sem alterar a v12.

Mudanças (valem para todas as bases, planilhas, GeoJSON, abas em CSV e dicionários):
  publico        -> só "Externo" / "Interno"
  camada         -> só o nome (sem número nem parênteses)
  bairro_padrao  -> coluna renomeada bairro_distrito, só com o nome (notas vão para status_bairro)
  usar_no_mapa   -> só "sim" / "não" (a precisão do ponto fica em precisao_padrao)

Rodar da raiz do projeto:  python scripts/gerar_v13.py
Precisa de: pip install openpyxl
"""
import csv
import json
import os
import re
import shutil
from collections import Counter

import openpyxl
from copy import copy

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, "dados")
PROC = os.path.join(D, "processados")
ORIG_MAPA = os.path.join(PROC, "por_mapa")
NOVO_MAPA = os.path.join(PROC, "por_mapa_v13")


# ---------- regras de limpeza ----------
def pub(v):
    return v.split(" (")[0].strip()


def cam(v):
    v = re.sub(r"^\d+\.\s*", "", v.strip())
    v = re.sub(r"\s*\(.*\)$", "", v)
    return "Online" if v.startswith("Online") else v


def uso(v):
    v = v.strip()
    return "" if not v else ("sim" if v.lower().startswith("sim") else "não")


NOTA_ARRAIAL = "distrito a confirmar"


def bairro(v):
    """Nome limpo do bairro/distrito. 'a confirmar' não é nome: vira vazio."""
    v = v.strip()
    if v == "a confirmar":
        return ""
    if v == "Bom Jesus do Norte (ES)":
        return v
    return re.sub(r"\s*\(.*\)$", "", v)


def nota_bairro(v):
    return NOTA_ARRAIAL if NOTA_ARRAIAL in v else ""


def status(st, bairro_antigo):
    n = nota_bairro(bairro_antigo)
    return f"{st}; {n}" if n and n not in st else st


# ---------- utilitários de arquivo ----------
def le_csv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f)
        return next(r), list(r)


def grava_csv(p, cab, linhas):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cab)
        w.writerows(linhas)


def transforma(cab, linhas):
    """Aplica as 4 regras a uma tabela (cabeçalhos em snake_case ou em português)."""
    idx = {c: i for i, c in enumerate(cab)}
    novo_cab = list(cab)
    ccol = {"publico": "publico", "Público": "publico", "camada": "camada",
            "usar_no_mapa": "uso", "bairro_padrao": "bairro", "Bairro": "bairro"}
    cols = {k: idx[c] for c, k in ccol.items() if c in idx}
    ib_status = idx.get("status_bairro")
    for c in ("bairro_padrao", "Bairro"):
        if c in idx:
            novo_cab[idx[c]] = "bairro_distrito" if c == "bairro_padrao" else "Bairro/distrito"
    for c in list(idx):
        if c in ("Externo (abre para a comunidade)", "Interno (comunidade escolar)"):
            novo_cab[idx[c]] = pub(c)
    out = []
    for r in linhas:
        r = list(r)
        if "bairro" in cols and ib_status is not None:
            r[ib_status] = status(r[ib_status], r[cols["bairro"]])
        if "publico" in cols: r[cols["publico"]] = pub(r[cols["publico"]])
        if "camada" in cols: r[cols["camada"]] = cam(r[cols["camada"]])
        if "uso" in cols: r[cols["uso"]] = uso(r[cols["uso"]])
        if "bairro" in cols: r[cols["bairro"]] = bairro(r[cols["bairro"]])
        out.append(r)
    return novo_cab, out


def transforma_geojson(src, dst):
    with open(src, encoding="utf-8") as f:
        g = json.load(f)
    for ft in g["features"]:
        p = ft["properties"]
        antigo = p.get("bairro_padrao", "")
        novo = {}
        for k, v in p.items():
            v = "" if v is None else v
            if k == "publico": v = pub(v)
            elif k == "camada": v = cam(v)
            elif k == "usar_no_mapa": v = uso(v)
            elif k == "status_bairro": v = status(v, antigo or "")
            elif k == "bairro_padrao":
                k, v = "bairro_distrito", bairro(v)
            novo[k] = v if v != "" else None
        ft["properties"] = novo
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(g, f, ensure_ascii=False)


# ---------- 1. base principal ----------
cab, linhas = le_csv(os.path.join(PROC, "atividades_base_principal_v12.csv"))
ncab, nlin = transforma(cab, linhas)
grava_csv(os.path.join(PROC, "atividades_base_principal_v13.csv"), ncab, nlin)
transforma_geojson(os.path.join(PROC, "atividades_base_principal_v12.geojson"),
                   os.path.join(PROC, "atividades_base_principal_v13.geojson"))

ic = {c: i for i, c in enumerate(ncab)}
cont_camada = Counter(r[ic["camada"]] for r in nlin)
cont_pub = Counter(r[ic["publico"]] for r in nlin)
cont_uso = Counter(r[ic["usar_no_mapa"]] for r in nlin)
n_bairro = sum(1 for r in nlin if r[ic["bairro_distrito"]])

# ---------- 2. bases por mapa (csv, geojson, abas) ----------
for nome in sorted(os.listdir(ORIG_MAPA)):
    src = os.path.join(ORIG_MAPA, nome)
    if os.path.isdir(src) or nome.endswith(".xlsx"):
        continue
    dst = os.path.join(NOVO_MAPA, nome)
    if nome.endswith(".geojson"):
        transforma_geojson(src, dst)
    else:
        c, l = le_csv(src)
        grava_csv(dst, *transforma(c, l))
for nome in sorted(os.listdir(os.path.join(ORIG_MAPA, "abas_csv"))):
    c, l = le_csv(os.path.join(ORIG_MAPA, "abas_csv", nome))
    grava_csv(os.path.join(NOVO_MAPA, "abas_csv", nome), *transforma(c, l))

# ---------- 3. planilha por mapa ----------
wb = openpyxl.load_workbook(os.path.join(ORIG_MAPA, "bases_por_mapa.xlsx"))
for ws in wb:
    cabs = [c.value for c in ws[1]]
    if "Bairro" not in cabs and "Público" not in cabs:
        continue
    cb = cabs.index("Bairro") + 1
    cp = cabs.index("Público") + 1
    ws.cell(1, cb).value = "Bairro/distrito"
    for r in range(2, ws.max_row + 1):
        ws.cell(r, cb).value = bairro(ws.cell(r, cb).value or "") or None
        ws.cell(r, cp).value = pub(ws.cell(r, cp).value or "")
os.makedirs(NOVO_MAPA, exist_ok=True)
wb.save(os.path.join(NOVO_MAPA, "bases_por_mapa.xlsx"))

# ---------- 4. dicionário (csv + xlsx) ----------
NOVA_DESC = {
    "publico": ("Público da atividade: Interno ou Externo.",
                "Externo; Interno"),
    "camada": ("Escala geográfica da atividade (ver aba Códigos).",
               "Bom Jesus do Itabapoana; Entorno; Sudeste; Brasil; Mundo; Online; Sem local informado"),
    "usar_no_mapa": ("sim ou não: se a linha tem coordenada e lugar específico, e portanto pode virar ponto no mapa. "
                     "A exatidão do ponto fica em precisao_padrao.",
                     "sim; não"),
    "bairro_padrao": ("Bairro ou distrito, só o nome. Campus = Lia Márcia (só para localizar o campus; não entra na "
                      "análise por bairro). Vazio fora da camada 1 e quando o local ainda está a confirmar "
                      "(ver status_bairro).",
                      "Lia Márcia; Centro; Rosal; Asa Branca; Laguinho"),
}
CODIGOS_CAMADA = {"Online / remoto": "Online"}
NOVOS_USO = [("usar_no_mapa", "sim", "Tem coordenada e lugar específico; entra no mapa. Veja a exatidão em precisao_padrao.", cont_uso["sim"]),
             ("usar_no_mapa", "não", "Sem coordenada ou sem local específico; fica só nas contagens.", cont_uso["não"])]


def ajusta_dicionario(linhas, cab):
    """Edita linhas da aba Dicionário (lista de listas, com cabeçalho já à parte)."""
    for r in linhas:
        k = r[0]
        if k in NOVA_DESC:
            r[2], r[4] = NOVA_DESC[k]
        if k == "bairro_padrao":
            r[0] = "bairro_distrito"
            r[5] = n_bairro
            r[6] = round(100 * n_bairro / len(nlin), 1)
    return linhas


def ajusta_codigos(linhas):
    out, visto = [], set()
    for r in linhas:
        col, val = r[0], r[1]
        if col == "camada":
            r[1] = cam(val)
        elif col == "publico":
            r[1] = pub(val)
        if col in ("camada", "publico"):
            r[3] = (cont_camada if col == "camada" else cont_pub)[r[1]]
        out.append(r)
    out.extend([list(map(str, x)) for x in NOVOS_USO])
    return out


# csv
dst_dic = os.path.join(D, "dicionario_csv_v13")
c, l = le_csv(os.path.join(D, "dicionario_csv", "dicionario.csv"))
grava_csv(os.path.join(dst_dic, "dicionario.csv"), c, ajusta_dicionario(l, c))
c, l = le_csv(os.path.join(D, "dicionario_csv", "codigos.csv"))
grava_csv(os.path.join(dst_dic, "codigos.csv"), c, ajusta_codigos(l))
shutil.copy(os.path.join(D, "dicionario_csv", "pendencias.csv"), os.path.join(dst_dic, "pendencias.csv"))

# xlsx
wb = openpyxl.load_workbook(os.path.join(D, "dicionario_de_dados_v12.xlsx"))
ws = wb["Dicionário"]
for r in range(2, ws.max_row + 1):
    k = ws.cell(r, 1).value
    if k in NOVA_DESC:
        ws.cell(r, 3).value, ws.cell(r, 5).value = NOVA_DESC[k]
    if k == "bairro_padrao":
        ws.cell(r, 1).value = "bairro_distrito"
        ws.cell(r, 6).value = n_bairro
        ws.cell(r, 7).value = round(100 * n_bairro / len(nlin), 1)
ws = wb["Códigos"]
for r in range(2, ws.max_row + 1):
    col, val = ws.cell(r, 1).value, ws.cell(r, 2).value or ""
    if col == "camada":
        ws.cell(r, 2).value = cam(val)
        ws.cell(r, 4).value = cont_camada[cam(val)]
    elif col == "publico":
        ws.cell(r, 2).value = pub(val)
        ws.cell(r, 4).value = cont_pub[pub(val)]
fim = ws.max_row
for i, linha in enumerate(NOVOS_USO, 1):
    for j, v in enumerate(linha, 1):
        c = ws.cell(fim + i, j, v)
        o = ws.cell(fim, j)
        c.font, c.alignment, c.border, c.fill = copy(o.font), copy(o.alignment), copy(o.border), copy(o.fill)
wb.save(os.path.join(D, "dicionario_de_dados_v13.xlsx"))

print("base principal v13:", len(nlin), "linhas")
print("camada:", dict(cont_camada))
print("publico:", dict(cont_pub))
print("usar_no_mapa:", dict(cont_uso))
print("com bairro_distrito:", n_bairro)
