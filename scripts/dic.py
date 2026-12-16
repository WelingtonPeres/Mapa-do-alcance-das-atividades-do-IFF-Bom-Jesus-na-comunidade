import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
d=pd.read_csv('/home/claude/out3/atividades_iff_bom_jesus_v12.csv',dtype=str).fillna('')
n=len(d)
def fill(c): return int((d[c]!='').sum())
def vals(c,k=8):
    v=d[c][d[c]!=''].value_counts().head(k).index.tolist(); return '; '.join(v)
rows=[
('id_atividade','texto','Identificador único da linha (A0001…). Muda se a base for reordenada; use junto com a versão.','Gerado','A0001, A0002…'),
('data','data AAAA-MM-DD','Data de publicação da notícia no site do campus.','Site do campus','2026-12-09'),
('ano','inteiro','Ano extraído da data.','Derivado de data','2013, 2023, 2025…'),
('tipo','categoria','Classificação temática da atividade (manual/automática a partir do título).','Classificação do projeto',vals('tipo')),
('publico','categoria','Público principal: Interno (comunidade escolar) ou Externo (comunidade).','Classificação do projeto',vals('publico')),
('local_citado','texto livre','Lugar citado na notícia, como aparece no texto.','Notícia',vals('local_citado',5)+'…'),
('camada','categoria','Escala geográfica da atividade (ver aba Códigos).','Classificação do projeto',vals('camada',9)),
('titulo','texto','Título da notícia.','Site do campus','—'),
('lat','decimal','Latitude (graus decimais, WGS84).','Google Maps ou centro do município/distrito','-21.1357815'),
('lng','decimal','Longitude (graus decimais, WGS84).','Idem','-41.6604536'),
('precisao','categoria','Origem/qualidade da coordenada (ver aba Códigos).','Classificação do projeto',vals('precisao',7)),
('grupo_local','categoria','Só na camada 1: A No campus, B Local nomeado, C Só diz que foi feito.','Classificação do projeto',vals('grupo_local')),
('localidade','texto','Nome padronizado do lugar (camada 1).','Google Maps / notícia',vals('localidade',4)+'…'),
('tipo_lugar','categoria','Categoria do lugar: campus, escola, saúde, espaço público, distrito rural…','Classificação do projeto',vals('tipo_lugar',6)+'…'),
('bairro','texto','Bairro como encontrado na fonte (texto livre; pode incluir ressalvas). Para análise use nm_bairro_ibge.','Google Maps / notícia',vals('bairro',4)+'…'),
('endereco','texto','Endereço do lugar.','Google Maps / site da comunidade','Av. Dário Vieira Borges, 235'),
('base_endereco','categoria','Fonte do endereço.','Manual',vals('base_endereco',4)),
('cd_municipio_ibge','texto (7 díg.)','Código IBGE do município. 3300605 = Bom Jesus do Itabapoana. Vazio fora da camada 1 ou fora do município.','IBGE',vals('cd_municipio_ibge')),
('cd_bairro_ibge','texto (10 díg.)','Código do bairro na Malha de Bairros / Agregados por bairros do Censo 2022. Só preenchido quando o bairro foi confirmado.','IBGE, Censo 2022',vals('cd_bairro_ibge',4)),
('nm_bairro_ibge','texto','Nome do bairro no IBGE (pode diferir do usado na cidade).','IBGE, Censo 2022',vals('nm_bairro_ibge',4)),
('distrito','texto','Distrito do município: Bom Jesus do Itabapoana, Calheiros, Carabuçu, Pirapetinga de Bom Jesus, Rosal, Serrinha.','IBGE / pesquisa',vals('distrito',4)),
('status_bairro','categoria','Situação da localização por bairro (ver aba Códigos).','Classificação do projeto',vals('status_bairro',9)),
('unidade_analise','categoria','Unidade para análise por bairro. Campus (aberto à comunidade ou interno) não entra na contagem por bairro; só "Local nomeado (fora do campus)" entra.','Classificação do projeto',vals('unidade_analise',5)),
('local_nome','texto','Nome do lugar para rótulo no mapa (localidade, ou o local citado na notícia).','Classificação do projeto',vals('local_nome',4)),
('precisao_padrao','categoria','Precisão da coordenada, padronizada: endereço/ponto exato, centro do distrito, centro do município, aproximada, sem coordenada.','Classificação do projeto',vals('precisao_padrao',5)),
('bairro_padrao','texto','Bairro com nome padronizado. Campus = Lia Márcia (só para localizar o campus; não entra na análise por bairro). Vazio fora da camada 1.','Classificação do projeto',vals('bairro_padrao',6)),
('usar_no_mapa','categoria','Se a linha pode ser plotada e com que cuidado: ponto exato, campus (ponto único), centro do distrito (aproximado), escala de município/região, ou não (sem coordenada / sem local específico).','Classificação do projeto',vals('usar_no_mapa',6)),
('link_noticia','URL','Endereço da notícia no site do campus (portal1.iff.edu.br/nossos-campi/bom-jesus-do-itabapoana/noticias/...). Vazio quando a notícia não foi achada na listagem.','Site do campus',vals('link_noticia',1)),
('link_confianca','categoria','Confiança do link: alta (data + título batem), media (data bate e o assunto confere, ou única notícia da data; os de título divergente foram revisados um a um), baixa (não usada), sem (não achado).','Cruzamento do projeto',vals('link_confianca',4)),
]
wb=Workbook();ws=wb.active;ws.title='Dicionário'
H=['Coluna','Tipo','Descrição','Origem','Exemplos / valores','Preenchidas',f'% de {n}']
ws.append(H)
for c,t,ds,o,ex in rows:
    f=fill(c) if c in d.columns else 0
    ws.append([c,t,ds,o,ex,f,round(f/n*100,1)])
