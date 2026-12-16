import pandas as pd
d=pd.read_csv('/home/claude/out3/atividades_iff_bom_jesus_v7.csv',dtype=str)
ib=pd.read_csv('/home/claude/ibge/all/Agregados_por_bairros_basico_BR.csv',sep=';',encoding='latin1',dtype=str)
ib=ib[ib.CD_MUN=='3300605'][['CD_BAIRRO','NM_BAIRRO','v0001']]
cod={'Lia Márcia':'3300605005','Centro':'3300605001','Pimentel Marques':'3300605010','Asa Branca (Jorge Assis de Oliveira)':'3300605002'}
nmi=dict(zip(ib.CD_BAIRRO,ib.NM_BAIRRO))
d.insert(0,'id_atividade',['A%04d'%(i+1) for i in range(len(d))])
d['cd_municipio_ibge']=''
d['cd_bairro_ibge']='';d['nm_bairro_ibge']='';d['distrito']='';d['status_bairro']=''
for i,r in d.iterrows():
    if not r.camada.startswith('1'):
        d.at[i,'status_bairro']='não se aplica (fora da camada 1)';continue
    b=r.bairro if isinstance(r.bairro,str) else ''
    g=r.grupo_local
    if g.startswith('C'):
        d.at[i,'status_bairro']='sem local (grupo C)';continue
    if b in cod:
        d.at[i,'cd_municipio_ibge']='3300605'
        d.at[i,'cd_bairro_ibge']=cod[b];d.at[i,'nm_bairro_ibge']=nmi[cod[b]]
        d.at[i,'distrito']='Bom Jesus do Itabapoana'
        d.at[i,'status_bairro']='confirmado (endereço no Google Maps)' if r.base_endereco=='Google Maps' else 'confirmado'
    elif b.startswith('Centro,') or b.startswith('Bom Jesus do Norte') or r.localidade=='Bom Jesus do Norte (ES)':
        d.at[i,'status_bairro']='fora do município (Bom Jesus do Norte-ES, tratado como mesma cidade)'
    elif 'Rosal' in b:
        d.at[i,'distrito']='Rosal';d.at[i,'cd_municipio_ibge']='3300605'
        d.at[i,'status_bairro']='distrito rural (ponto central); fora da malha de bairros'
    elif r.localidade=='Arraial Novo':
        d.at[i,'distrito']='a confirmar (Pirapetinga de Bom Jesus ou Calheiros)';d.at[i,'cd_municipio_ibge']='3300605'
        d.at[i,'status_bairro']='distrito rural (ponto central); fora da malha de bairros'
    elif r.localidade in('Praça da Bíblia','Lago José Neves (Laguinho)'):
        d.at[i,'cd_municipio_ibge']='3300605';d.at[i,'distrito']='Bom Jesus do Itabapoana'
        d.at[i,'status_bairro']='pendente: bairro IBGE a definir com a malha'
    elif r.localidade=='Rio Itabapoana':
        d.at[i,'status_bairro']='não se aplica (lugar natural sem bairro)'
    else:
        d.at[i,'cd_municipio_ibge']='3300605'
        d.at[i,'status_bairro']='pendente: local a confirmar'
d['link_noticia']=''
d.to_csv('/home/claude/out3/atividades_iff_bom_jesus_v8.csv',index=False)
print(d.status_bairro.value_counts().to_string())
print(d[d.cd_bairro_ibge!=''].groupby(['cd_bairro_ibge','nm_bairro_ibge']).size())
