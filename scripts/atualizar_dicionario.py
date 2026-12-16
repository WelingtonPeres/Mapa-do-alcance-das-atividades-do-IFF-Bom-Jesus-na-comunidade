# -*- coding: utf-8 -*-
"""Atualiza o dicionário em planilha e em CSV a partir das duas bases (Bom Jesus e fora).

Entrada:  dados/dicionario/dicionario_de_dados.xlsx  (textos e formatação; se não existir, usa a _v13)
          dados/processados/bom_jesus/atividades_bom_jesus.csv
          dados/processados/fora/atividades_fora.csv
Saída:    dados/dicionario/dicionario_de_dados.xlsx
          dados/dicionario/dicionario_csv/{dicionario,codigos,pendencias}.csv
As contagens são recalculadas; os textos novos estão neste arquivo.
Rodar da raiz do projeto:  python scripts/atualizar_dicionario.py
"""
import csv
import os
from copy import copy

import openpyxl
import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, "dados")
ler = lambda p: pd.read_csv(os.path.join(D, "processados", p), encoding="utf-8-sig", dtype=str).fillna("")
bj, fo = ler("bom_jesus/atividades_bom_jesus.csv"), ler("fora/atividades_fora.csv")
d = pd.concat([bj, fo], ignore_index=True)
N = len(d)

ENTRADA = os.path.join(D, "dicionario", "dicionario_de_dados.xlsx")
if not os.path.exists(ENTRADA):
    ENTRADA = os.path.join(D, "dicionario", "dicionario_de_dados_v13.xlsx")
wb = openpyxl.load_workbook(ENTRADA)


def copia_estilo(ws, de, para):
    for j in range(1, ws.max_column + 1):
        a, b = ws.cell(de, j), ws.cell(para, j)
        b.font, b.alignment, b.border, b.fill, b.number_format = (copy(a.font), copy(a.alignment), copy(a.border),
                                                                    copy(a.fill), a.number_format)


def pct(n, total=N):
    p = round(100 * n / total, 1)
    return int(p) if p == int(p) else p


# ---------- aba Dicionário ----------
ws = wb["Dicionário"]
NOTA = {
    "lat": " Vazia quando usar_no_mapa = não.",
    "lng": " Vazia quando usar_no_mapa = não.",
    "precisao": " Nas 63 linhas revisadas à mão aparece \"revisão manual\".",
    "precisao_padrao": " Fora de Bom Jesus é sempre o centro do município.",
}
for r in range(2, ws.max_row + 1):
    c = ws.cell(r, 1).value
    if c in d.columns:
        n = int((d[c] != "").sum())
        ws.cell(r, 6).value, ws.cell(r, 7).value = n, pct(n)
        if c in NOTA and NOTA[c] not in (ws.cell(r, 3).value or ""):
            ws.cell(r, 3).value = (ws.cell(r, 3).value or "") + NOTA[c]
NOVAS = [
    ("municipio", "categoria", "Só na base de Bom Jesus. Bom Jesus do Itabapoana ou Bom Jesus do Norte (ES), que a base trata como a mesma cidade.",
     "Classificação do projeto", "Bom Jesus do Itabapoana; Bom Jesus do Norte (ES)"),
    ("rua", "texto", "Só na base de Bom Jesus. Logradouro e número, apenas quando o endereço é claro. Vazio nos demais.",
     "Google Maps / OpenStreetMap / informado na revisão", "Av. Dário Vieira Borges, 235; Praça Governador Portela"),
    ("ponto_referencia", "texto", "Só na base de Bom Jesus. Nome do lugar, para quando o endereço não é claro.",
     "Notícia / revisão manual", "Campus Bom Jesus (IFF); Parque das Águas; Rio Itabapoana"),
]
ja = {ws.cell(r, 1).value for r in range(2, ws.max_row + 1)}
NOVAS = [x for x in NOVAS if x[0] not in ja]
fim = ws.max_row
for k, (col, tipo, desc, origem, ex) in enumerate(NOVAS, 1):
    copia_estilo(ws, fim, fim + k)
    n = int((bj[col] != "").sum())
    for j, v in enumerate((col, tipo, desc, origem, ex, n, pct(n)), 1):
        ws.cell(fim + k, j).value = v

