# -*- coding: utf-8 -*-
"""Separa a base principal v13 em duas, aplicando a revisão manual das 63 notícias sem lugar.

  atividades_bom_jesus_v14  tudo de Bom Jesus do Itabapoana e Bom Jesus do Norte (ES)
                            = colunas da v13 + municipio, rua, ponto_referencia
  atividades_fora_v14       todo o resto, mesma estrutura da v13; o ponto é sempre
                            o centro do município (sem bairro, rua ou lugar)

Entradas:  dados/arquivo/atividades_base_principal_v13.csv
           dados/conferencia/conferir_sem_lugar_analisado.csv
           dados/conferencia/conferir_locais_sem_coordenada.csv  (pontos do Google Maps)
           dados/conferencia/pontos_informados.csv  (outros pontos do Google Maps)
O Rio Itabapoana conta como parte do campus (decisão do projeto).
Saídas:    dados/processados/bom_jesus/atividades_bom_jesus.csv / .geojson
           dados/processados/fora/atividades_fora.csv / .geojson
           dados/processados/fora/fora_entorno | fora_sudeste | fora_brasil | fora_mundo .geojson
A v13 não está mais na pasta. Para rodar de novo, restaure-a do git:
    git show e7bfad5:dados/arquivo/atividades_base_principal_v13.csv  (salvar em dados/arquivo/)
Rodar da raiz do projeto:  python scripts/separar_bom_jesus.py
"""
import csv
import json
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, "dados")
PROC = os.path.join(D, "processados")
BJ = "Bom Jesus do Itabapoana"
NORTE = "Bom Jesus do Norte (ES)"


