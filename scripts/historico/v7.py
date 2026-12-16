import csv,collections
rows=list(csv.DictReader(open('out3/atividades_iff_bom_jesus_v6.csv',encoding='utf-8-sig')))
for r in rows:
    if r['localidade']=='Fazenda Santo Amaro':
        r.update(camada='2. Entorno (noroeste RJ, ES e MG vizinhos)',grupo_local='',localidade='Fazenda Santo Amaro (Boaventura, Itaperuna)',tipo_lugar='propriedade rural',bairro='distrito de Boaventura, Itaperuna-RJ',lat=-21.3118664,lng=-41.6610356,precisao='ponto central do distrito',base_endereco='informado pelo usuário; Google Maps (distrito)')
cols=list(rows[0].keys())
w=csv.DictWriter(open('out3/atividades_iff_bom_jesus_v7.csv','w',encoding='utf-8-sig',newline=''),fieldnames=cols);w.writeheader();w.writerows(rows)
print(collections.Counter(r['camada'][:2] for r in rows))
