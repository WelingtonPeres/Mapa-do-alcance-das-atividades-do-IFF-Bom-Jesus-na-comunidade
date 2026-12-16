import csv,sys,collections
src,dst=sys.argv[1],sys.argv[2]
rows=list(csv.DictReader(open(src,encoding='utf-8-sig')))
CAMPUS='Av. Dario Vieira Borges, 235'
# nome -> (localidade, tipo_lugar, bairro_ou_distrito, endereco, base)
N={
'Praça Governador Portela':('Praça Governador Portela','espaço público','Centro','Praça Governador Portela','CEP 28360-971 (cepbrasil.org)'),
'Hospital São Vicente de Paulo':('Hospital São Vicente de Paulo','saúde','Centro','Rua Ten. José Teixeira, 473','catalogo.med.br'),
'Centro histórico de Bom Jesus do Itabapoana':('Centro histórico','espaço público','Centro','','nome do local'),
'Rosal':('Rosal','distrito','distrito de Rosal','','IBGE (distritos)'),
'Arraial Novo':('Arraial Novo','localidade rural','distrito de Calheiros','','escol.as'),
'Lago José Neves':('Lago José Neves (Laguinho)','espaço público','a confirmar','',''),
'Laguinho':('Lago José Neves (Laguinho)','espaço público','a confirmar','',''),
'Espaço Cultural Luciano Bastos':('Espaço Cultural Luciano Bastos','cultura','a confirmar','',''),
'Rio Itabapoana':('Rio Itabapoana','natureza','','',''),
'Cavil':('Parque de Exposições (Cavil)','evento/feira','a confirmar','',''),
'Expocavil':('Parque de Exposições (Cavil)','evento/feira','a confirmar','',''),
'ExpoCavil':('Parque de Exposições (Cavil)','evento/feira','a confirmar','',''),
'Parque de Exposições':('Parque de Exposições (Cavil)','evento/feira','a confirmar','',''),
'Parque de Exposições da Cavil':('Parque de Exposições (Cavil)','evento/feira','a confirmar','',''),
'Sítio Cerejeiras':('Sítio Cerejeiras','propriedade rural','a confirmar','',''),
'Comunidade Bethânia':('Comunidade Bethânia','comunidade','a confirmar','',''),
'Centro Educacional Rosa de Souza Pereira':('Centro Educacional Rosa de Souza Pereira','escola','a confirmar','',''),
'Escola Dr. Francisco Baptista':('Escola Dr. Francisco Baptista','escola','a confirmar','',''),
'CAPS de Bom Jesus':('CAPS','saúde','a confirmar','',''),
'Praça da Bíblia':('Praça da Bíblia','espaço público','a confirmar','',''),
'Lar dos Idosos Padre Gabriel':('Lar dos Idosos Padre Gabriel','assistência social','a confirmar','',''),
'Lar dos Idosos':('Lar dos Idosos Padre Gabriel','assistência social','a confirmar','',''),
'Rotary Clube de Bom Jesus':('Rotary Clube','associação','a confirmar','',''),
'Instituto de Menores de Bom Jesus':('Instituto de Menores','assistência social','a confirmar','',''),
'Fábrica Bousquet':('Fábrica Bousquet','empresa','a confirmar','',''),
'Fazenda Santo Amaro':('Fazenda Santo Amaro','propriedade rural','a confirmar','',''),
}
out=[];cnt=collections.Counter()
for r in rows:
    r.update(grupo_local='',localidade='',tipo_lugar='',bairro='',endereco='',base_endereco='')
    if r['camada'].startswith('1'):
        lc=r['local_citado']
        if lc=='campus':
            r.update(grupo_local='A. No campus',localidade='Campus Bom Jesus (IFF)',tipo_lugar='campus',bairro='Parque Trevo / Lia Márcia (fontes divergem)',endereco=CAMPUS,base_endereco='manual do aluno 2015; PPC 2023')
        elif lc in N:
            l,t,b,e,s=N[lc]
            r.update(grupo_local='B. Local nomeado',localidade=l,tipo_lugar=t,bairro=b,endereco=e,base_endereco=s)
        else:
            r.update(grupo_local='C. Só diz que foi feito',localidade='',tipo_lugar='',bairro='',endereco='',base_endereco='sem local específico na notícia')
        cnt[r['grupo_local']]+=1
    out.append(r)
cols=list(rows[0].keys())
w=csv.DictWriter(open(dst,'w',encoding='utf-8-sig',newline=''),fieldnames=cols);w.writeheader();w.writerows(out)
print(cnt)
print(collections.Counter(r['localidade'] for r in out if r['grupo_local'].startswith('B')).most_common())
print(collections.Counter(r['local_citado'] for r in out if r['grupo_local'].startswith('C')).most_common())
