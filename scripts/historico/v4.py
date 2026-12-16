import csv,sys
rows=list(csv.DictReader(open('out3/atividades_iff_bom_jesus_v3.csv',encoding='utf-8-sig')))
G={ # localidade -> (bairro, endereco, lat, lng, base)
'Campus Bom Jesus (IFF)':('Lia Márcia','Av. Dário Vieira Borges, 235',-21.1357815,-41.6604536),
'Lago José Neves (Laguinho)':('Cidade Nova/Laguinho (a confirmar)','',-21.1370552,-41.6629233),
'Espaço Cultural Luciano Bastos':('Centro','',-21.1348361,-41.6775836),
'Parque de Exposições (Cavil)':('Asa Branca (Jorge Assis de Oliveira)','Av. Geraldo Magela Rodrigues (RJ-186), 1650/2630',-21.1423383,-41.6638128),
'Praça da Bíblia':('Residencial Parque das Águas','R. Francisco Borges Sobrinho',-21.1390461,-41.6765082),
'Escola Dr. Francisco Baptista':('Pimentel Marques','R. José Bastos Borges, 800',-21.1278703,-41.6784028),
'Lar dos Idosos Padre Gabriel':('Bom Jesus do Norte (ES), tratado como mesma cidade','R. Anízio Pereira Silva, 144',-21.1204208,-41.6646037),
'Praça Governador Portela':('Centro','Praça Governador Portela',-21.1351702,-41.6799637),
}
for r in rows:
    r['base_endereco']=r['base_endereco']
    if r['local_citado']=='Bom Jesus do Norte':
        r.update(camada='1. Bom Jesus do Itabapoana',grupo_local='B. Local nomeado',localidade='Bom Jesus do Norte (ES)',tipo_lugar='cidade conurbada',bairro='',precisao='aproximada')
    g=G.get(r['localidade'])
    if g:
        r.update(bairro=g[0],endereco=g[1] or r['endereco'],lat=g[2],lng=g[3],precisao='Google Maps',base_endereco='Google Maps')
    if r['localidade']=='CAPS': r['bairro']='a confirmar (2 CAPS: Centro e Santa Rosa)'
cols=list(rows[0].keys())
w=csv.DictWriter(open('out3/atividades_iff_bom_jesus_v4.csv','w',encoding='utf-8-sig',newline=''),fieldnames=cols);w.writeheader();w.writerows(rows)
import collections
print(collections.Counter(r['camada'][:2] for r in rows),collections.Counter(r['precisao'] for r in rows))