def style(ws,widths):
    for c in ws[1]: c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='1F4E78');c.alignment=Alignment(wrap_text=True,vertical='center')
    for r in ws.iter_rows(min_row=2):
        for c in r: c.alignment=Alignment(wrap_text=True,vertical='top')
    for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
    ws.freeze_panes='A2'
style(ws,[20,16,60,26,50,12,10])
w2=wb.create_sheet('Códigos');w2.append(['Coluna','Valor','Significado','Linhas'])
cat={
'camada':{'0. Online / remoto':'Atividade a distância, sem lugar físico','1. Bom Jesus do Itabapoana':'Município (inclui Bom Jesus do Norte-ES, tratada como mesma cidade)','2. Entorno (noroeste RJ, ES e MG vizinhos)':'Municípios vizinhos','3. Sudeste':'Outras cidades do Sudeste','4. Brasil':'Outras regiões do Brasil','5. Mundo':'Fora do Brasil','9. Sem local informado':'Notícia sem lugar identificável'},
'grupo_local':{'A. No campus':'Realizada no campus Bom Jesus (ponto fixo no campus)','B. Local nomeado':'Realizada em lugar identificado fora do campus','C. Só diz que foi feito':'Notícia diz que houve ação, sem lugar; vai para análise por tema/ano, sem mapa'},
'precisao':{'Google Maps':'Endereço confirmado no Google Maps','município':'Centro do município (sem lugar exato)','aproximada':'Ponto aproximado, sem confirmação','ponto central do distrito':'Centro do distrito rural','Google Maps (propriedade rural)':'Propriedade rural localizada no Google Maps','endereço do site da comunidade':'Endereço fornecido pela própria instituição','aproximada (centro de Bom Jesus do Norte)':'Centro da cidade vizinha'},
'status_bairro':{k:'' for k in d.status_bairro.unique()},
}
expl={'confirmado (endereço no Google Maps)':'Bairro IBGE atribuído com endereço confirmado','confirmado':'Bairro IBGE atribuído com outra base de endereço','não se aplica (fora da camada 1)':'Atividade fora do município','sem local (grupo C)':'Sem lugar, não entra no mapa','distrito rural (ponto central); fora da malha de bairros':'Rural; usar dados por distrito do IBGE, não por bairro','pendente: bairro IBGE a definir com a malha':'Falta a malha de bairros para decidir em qual bairro cai','pendente: local a confirmar':'Lugar ainda sem endereço','fora do município (Bom Jesus do Norte-ES, tratado como mesma cidade)':'ES; sem código IBGE de bairro do município','não se aplica (lugar natural sem bairro)':'Rio e similares'}
for k,v in expl.items(): cat['status_bairro'][k]=v
for col,m in cat.items():
    for k,ex in m.items(): w2.append([col,k,ex,int((d[col]==k).sum())])
for col in ['tipo','publico','tipo_lugar']:
    for k,c in d[col][d[col]!=''].value_counts().items(): w2.append([col,k,'',int(c)])
style(w2,[18,52,60,10])
w3=wb.create_sheet('Bairros IBGE');w3.append(['Código IBGE','Bairro (IBGE)','População 2022 (v0001)','Domicílios (v0002)','Atividades na base'])
ib=pd.read_csv('/home/claude/ibge/all/Agregados_por_bairros_basico_BR.csv',sep=';',encoding='latin1',dtype=str)
ib=ib[ib.CD_MUN=='3300605']
for _,r in ib.iterrows(): w3.append([r.CD_BAIRRO,r.NM_BAIRRO,int(r.v0001),int(r.v0002),int((d.cd_bairro_ibge==r.CD_BAIRRO).sum())])
style(w3,[16,40,22,18,18])
w4=wb.create_sheet('Pendências');w4.append(['Pendência','Linhas','Como resolver'])
pend=[('Links de confiança baixa (conferir à mão)',int((d.link_confianca=='baixa').sum()),'Abrir o link e confirmar se é a mesma notícia'),
('Praça da Bíblia e Laguinho sem bairro IBGE',int((d.status_bairro=='pendente: bairro IBGE a definir com a malha').sum()),'Cruzar coordenadas com a Malha de Bairros 2022 (RJ) no QGIS'),
('Lugares ainda a confirmar (Fábrica Bousquet, Instituto de Menores, Rotary, Sítio Cerejeiras, CAPS)',int((d.status_bairro=='pendente: local a confirmar').sum()),'Confirmar endereços'),
('Arraial Novo: distrito incerto (Pirapetinga de Bom Jesus ou Calheiros)',int((d.localidade=='Arraial Novo').sum()),'Confirmar com a prefeitura ou o IBGE'),
('Bom Jesus do Norte-ES sem código IBGE',int(d.status_bairro.str.startswith('fora do município').sum()),'Decidir se entra o município do ES como unidade própria'),
('Códigos dos distritos não registrados','14','Baixar arquivos por distrito do IBGE'),
('Coordenadas por município (239) e aproximadas (62)',301,'Refinar quando houver endereço'),
('Classificação feita pelo título, sem leitura da notícia completa',n,'Amostra de validação manual')]
for p in pend: w4.append(list(p))
style(w4,[60,10,60])
wb.save('/home/claude/out3/dicionario_de_dados_iff_bom_jesus_v12.xlsx')
print('ok')
