# -*- coding: utf-8 -*-
"""Prepara as camadas do mapa regional (camada 2, Entorno).

Entrada:  dados/processados/fora/atividades_fora.csv (camada == Entorno)
          malha municipal do IBGE (baixada na primeira execução para scripts/_cache_ibge/, fora do git)
Saída:    dados/processados/fora/pontos_entorno.csv / .geojson   um ponto por coordenada, com `n` atividades
          qgis/camadas_base/municipios_regiao.gpkg               municípios do recorte (RJ, ES, MG) com n_atividades
          qgis/camadas_base/estados_regiao.gpkg                  contorno de RJ, ES e MG
Rodar da raiz do projeto:  python scripts/mapa_regional.py
Depende de shapely e do ogr2ogr (vem junto com o QGIS) para gravar o .gpkg.
"""
import csv, json, os, re, shutil, subprocess, urllib.request
from collections import Counter, defaultdict
from shapely.geometry import shape, Point, box, mapping
from shapely.ops import unary_union

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORA = os.path.join(RAIZ, "dados", "processados", "fora")
BASE = os.path.join(RAIZ, "qgis", "camadas_base")
CACHE = os.path.join(RAIZ, "scripts", "_cache_ibge")
UFS = {33: "RJ", 32: "ES", 31: "MG"}
# recorte dos municípios mostrados no mapa (lng min, lat min, lng max, lat max)
RECORTE = box(-43.4, -23.1, -39.6, -19.0)
# locais que são uma região ou vários municípios, não um lugar: o ponto é só uma referência aproximada
REGIAO = re.compile(r"^(Espírito Santo|Minas Gerais|Rio de Janeiro e|regi[ãa]o|Norte e Noroeste|Noroeste Fluminense|"
                    r"munic[ií]pios parceiros|Grande Vitória|Campos dos Goytacazes e Cambuci)", re.I)
TIPOS = {"Eventos": "t_eventos", "Extensão e ações com a comunidade": "t_extensao", "Cursos e vagas abertas": "t_cursos",
         "Esporte e cultura": "t_esporte_cultura", "Premiações e reconhecimento": "t_premiacoes",
         "Pesquisa e inovação": "t_pesquisa", "Parcerias": "t_parcerias"}


def baixa(nome, url):
    os.makedirs(CACHE, exist_ok=True)
    destino = os.path.join(CACHE, nome)
    if not os.path.exists(destino):
        urllib.request.urlretrieve(url, destino)
    with open(destino, encoding="utf-8") as f:
        return json.load(f)


# ---- pontos -------------------------------------------------------------------------------------
with open(os.path.join(FORA, "atividades_fora.csv"), encoding="utf-8-sig", newline="") as f:
    linhas = [r for r in csv.DictReader(f) if r["camada"] == "Entorno" and r["usar_no_mapa"] == "sim"]
g = defaultdict(list)
for r in linhas:
    g[(r["lat"], r["lng"])].append(r)
pontos = []
for (lat, lng), rs in g.items():
    nomes = Counter(r["local_nome"] for r in rs)
    padrao = Counter(r["precisao_padrao"] for r in rs).most_common(1)[0][0]
    # região nomeada, ou vários lugares diferentes empilhados numa coordenada aproximada (ex.: assentamentos do noroeste)
    regional = all(REGIAO.match(r["local_nome"]) for r in rs) or (len(nomes) > 1 and padrao == "aproximada")
    anos = [int(r["ano"]) for r in rs]
    x = {"lugar": nomes.most_common(1)[0][0], "lugares_no_ponto": "; ".join(sorted(nomes)) if len(nomes) > 1 else "",
         "tipo_ponto": "Referência regional" if regional else "Município ou lugar",
         "precisao_padrao": padrao,
         "n": len(rs), "n_externo": sum(r["publico"] == "Externo" for r in rs),
         "n_interno": sum(r["publico"] == "Interno" for r in rs),
         **{c: sum(r["tipo"] == t for r in rs) for t, c in TIPOS.items()}, "ano_min": min(anos), "ano_max": max(anos)}
    topo = max(x[c] for c in TIPOS.values())
    venc = [t for t, c in TIPOS.items() if x[c] == topo]
    x["tipo_moda"], x["tipo_moda_n"] = (venc[0] if len(venc) == 1 else "Empate"), topo
    x["lat"], x["lng"] = lat, lng
    pontos.append(x)
