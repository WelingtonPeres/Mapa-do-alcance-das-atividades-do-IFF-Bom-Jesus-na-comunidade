# -*- coding: utf-8 -*-
"""Junta todos os dados de Bom Jesus do Itabapoana (camada 1) numa base só.

Entrada:  dados/processados/atividades_base_principal_v13.csv
Saída:    dados/processados/por_mapa_v13/mapa1_bom_jesus.csv / .geojson
          e a aba "Mapa 1 - Bom Jesus" em bases_por_mapa.xlsx
Rodar da raiz do projeto:  python scripts/base_bom_jesus.py
"""
import csv, json, os
import openpyxl

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC = os.path.join(RAIZ, "dados", "processados")
SAIDA = os.path.join(PROC, "por_mapa_v13")
COLS = ["id_atividade", "data", "ano", "tipo", "publico", "titulo", "unidade_analise", "local_nome",
        "bairro_distrito", "status_bairro", "precisao_padrao", "usar_no_mapa", "link_noticia", "lat", "lng"]

with open(os.path.join(PROC, "atividades_base_principal_v13.csv"), encoding="utf-8-sig", newline="") as f:
    linhas = [r for r in csv.DictReader(f) if r["camada"] == "Bom Jesus do Itabapoana"]
linhas.sort(key=lambda r: (r["data"] or "", r["id_atividade"]), reverse=True)

with open(os.path.join(SAIDA, "mapa1_bom_jesus.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(COLS)
    w.writerows([[r[c] for c in COLS] for r in linhas])

feats = []
for r in linhas:
    if r["usar_no_mapa"] != "sim":
        continue
    props = {c: (r[c] or None) for c in COLS if c not in ("lat", "lng")}
    props["ano"] = int(r["ano"]) if r["ano"] else None
    feats.append({"type": "Feature", "properties": props,
                  "geometry": {"type": "Point", "coordinates": [float(r["lng"]), float(r["lat"])]}})
with open(os.path.join(SAIDA, "mapa1_bom_jesus.geojson"), "w", encoding="utf-8") as f:
    json.dump({"type": "FeatureCollection", "features": feats}, f, ensure_ascii=False)

# planilha: troca as abas "Mapa 1 - Bairros" e "Campus (todas as atividades)" por uma só
p = os.path.join(SAIDA, "bases_por_mapa.xlsx")
wb = openpyxl.load_workbook(p)
modelo = wb["Mapa 1 - Bairros"]
larg = {k: v.width for k, v in modelo.column_dimensions.items()}
for nome in ("Mapa 1 - Bairros", "Campus (todas as atividades)"):
    del wb[nome]
ws = wb.create_sheet("Mapa 1 - Bom Jesus", 0)
ws.append(COLS)
for r in linhas:
    ws.append([int(r[c]) if c == "ano" and r[c] else (float(r[c]) if c in ("lat", "lng") and r[c] else (r[c] or None)) for c in COLS])
for c in ws[1]:
    c.font = openpyxl.styles.Font(bold=True)
ws.freeze_panes = "A2"
ws.auto_filter.ref = ws.dimensions
wb.save(p)
print(len(linhas), "linhas;", len(feats), "pontos")