# ---------- aba Códigos ----------
ws = wb["Códigos"]
SIGNIF = {
    ("precisao", "revisão manual"): "Local conferido à mão na revisão das 63 notícias sem lugar.",
    ("status_bairro", "confirmado (revisão manual)"): "Local conferido na notícia e ponto marcado à mão (Google Maps ou OpenStreetMap).",
    ("status_bairro", "distrito rural (ponto central); fora da malha de bairros; distrito a confirmar"):
        "Arraial Novo: o distrito ainda é incerto.",
    ("unidade_analise", "Campus – aberto à comunidade"): "Atividade no campus, aberta à comunidade.",
    ("unidade_analise", "Campus – interno"): "Atividade no campus, só para a comunidade escolar.",
    ("unidade_analise", "Local nomeado (fora do campus)"): "Lugar identificado em Bom Jesus; entra na análise por bairro.",
    ("unidade_analise", "Sem local informado"): "Bom Jesus, mas a notícia não diz onde; não vira ponto.",
    ("unidade_analise", "fora da camada 1"): "Atividade fora de Bom Jesus.",
    ("precisao_padrao", "endereço/ponto exato"): "Ponto do lugar (endereço, campus ou ponto marcado à mão).",
    ("precisao_padrao", "centro do município"): "Centro do município; é o padrão fora de Bom Jesus.",
    ("precisao_padrao", "centro do distrito"): "Centro do distrito rural.",
    ("precisao_padrao", "aproximada"): "Ponto aproximado: centro de bairro, área ou lugar sem endereço exato.",
    ("precisao_padrao", "sem coordenada"): "Sem ponto; lat e lng ficam vazios.",
    ("municipio", "Bom Jesus do Itabapoana"): "Município do campus.",
    ("municipio", "Bom Jesus do Norte (ES)"): "Cidade vizinha, tratada como a mesma.",
}
base_de = lambda col: bj if col == "municipio" else d
vistos = set()
for r in range(2, ws.max_row + 1):
    col, val = ws.cell(r, 1).value, ws.cell(r, 2).value
    vistos.add((col, val))
    ws.cell(r, 4).value = int((base_de(col)[col] == val).sum())
fim = ws.max_row
novas = []
for col in ("precisao", "status_bairro", "unidade_analise", "precisao_padrao", "municipio"):
    for val, n in base_de(col)[col].value_counts().items():
        if val and (col, val) not in vistos:
            novas.append((col, val, SIGNIF.get((col, val), ""), int(n)))
for k, linha in enumerate(novas, 1):
    copia_estilo(ws, fim, fim + k)
    for j, v in enumerate(linha, 1):
        ws.cell(fim + k, j).value = v

# ---------- aba Bairros IBGE ----------
ws = wb["Bairros IBGE"]
cont = bj.groupby("cd_bairro_ibge").size().to_dict()
for r in range(2, ws.max_row + 1):
    ws.cell(r, 5).value = int(cont.get(str(ws.cell(r, 1).value), 0))

# ---------- aba Pendências ----------
ws = wb["Pendências"]
st = bj.status_bairro.value_counts().to_dict()
n_cm = int((d.precisao_padrao == "centro do município").sum())
n_ap = int((d.precisao_padrao == "aproximada").sum())
n_osm = int((bj.base_endereco == "OpenStreetMap (conferir)").sum())
atual = {
    "Praça da Bíblia e Laguinho": st.get("pendente: bairro IBGE a definir com a malha", 0),
    "Lugares ainda a confirmar": st.get("pendente: local a confirmar", 0),
    "Arraial Novo": int(bj.status_bairro.str.contains("distrito a confirmar").sum()),
    "Bom Jesus do Norte-ES": int((bj.municipio == "Bom Jesus do Norte (ES)").sum()),
    "Códigos dos distritos": int(bj.status_bairro.str.startswith("distrito rural").sum()),
    "Classificação feita": N,
}
for r in range(2, ws.max_row + 1):
    t = ws.cell(r, 1).value or ""
    for ch, n in atual.items():
        if t.startswith(ch):
            ws.cell(r, 2).value = n
    if t.startswith("Coordenadas por município"):
        ws.cell(r, 1).value = f"Coordenadas por município ({n_cm}) e aproximadas ({n_ap})"
        ws.cell(r, 2).value = n_cm + n_ap
ja = {ws.cell(r, 1).value for r in range(2, ws.max_row + 1)}
fim = ws.max_row
extras = [
    ("Lugar de Bom Jesus nomeado e não localizado, ou notícia sem lugar (ISE-Faetec, Rotary e outras)",
     int((bj.unidade_analise == "Sem local informado").sum()), "Se aparecer o endereço, preencher lat/lng na base e trocar usar_no_mapa para sim"),
    ("Pontos tirados do OpenStreetMap, ainda sem conferência no Google Maps", n_osm, "Conferir no Google Maps e corrigir lat/lng se preciso"),
    ("Clube da 3ª Idade (A1251) marcado no campus por indicação manual; a notícia cita o clube", 1, "Conferir se a formatura foi mesmo no campus"),
]
extras = [x for x in extras if x[0] not in ja]
for k, linha in enumerate(extras, 1):
    copia_estilo(ws, fim, fim + k)
    for j, v in enumerate(linha, 1):
        ws.cell(fim + k, j).value = v

wb.save(os.path.join(D, "dicionario", "dicionario_de_dados.xlsx"))

# ---------- CSV ----------
pasta = os.path.join(D, "dicionario", "dicionario_csv")
os.makedirs(pasta, exist_ok=True)
for aba, arq in (("Dicionário", "dicionario"), ("Códigos", "codigos"), ("Pendências", "pendencias")):
    with open(os.path.join(pasta, arq + ".csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        for linha in wb[aba].iter_rows(values_only=True):
            w.writerow(["" if c is None else c for c in linha])
print("ok:", len(novas), "códigos novos;", "pontos OSM a conferir:", n_osm)
