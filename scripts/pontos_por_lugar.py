# -*- coding: utf-8 -*-
"""Conta as atividades de Bom Jesus por lugar, para o mapa de pontos proporcionais.

Entrada:  dados/processados/bom_jesus/atividades_bom_jesus.csv
Saída:    dados/processados/bom_jesus/pontos_por_lugar.csv / .geojson
As colunas t_* contam as atividades por tipo (para pizza ou barras no QGIS).
Cada linha é um ponto distinto (lat, lng) com `n` atividades. A coluna `grupo` separa o
campus (861 atividades num ponto só) do resto, porque o campus domina qualquer escala.
Rodar da raiz do projeto:  python scripts/pontos_por_lugar.py
"""
import csv, json, os
from collections import Counter, defaultdict

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = os.path.join(RAIZ, "dados", "processados", "bom_jesus")
with open(os.path.join(PASTA, "atividades_bom_jesus.csv"), encoding="utf-8-sig", newline="") as f:
    linhas = [r for r in csv.DictReader(f) if r["usar_no_mapa"] == "sim"]

def lugar_unico(r):
    """Mesmo lugar com pontos um pouco diferentes (base antiga e Google Maps) vira um ponto só."""
    n = r["ponto_referencia"]
    for prefixo, nome in (("Praça Governador Portela", "Praça Governador Portela"),
                          ("Parque de Exposi", "Parque de Exposições (Cavil)"),
                          ("Espaço Cultural Luciano Bastos", "Espaço Cultural Luciano Bastos")):
        if n.startswith(prefixo):
            return nome
    return None


g = defaultdict(list)
for r in linhas:
    g[lugar_unico(r) or (r["lat"], r["lng"])].append(r)

TIPOS = {"Eventos": "t_eventos", "Extensão e ações com a comunidade": "t_extensao", "Cursos e vagas abertas": "t_cursos",
         "Esporte e cultura": "t_esporte_cultura", "Premiações e reconhecimento": "t_premiacoes",
         "Pesquisa e inovação": "t_pesquisa", "Parcerias": "t_parcerias"}
COLS = ["id_ponto", "grupo", "zona", "lugar", "lugares_no_ponto", "bairro_distrito", "municipio", "n", "n_externo", "n_interno",
        *TIPOS.values(), "tipo_moda", "tipo_moda_n", "ano_min", "ano_max", "precisao_padrao", "lat", "lng"]
saida = []
for chave, rs in g.items():
    # coordenada: a que tem mais linhas (empate: a mais precisa)
    (lat, lng), _ = Counter((r["lat"], r["lng"]) for r in rs).most_common(1)[0]
    rs_ponto = [r for r in rs if (r["lat"], r["lng"]) == (lat, lng)]
    campus = rs[0]["unidade_analise"].startswith("Campus")
    nomes = Counter(r["ponto_referencia"] for r in rs if r["ponto_referencia"])
    anos = [int(r["ano"]) for r in rs if r["ano"]]
    saida.append({
        "lugares_no_ponto": "; ".join(sorted(nomes)) if len(nomes) > 1 and not isinstance(chave, str) else "",
        "grupo": "Campus" if campus else "Fora do campus",
        "lugar": "Campus IFF Bom Jesus" if campus else (chave if isinstance(chave, str) else (nomes.most_common(1)[0][0] if nomes else "")),
        "bairro_distrito": (Counter(r["bairro_distrito"] for r in rs if r["bairro_distrito"]).most_common(1) or [("", 0)])[0][0],
        "municipio": rs[0]["municipio"], "n": len(rs),
        "n_externo": sum(r["publico"] == "Externo" for r in rs), "n_interno": sum(r["publico"] == "Interno" for r in rs),
        **{col: sum(r["tipo"] == tipo for r in rs) for tipo, col in TIPOS.items()},
        "ano_min": min(anos), "ano_max": max(anos),
        "precisao_padrao": Counter(r["precisao_padrao"] for r in rs_ponto).most_common(1)[0][0], "lat": lat, "lng": lng})
for x in saida:
    # vários lugares diferentes caindo na mesma coordenada = ponto de "centro do município", não um lugar
    if x["lugares_no_ponto"] and x["precisao_padrao"] == "centro do município":
        n_l = len(x["lugares_no_ponto"].split("; "))
        x["lugar"], x["bairro_distrito"] = f"Centro do município ({n_l} lugares sem endereço)", ""
# zona: distância ao campus em metros (SIRGAS 2000 / UTM 24S); até 5 km é a cidade (inclui Bom Jesus do Norte),
# além disso são os distritos. Serve de filtro simples no QGIS (o filtro de camada GeoJSON só aceita SQL).
from pyproj import Transformer
_t = Transformer.from_crs(4326, 31984, always_xy=True)
_cx, _cy = _t.transform(-41.6604536, -21.1357815)
for x in saida:
    _x, _y = _t.transform(float(x["lng"]), float(x["lat"]))
    d = ((_x - _cx) ** 2 + (_y - _cy) ** 2) ** 0.5
    x["zona"] = "Campus" if x["grupo"] == "Campus" else ("Cidade" if d <= 5000 else "Distritos")
for x in saida:
    # moda do tipo no ponto; empate vira classe própria ("Empate"), listando os tipos em tipo_empate
    topo = max(x[c] for c in TIPOS.values())
    vencedores = [tp for tp, c in TIPOS.items() if x[c] == topo]
    x["tipo_moda"] = vencedores[0] if len(vencedores) == 1 else "Empate"
    x["tipo_moda_n"] = topo
saida.sort(key=lambda x: (x["grupo"] != "Campus", -x["n"]))
for i, x in enumerate(saida, 1):
    x["id_ponto"] = f"P{i:02d}"

with open(os.path.join(PASTA, "pontos_por_lugar.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(saida)
feats = [{"type": "Feature", "properties": {k: v for k, v in x.items() if k not in ("lat", "lng")},
          "geometry": {"type": "Point", "coordinates": [float(x["lng"]), float(x["lat"])]}} for x in saida]
with open(os.path.join(PASTA, "pontos_por_lugar.geojson"), "w", encoding="utf-8") as f:
    json.dump({"type": "FeatureCollection", "features": feats}, f, ensure_ascii=False)
print(len(saida), "pontos;", sum(x["n"] for x in saida), "atividades")
for x in saida: print(x["id_ponto"], x["grupo"][:5], x["n"], x["lugar"][:42], "|", x["bairro_distrito"], "|", x["precisao_padrao"])