def le(*caminho):
    with open(os.path.join(D, *caminho), encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        return r.fieldnames, [{k: (v or "") for k, v in l.items()} for l in r]


cab, base = le("arquivo", "atividades_base_principal_v13.csv")
_, ana = le("conferencia", "conferir_sem_lugar_analisado.csv")
_, loc = le("conferencia", "conferir_locais_sem_coordenada.csv")
_, pontos = le("conferencia", "pontos_informados.csv")
PONTOS = {p["id_atividade"]: (p["lat"], p["lng"]) for p in pontos}
ana = {a["id_atividade"]: a for a in ana}

# Notícias que falam de Bom Jesus mas não dizem o lugar: continuam na base de Bom Jesus
# (grupo C), em vez de irem para "Sem local informado".
FICA_EM_BJ = {"A0795", "A0797", "A1072", "A1252"}

# Fora de Bom Jesus: o ponto é o centro do município (nome usado na base, UF quando ambíguo)
MUN = {"A0974": "Itaperuna", "A0990": "Campos dos Goytacazes", "A1240": "Campos dos Goytacazes",
       "A0054": "Campos dos Goytacazes", "A0164": "Campos dos Goytacazes", "A0688": "Campos dos Goytacazes",
       "A0689": "Campos dos Goytacazes", "A0694": "Campos dos Goytacazes", "A0703": "Campos dos Goytacazes",
       "A0992": "Guarapari (ES)", "A0088": "Caxambu (MG)", "A0102": "Joinville (SC)", "A0104": "Belo Horizonte",
       "A0714": "Rio de Janeiro", "A0080": "Natal", "A0555": "Venda Nova do Imigrante",
       "A0718": "Venda Nova do Imigrante"}

# Rua/endereço obtidos na revisão (OpenStreetMap, ou informado por você no caso do CineMais)
RUA = {"A0165": "Rua Buarque Nazaret, 151", "A0579": "Avenida Governador Roberto Silveira, 68",
       "A0777": "Rua Quinze de Novembro", "A0790": "Praça Governador Portela", "A0047": "Praça Governador Portela",
       "A1014": "Rua Tenente José Teixeira, 155", "A1168": "Avenida Olímpica",
       "A0964": "Rua Presidente Arthur da Costa e Silva, 247", "A1031": "Rua Aristides Figueiredo, 962",
       "A0087": "Beco da Coruja, 110"}
FONTE_RUA = {"A0165": "informado na revisão manual"}

# Pontos que você mandou pelo Google Maps. "IFF" no lugar das coordenadas = ponto do campus.
# Áreas (morro, APA, feira) entram como aproximadas; o resto, como ponto exato.
CAMPUS_PT = ("-21.1357815", "-41.6604536")
APROX = {"A0919", "A0880", "A1211"}
MANUAL = {}
for l in loc:
    nums = re.findall(r"-?\d+\.\d+", (l["lat_confirmada"] + " " + l["lng_confirmada"]).replace(",", " "))
    if len(nums) >= 2:
        MANUAL[l["id_atividade"]] = (nums[0], nums[1])
    elif "IFF" in (l["lat_confirmada"] + l["lng_confirmada"]).upper():
        MANUAL[l["id_atividade"]] = CAMPUS_PT

# Pontos informados depois (Google Maps) para linhas já existentes na base; valem também para as revisadas.
MANUAL.update(PONTOS)

IBGE_BAIRRO = {"Centro": "3300605001", "Lia Márcia": "3300605005"}
RUA_RE = re.compile(r"^(R\.|Rua|Av\.|Avenida|Praça|Rodovia|Beco|Travessa|Estrada)\b")

# coordenadas já usadas na base para cada município fora de Bom Jesus
coord = {}
for r in base:
    if r["camada"] != BJ and r["lat"] and r["local_nome"]:
        coord.setdefault(r["local_nome"], (r["lat"], r["lng"]))
# municípios que ainda não existiam na base: centro do município vindo da busca (OpenStreetMap)
for i, nome in MUN.items():
    a = ana[i]
    if nome not in coord and a["lat"] and a["precisao_sugerida"] == "centro do município":
        coord[nome] = (a["lat"], a["lng"])


def ponto_ref(a):
    t = a["local_encontrado"].split(";")[0]
    t = re.sub(r"\s*\(.*?\)", "", t).strip()
    t = re.sub(r"^Provável\s+", "", t)
    return "Campus IFF Bom Jesus" if t == "Campus" else t


def aplica(r):
    """Atualiza uma linha da v13 com a revisão manual; devolve a camada final."""
    a = ana.get(r["id_atividade"])
    if not a:
        return r["camada"]
    cam = a["camada_sugerida"]
    if r["id_atividade"] in FICA_EM_BJ:
        cam = BJ
    r["camada"] = cam
    if cam == BJ:
        tl = a["tipo_local"]
        i = r["id_atividade"]
        if i in MANUAL:
            r["lat"], r["lng"] = MANUAL[i]
            r["precisao_padrao"] = "aproximada" if i in APROX else "endereço/ponto exato"
            r["usar_no_mapa"] = "sim"
            r["status_bairro"] = "confirmado (revisão manual)"
            if MANUAL[i] == CAMPUS_PT:
                tl = "No IFF (campus)"
        elif a["lat"]:
            r["lat"], r["lng"] = a["lat"], a["lng"]
            r["precisao_padrao"] = a["precisao_sugerida"]
            r["usar_no_mapa"] = "sim"
            r["status_bairro"] = "confirmado (revisão manual)"
        else:
            # lugar nomeado que ninguém conseguiu localizar: fica como "sem local"
            if tl not in ("Sem local", "Vários locais"):
                tl = "Sem local"
            if not r["lat"]:
                r["precisao_padrao"] = "sem coordenada"
            r["usar_no_mapa"] = "não"
            r["status_bairro"] = ("pendente: local a confirmar" if tl not in ("Sem local", "Vários locais")
                                  else "sem local (grupo C)")
        r["bairro_distrito"] = a["bairro_distrito_sugerido"]
        r["cd_municipio_ibge"] = "3300605"
        r["cd_bairro_ibge"] = IBGE_BAIRRO.get(r["bairro_distrito"], "")
        r["nm_bairro_ibge"] = r["bairro_distrito"] if r["cd_bairro_ibge"] else ""
        r["distrito"] = "Usina Santa Maria" if r["bairro_distrito"] == "Usina Santa Maria" else BJ
        if tl == "No IFF (campus)":
            r["unidade_analise"] = ("Campus – aberto à comunidade" if r["publico"] == "Externo"
                                    else "Campus – interno")
            r["grupo_local"] = "A. No campus"
        elif tl in ("Sem local", "Vários locais"):
            r["unidade_analise"], r["grupo_local"] = "Sem local informado", "C. Só diz que foi feito"
        else:
            r["unidade_analise"], r["grupo_local"] = "Local nomeado (fora do campus)", "B. Local nomeado"
        r["local_nome"] = r["localidade"] = ponto_ref(a)
        r["tipo_lugar"] = "campus" if tl == "No IFF (campus)" else r["tipo_lugar"]
        r["base_endereco"] = ("Google Maps (informado na revisão)" if i in MANUAL
                              else a["fonte_coordenada"] or FONTE_RUA.get(i, "revisão manual"))
    else:
        nome = MUN.get(r["id_atividade"], "")
        if nome in coord and cam in ("Entorno", "Sudeste", "Brasil", "Mundo"):
            r["lat"], r["lng"] = coord[nome]
            r["precisao_padrao"], r["usar_no_mapa"] = "centro do município", "sim"
        else:
            r["lat"] = r["lng"] = ""
            r["precisao_padrao"], r["usar_no_mapa"] = "sem coordenada", "não"
        r["local_nome"] = r["localidade"] = nome
        for k in ("bairro_distrito", "cd_municipio_ibge", "cd_bairro_ibge", "nm_bairro_ibge", "distrito",
                  "grupo_local", "tipo_lugar", "endereco", "base_endereco"):
            r[k] = ""
        r["unidade_analise"] = "fora da camada 1"
        r["status_bairro"] = "não se aplica (fora da camada 1)"
    r["precisao"] = "revisão manual"
    return cam


LUGAR_NOVO = {"A0987": "Praça Principal de Bom Jesus do Norte"}


def ponto_informado(r):
    """Linha que não passou pela revisão das 63 notícias, mas ganhou um ponto do Google Maps."""
    r["lat"], r["lng"] = PONTOS[r["id_atividade"]]
    if r["id_atividade"] in LUGAR_NOVO:  # a notícia cita um lugar que a base só tinha como a cidade
        r["localidade"] = r["local_nome"] = LUGAR_NOVO[r["id_atividade"]]
    # status_bairro não muda: é dele que sai o município (Bom Jesus do Norte)
    r.update(precisao_padrao="endereço/ponto exato", usar_no_mapa="sim", base_endereco="Google Maps (informado na revisão)")


def rio_conta_como_campus(r):
    """O Rio Itabapoana fica ao lado do campus; por decisão do projeto, conta como parte dele."""
    r.update(lat=CAMPUS_PT[0], lng=CAMPUS_PT[1], precisao_padrao="endereço/ponto exato", usar_no_mapa="sim",
             unidade_analise="Campus – aberto à comunidade" if r["publico"] == "Externo" else "Campus – interno",
             grupo_local="A. No campus", bairro_distrito="Lia Márcia", cd_bairro_ibge=IBGE_BAIRRO["Lia Márcia"],
             nm_bairro_ibge="Lia Márcia", status_bairro="confirmado (revisão manual)",
             localidade="Rio Itabapoana (ao lado do campus)", local_nome="Rio Itabapoana (ao lado do campus)",
             base_endereco="contado como campus (revisão manual)")


interna, fora = [], []
for r in base:
    cam = aplica(r)
    if cam == BJ and r["localidade"] == "Rio Itabapoana":
        rio_conta_como_campus(r)
    elif cam == BJ and r["id_atividade"] in PONTOS and r["id_atividade"] not in ana:
        ponto_informado(r)
    a = ana.get(r["id_atividade"])
    if cam == BJ:
        if r["id_atividade"] in RUA:
            r["endereco"] = RUA[r["id_atividade"]]
        r["rua"] = r["endereco"] if RUA_RE.match(r["endereco"]) else ""
        r["ponto_referencia"] = r["localidade"]
        r["municipio"] = NORTE if "Norte" in r["status_bairro"] or r["bairro_distrito"].startswith("Bom Jesus do Norte") \
            or r["localidade"].startswith("Bom Jesus do Norte") else BJ
        interna.append(r)
    else:
        fora.append(r)

# Linhas que não viram ponto ficam sem lat/lng (assim ninguém planta ponto falso ao abrir o CSV no QGIS);
# as coordenadas colam do Google Maps com muitas casas, então arredondo para 7 (cerca de 1 cm).
for r in interna + fora:
    if r["usar_no_mapa"] != "sim" or not r["lat"]:
        r["lat"] = r["lng"] = ""
        r["precisao_padrao"] = "sem coordenada"
    else:
        r["lat"], r["lng"] = f"{float(r['lat']):.7f}".rstrip("0").rstrip("."), f"{float(r['lng']):.7f}".rstrip("0").rstrip(".")

# Bairro das atividades de Bom Jesus do Norte: vem do polígono (OpenStreetMap), porque o IBGE não delimitou bairros lá.
_gpkg = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "qgis", "camadas_base", "bairros_bj_norte.gpkg")
if os.path.exists(_gpkg):
    import geopandas as gpd
    from shapely.geometry import Point
    _b = gpd.read_file(_gpkg)
    for r in interna:
        if r["municipio"] == NORTE and r["lat"]:
            dentro = _b[_b.contains(Point(float(r["lng"]), float(r["lat"])))]
            r["bairro_distrito"] = dentro.iloc[0]["NM_BAIRRO"] if len(dentro) else "Bom Jesus do Norte (ES)"