pontos.sort(key=lambda x: (x["tipo_ponto"] != "Município ou lugar", -x["n"]))
for i, x in enumerate(pontos, 1):
    x["id_ponto"] = f"R{i:02d}"
COLS = ["id_ponto", "tipo_ponto", "lugar", "lugares_no_ponto", "n", "n_externo", "n_interno", *TIPOS.values(),
        "tipo_moda", "tipo_moda_n", "ano_min", "ano_max", "precisao_padrao", "lat", "lng"]
with open(os.path.join(FORA, "pontos_entorno.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows({k: x[k] for k in COLS} for x in pontos)
feats = [{"type": "Feature", "properties": {k: x[k] for k in COLS if k not in ("lat", "lng")},
          "geometry": {"type": "Point", "coordinates": [float(x["lng"]), float(x["lat"])]}} for x in pontos]
with open(os.path.join(FORA, "pontos_entorno.geojson"), "w", encoding="utf-8") as f:
    json.dump({"type": "FeatureCollection", "features": feats}, f, ensure_ascii=False)

# ---- municípios e estados -----------------------------------------------------------------------
munis, estados = [], []
for cod, uf in UFS.items():
    malha = baixa(f"malha_{cod}.json", f"https://servicodados.ibge.gov.br/api/v3/malhas/estados/{cod}"
                  "?intrarregiao=municipio&formato=application/vnd.geo+json&qualidade=intermediaria")
    nomes = {str(m["id"]): m["nome"] for m in baixa(
        f"mun_{cod}.json", f"https://servicodados.ibge.gov.br/api/v1/localidades/estados/{cod}/municipios")}
    geoms = []
    for ft in malha["features"]:
        geom = shape(ft["geometry"]); geoms.append(geom)
        cd = ft["properties"]["codarea"]
        if geom.intersects(RECORTE):
            munis.append({"cd_mun": cd, "nome": nomes[cd], "uf": uf, "geom": geom})
    estados.append({"uf": uf, "geom": unary_union(geoms)})

# n_atividades por município: só pontos que são um lugar (as referências regionais não pertencem a um município)
for m in munis:
    dentro = [x for x in pontos if x["tipo_ponto"] == "Município ou lugar" and m["geom"].contains(Point(float(x["lng"]), float(x["lat"])))]
    m["n_atividades"] = sum(x["n"] for x in dentro)
    m["n_pontos"] = len(dentro)
sem_municipio = [x for x in pontos if x["tipo_ponto"] == "Município ou lugar"
                 and not any(m["geom"].contains(Point(float(x["lng"]), float(x["lat"]))) for m in munis)]


def grava_gpkg(nome, itens, campos):
    tmp = os.path.join(CACHE, nome + ".geojson")
    fc = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {c: i[c] for c in campos}, "geometry": mapping(i["geom"])} for i in itens]}
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(fc, f, ensure_ascii=False)
    ogr = shutil.which("ogr2ogr") or r"C:\Program Files\QGIS 3.44.16\bin\ogr2ogr.exe"
    destino = os.path.join(BASE, nome + ".gpkg")
    if os.path.exists(destino):
        os.remove(destino)
    subprocess.run([ogr, "-f", "GPKG", destino, tmp, "-nln", nome, "-a_srs", "EPSG:4326"], check=True)


grava_gpkg("municipios_regiao", munis, ["cd_mun", "nome", "uf", "n_atividades", "n_pontos"])
grava_gpkg("estados_regiao", estados, ["uf"])
print(len(pontos), "pontos;", sum(x["n"] for x in pontos), "atividades;", len(munis), "municípios no recorte")
print("com atividades:", sum(m["n_atividades"] > 0 for m in munis), "municípios;",
      "referências regionais:", [x["lugar"] for x in pontos if x["tipo_ponto"] != "Município ou lugar"])
print("pontos fora de qualquer município do recorte:", [(x["lugar"], x["lat"], x["lng"]) for x in sem_municipio])
