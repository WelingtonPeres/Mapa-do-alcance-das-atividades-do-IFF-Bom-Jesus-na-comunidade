import csv,collections
rows=list(csv.DictReader(open('out3/atividades_iff_bom_jesus_v4.csv',encoding='utf-8-sig')))
D={'Rosal':('distrito de Rosal',-20.9603277,-41.7338944),
   'Arraial Novo':('Pirapetinga de Bom Jesus (Google Maps; outra fonte indica Calheiros)',-21.0230486,-41.8058146)}
for r in rows:
    if r['localidade'] in D:
        b,la,lo=D[r['localidade']]
        r.update(bairro=b,lat=la,lng=lo,precisao='ponto central do distrito',tipo_lugar='distrito rural',base_endereco='Google Maps')
    elif r['localidade']=='Sítio Cerejeiras':
        r.update(lat=-21.2279814,lng=-41.5539125,precisao='Google Maps (propriedade rural)',base_endereco='Google Maps')
cols=list(rows[0].keys())
w=csv.DictWriter(open('out3/atividades_iff_bom_jesus_v5.csv','w',encoding='utf-8-sig',newline=''),fieldnames=cols);w.writeheader();w.writerows(rows)
print(collections.Counter(r['precisao'] for r in rows))
