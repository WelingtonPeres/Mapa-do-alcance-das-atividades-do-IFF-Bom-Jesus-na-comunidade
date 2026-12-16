import glob, csv, re, sys, unicodedata, collections

out = sys.argv[1]
CAT = {"extensao": "Extensão e ações com a comunidade", "curso_aberto": "Cursos e vagas abertas",
       "evento": "Eventos", "pesquisa_inovacao": "Pesquisa e inovação", "parceria": "Parcerias",
       "esporte_cultura": "Esporte e cultura", "premiacao": "Premiações e reconhecimento"}
PUB = {"externo": "Externo (abre para a comunidade)", "interno": "Interno (comunidade escolar)"}

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", "", s).strip()

# camadas: 1 Bom Jesus; 2 Entorno (noroeste RJ, sul do ES, zona da mata MG); 3 Sudeste; 4 Brasil; 5 Mundo
L1 = ["campus", "cinema", "bom jesus do itabapoana", "laguinho", "lago jose", "praca governador portela", "praca da biblia",
      "espaco cultural luciano bastos", "cavil", "expocavil", "expo cavil", "parque de exposicoes", "caps",
      "hospital sao vicente", "feira beira-rio", "feira beira rio", "comunidade bethania", "camara municipal",
      "escola estadual de bom jesus", "escolas municipais de bom jesus", "instituto de menores", "clube da 3",
      "escola dr. francisco", "centro educacional rosa", "ise-faetec", "lar dos idosos", "lar andre", "escolas publicas",
      "escolas e redes", "radio local", "rotary clube de bom jesus", "sitio cerejeiras", "sitio de gado", "fazenda de ovinos",
      "fazenda santo amaro", "regiao", "centro historico", "vale do itabapoana", "rio itabapoana", "escolas publicas da regiao",
      "praca", "vacinacao", "vários pontos", "varios pontos", "supermercado", "fabrica bousquet", "instituto profissional"]
L2 = ["assentamento", "santo eduardo", "calcado", "cambuci", "varre-sai", "varre sai", "natividade", "itaperuna", "apiaca", "mimoso do sul", "sao jose do calcado",
      "bom jesus do norte", "rosal", "bonsucesso", "santo antonio de padua", "sao francisco do itabapoana", "campos dos goytacazes",
      "campos", "italva", "itaocara", "laje do muriae", "pirapetinga", "manhumirim", "espera feliz", "guacui", "alegre",
      "dores do rio preto", "arraial novo", "cardoso moreira", "sao fidelis", "miracema", "quissama", "noroeste fluminense",
      "sao benedito", "martins soares", "uenf", "guaxindiba", "cachoeiro", "muqui", "afonso claudio", "aldeia indigena",
      "campus guarus", "calheiros", "santa maria madalena", "santa cruz", "macae", "norte e noroeste", "regiao dos lagos",
      "rio paraiba do sul", "upea", "ponte do itabapoana", "venda nova", "domingos martins", "marechal floriano", "vitoria",
      "espirito santo", "es)", "grande vitoria", "santa teresa", "ufes", "ifes", "ifes alegre", "alfredo chaves", "ouro preto"]
L3 = ["rio coffee", "puc-rio", "rio de janeiro", "petropolis", "teresopolis", "marica", "paraty", "niteroi", "macae", "viçosa", "vicosa", "ufv", "minas gerais",
      "mg)", "sao paulo", "sp)", "campinas", "juiz de fora", "lavras", "inconfidentes", "angra", "seropedica", "pouso alegre",
      "jundiai", "barretos", "valinhos", "belo horizonte", "rio pomba", "ifsuldeminas", "iftm", "unicamp", "unirio", "ouro preto",
      "pomerode", "aguas de lindoia", "ufrj", "ifrj", "inea", "dataprev", "fiocruz", "serpro", "ines", "embrapa", "observatorio nacional",
      "bienal", "paraty", "mg", "sp", "es"]
BR = ["brasilia", "florianopolis", "recife", "natal", "curitiba", "cuiaba", "pomerode", "rs)", "sc)", "df)", "ce)", "quixada",
      "salvador", "para", "foz do iguacu", "novo hamburgo", "santa catarina", "ifmt", "mato grosso", "ufsc", "harvard-no",
      "planaltina", "ifrn", "utfpr", "ufmt", "ifsc", "regiao sudeste", "estado do rio de janeiro"]
WORLD = ["portugal", "espanha", "canada", "mocambique", "colombia", "irlanda", "eua", "estados unidos", "franca", "zambia",
         "australia", "argentina", "buenos aires", "boston", "harvard", "londres", "cuba", "havana", "europa", "braganca",
         "instituto politecnico", "inglaterra"]

def camada(local, pub):
    n = norm(local)
    if n in ("campus", ""): return "1. Bom Jesus do Itabapoana"
    if n in ("online", "remoto"): return "0. Online / remoto"
    if n.startswith("nao ") or n == "jics": return "9. Sem local informado"
    for k in WORLD:
        if k in n: return "5. Mundo"
    # Rio de Janeiro capital etc. before generic
    for k in L1:
        if n == norm(k) or (len(k) > 6 and norm(k) in n): return "1. Bom Jesus do Itabapoana"
    for k in L2:
        if len(k) > 3 and norm(k) in n: return "2. Entorno (noroeste RJ, ES e MG vizinhos)"
    for k in BR:
        if norm(k) in n: return "4. Brasil"
    for k in L3:
        if norm(k) in n: return "3. Sudeste"
    return "8. A classificar"

rows, seen = [], set()
dropped = 0
for f in sorted(glob.glob("/home/claude/build/atv_*.txt")):
    for line in open(f, encoding="utf-8"):
        line = line.strip()
        if not line or line.count("|") < 4: continue
        d, c, p, l, t = [x.strip() for x in line.split("|", 4)]
        if c not in CAT: continue
        flag = ""
        if d == "2015-05-27":
            d, flag = "", "data não confirmada"
        key = (d, norm(t)) if d else ("", norm(t))
        if key in seen:
            dropped += 1
            continue
        seen.add(key)
        rows.append((d, c, p, l, t, flag))

rows.sort(key=lambda r: (r[0] == "", r[0]), reverse=True)
with open(out + "/atividades_iff_bom_jesus.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["data", "ano", "tipo", "publico", "local_citado", "camada", "titulo", "observacao"])
    for d, c, p, l, t, flag in rows:
        ano = d[:4]
        w.writerow([d, ano, CAT[c], PUB.get(p, p), l, camada(l, p), t, flag])

cnt = collections.Counter(camada(r[3], r[2]) for r in rows)
print(len(rows), "linhas;", dropped, "duplicadas removidas")
for k, v in sorted(cnt.items()): print(k, v)
print(collections.Counter(r[0][:4] for r in rows).most_common())
print([ (r[3]) for r in rows if camada(r[3], r[2]).startswith("8")][:80])