ordem = list(cab)
i = ordem.index("bairro_distrito") + 1
cab_bj = ordem[:i] + ["municipio", "rua", "ponto_referencia"] + ordem[i:]


def grava(pasta, nome, colunas, linhas, csv_tambem=True):
    os.makedirs(os.path.join(PROC, pasta), exist_ok=True)
    if csv_tambem:
        with open(os.path.join(PROC, pasta, nome + ".csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=colunas, extrasaction="ignore")
            w.writeheader()
            w.writerows(linhas)
    feats = []
    for r in linhas:
        if r["usar_no_mapa"] != "sim" or not r["lat"]:
            continue
        p = {k: (r[k] or None) for k in colunas if k not in ("lat", "lng")}
        p["ano"] = int(r["ano"]) if r["ano"] else None
        feats.append({"type": "Feature", "properties": p,
                      "geometry": {"type": "Point", "coordinates": [float(r["lng"]), float(r["lat"])]}})
    with open(os.path.join(PROC, pasta, nome + ".geojson"), "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": feats}, f, ensure_ascii=False)
    return len(feats)


n1 = grava("bom_jesus", "atividades_bom_jesus", cab_bj, interna)
n2 = grava("fora", "atividades_fora", cab, fora)
for cam in ("Entorno", "Sudeste", "Brasil", "Mundo"):
    grava("fora", "fora_" + cam.lower(), cab, [r for r in fora if r["camada"] == cam], csv_tambem=False)
print("Bom Jesus:", len(interna), "linhas,", n1, "pontos | Fora:", len(fora), "linhas,", n2, "pontos | total", len(interna) + len(fora))
