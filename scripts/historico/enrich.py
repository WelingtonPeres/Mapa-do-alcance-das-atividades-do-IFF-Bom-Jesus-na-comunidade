import csv, unicodedata, re, sys
def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", "", s).strip()
BJI = (-21.1339, -41.6800)
OVER = {  # local normalizado -> camada
 "rosal":"1","arraial novo":"1","calheiros":"1","caps de bom jesus":"1",
 "ouro preto":"3","pouso alegre mg":"3","paraty":"3","estado do rio de janeiro":"3",
 "municipios parceiros es e rj":"2","escolas e redes sociais":"9","universidade estacio de sa":"9",
}
LAB = {"0":"0. Online / remoto","1":"1. Bom Jesus do Itabapoana","2":"2. Entorno (noroeste RJ, ES e MG vizinhos)","3":"3. Sudeste","4":"4. Brasil","5":"5. Mundo","9":"9. Sem local informado"}
# nome normalizado (igualdade, depois contém) -> (lat, lng, precisao)
M="município"; A="aproximada"
X = {
 "cambuci":(-21.5730,-41.9170,M),"campos dos goytacazes":(-21.7545,-41.3244,M),"varresai":(-20.9293,-41.8661,M),
 "venda nova do imigrante":(-20.3267,-41.1358,M),"vitoria":(-20.3155,-40.3128,M),"santo antonio de padua":(-21.5378,-42.1806,M),
 "itaperuna":(-21.2056,-41.8875,M),"italva":(-21.4244,-41.7011,M),"espirito santo":(-19.6,-40.6,A),"pirapetinga":(-21.6556,-42.3417,M),
 "uenf":(-21.7545,-41.3244,M),"laje do muriae":(-21.2147,-42.1250,M),"minas gerais e espirito santo":(-20.0,-42.0,A),
 "sao jose do calcado":(-21.0256,-41.6547,M),"bonsucesso":(-21.12,-41.56,A),"sao francisco do itabapoana":(-21.4694,-41.1094,M),
 "natividade":(-21.0386,-41.9700,M),"apiaca":(-21.1513,-41.5651,M),"quissama":(-22.1072,-41.4697,M),"alegre":(-20.7589,-41.5328,M),
 "regiao noroeste fluminense":(-21.2,-41.95,A),"noroeste fluminense":(-21.2,-41.95,A),"norte e noroeste fluminense":(-21.5,-41.8,A),
 "sao fidelis":(-21.6481,-41.7478,M),"santa teresa":(-19.9358,-40.6014,M),"macae":(-22.3708,-41.7869,M),
 "assentamento":(-21.2,-41.9,A),"campos dos goytacazes e cambuci":(-21.66,-41.62,A),"cachoeiro de itapemirim":(-20.8489,-41.1128,M),
 "santa maria madalena":(-21.9544,-42.0097,M),"santo eduardo":(-21.3917,-41.2394,A),"afonso claudio":(-20.0764,-41.1250,M),
 "ponte do itabapoana":(-21.04,-41.60,A),"campos guarus":(-21.72,-41.30,A),"sao benedito":(-21.2,-41.9,A),"campus avancado cambuci":(-21.5730,-41.9170,M),
 "dores do rio preto":(-20.6903,-41.8403,M),"grande vitoria":(-20.3,-40.3,A),"rio de janeiro e espirito santo":(-21.2,-41.9,A),
 "aldeia indigena":(-21.2,-41.9,A),"alfredo chaves":(-20.6372,-40.7447,M),"rio paraiba do sul":(-21.67,-42.07,A),"calcado":(-21.0256,-41.6547,M),
 "guaxindiba":(-21.42,-41.02,A),"itaocara":(-21.6736,-42.0775,M),"bom jesus do norte":(-21.1175,-41.6753,M),"manhumirim":(-20.3581,-41.9528,M),
 "cardoso moreira":(-21.4889,-41.6169,M),"regiao dos lagos":(-22.88,-42.02,A),"espera feliz":(-20.6522,-41.9072,M),"martins soares":(-20.2486,-41.8683,M),
 "muqui":(-20.9494,-41.3461,M),"mimoso do sul":(-21.0636,-41.3639,M),"miracema":(-21.4150,-42.1944,M),"municipios parceiros":(-21.0,-41.5,A),"cachoeiro":(-20.8489,-41.1128,M),
 "rio de janeiro":(-22.9068,-43.1729,M),"vicosa":(-20.7546,-42.8825,M),"sao paulo":(-23.5505,-46.6333,M),"minas gerais e sao paulo":(-21.0,-45.5,A),"minas gerais":(-18.5,-44.5,A),
 "belo horizonte":(-19.9167,-43.9345,M),"campinas":(-22.9099,-47.0626,M),"rio coffee nation":(-22.9068,-43.1729,A),"barretos":(-20.5570,-48.5679,M),
 "teresopolis":(-22.4167,-42.9667,M),"petropolis":(-22.5050,-43.1789,M),"embrapa gado de leite":(-21.7615,-43.3500,A),"jundiai":(-23.1857,-46.8978,M),
 "iftm":(-19.7472,-47.9319,A),"unicamp":(-22.9099,-47.0626,A),"marica":(-22.9194,-42.8186,M),"fiocruz":(-22.9068,-43.1729,A),"seropedica":(-22.7439,-43.7078,M),
 "inconfidentes":(-22.3156,-46.3278,M),"pucrio":(-22.9068,-43.1729,A),"juiz de fora":(-21.7642,-43.3503,M),"aguas de lindoia":(-22.4764,-46.6314,M),
 "rio pomba":(-21.2764,-43.1706,M),"valinhos":(-22.9708,-46.9961,M),"lavras":(-21.2486,-44.9999,M),"angra dos reis":(-23.0067,-44.3181,M),
 "paraty":(-23.2178,-44.7131,M),"estado do rio de janeiro":(-22.2,-42.7,A),"ouro preto":(-20.3856,-43.5036,M),"pouso alegre":(-22.2300,-45.9361,M),
 "florianopolis":(-27.5954,-48.5480,M),"brasilia":(-15.7939,-47.8828,M),"foz do iguacu":(-25.5163,-54.5854,M),"novo hamburgo":(-29.6783,-51.1306,M),
 "quixada":(-4.9714,-39.0150,M),"para":(-3.8,-52.0,A),"salvador":(-12.9714,-38.5014,M),"pomerode":(-26.7400,-49.1786,M),"planaltina":(-15.4528,-47.6144,M),
 "santa catarina":(-27.2,-50.2,A),"natal":(-5.7945,-35.2110,M),"recife":(-8.0476,-34.8770,M),"mato grosso":(-12.9,-55.9,A),"cuiaba":(-15.6014,-56.0979,M),"curitiba":(-25.4284,-49.2733,M),
 "instituto politecnico de braganca":(41.8058,-6.7572,M),"portugal":(39.4,-8.2,A),"canada":(56.1,-106.3,A),"franca":(46.6,2.4,A),"espanha":(40.4,-3.7,A),"irlanda":(53.1,-7.7,A),
 "estados unidos":(39.8,-98.6,A),"boston":(42.3601,-71.0589,M),"harvard":(42.3770,-71.1167,M),"australia":(-25.3,133.8,A),"zambia":(-13.1,27.8,A),"mocambique":(-18.7,35.5,A),
 "buenos aires":(-34.6037,-58.3816,M),"londres":(51.5074,-0.1278,M),"havana":(23.1136,-82.3666,M),
}
keys = sorted(X, key=len, reverse=True)
def coord(n):
    if n in X: return X[n]
    for k in keys:
        if len(k) > 4 and re.search(r"\b"+re.escape(k)+r"\b", n): return X[k]
    return None
src, dst = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
miss = {}
with open(dst, "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["data","ano","tipo","publico","local_citado","camada","titulo","observacao","lat","lng","precisao"])
    for r in rows:
        n = norm(r["local_citado"]); cam = r["camada"]
        if n in OVER: cam = LAB[OVER[n]]
        lat = lng = prec = ""
        k = cam[0]
        if k == "1":
            lat, lng, prec = BJI[0], BJI[1], M
        elif k in "2345":
            c = coord(n)
            if c: lat, lng, prec = c
            else: miss[r["local_citado"]] = miss.get(r["local_citado"], 0) + 1
        w.writerow([r["data"],r["ano"],r["tipo"],r["publico"],r["local_citado"],cam,r["titulo"],r["observacao"],lat,lng,prec])
print("sem coordenada:", miss)
