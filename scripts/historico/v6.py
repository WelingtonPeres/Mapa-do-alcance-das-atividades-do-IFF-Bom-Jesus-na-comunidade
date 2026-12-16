import csv,collections
rows=list(csv.DictReader(open('out3/atividades_iff_bom_jesus_v5.csv',encoding='utf-8-sig')))
for r in rows:
    if r['localidade']=='Comunidade Bethânia':
        r.update(camada='2. Entorno (noroeste RJ, ES e MG vizinhos)',grupo_local='',localidade='Recanto Italva (Comunidade Bethânia)',tipo_lugar='comunidade',bairro='Cimento (Paraíso), Italva-RJ',endereco='Rua projetada s/n, CEP 28250-000',lat=-21.364,lng=-41.692,precisao='endereço do site da comunidade',base_endereco='bethania.com.br')
    if r['localidade']=='Centro Educacional Rosa de Souza Pereira':
        r.update(tipo_lugar='escola particular',bairro='Centro, Bom Jesus do Norte (ES), tratado como mesma cidade',endereco='Rua Progresso, 170',lat=-21.1175,lng=-41.6753,precisao='aproximada (centro de Bom Jesus do Norte)',base_endereco='QEdu / CEE-ES')
cols=list(rows[0].keys())
w=csv.DictWriter(open('out3/atividades_iff_bom_jesus_v6.csv','w',encoding='utf-8-sig',newline=''),fieldnames=cols);w.writeheader();w.writerows(rows)
print(collections.Counter(r['camada'][:2] for r in rows))
