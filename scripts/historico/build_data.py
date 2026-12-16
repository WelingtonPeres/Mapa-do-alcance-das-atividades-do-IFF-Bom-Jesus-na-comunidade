import csv, math, sys, os
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
CAMPUS = (-21.1339, -41.6800)

# lugar canônico -> (lat, lng, país/UF)
P = {
 "Bom Jesus do Itabapoana": (-21.1339, -41.6800),
 "Rosal": (-20.99, -41.88), "Itaperuna": (-21.2055, -41.8879), "Pirapetinga (Itaperuna)": (-21.30, -41.95),
 "Laje do Muriaé": (-21.2158, -42.1233), "Italva": (-21.4244, -41.7061), "Cambuci": (-21.5717, -41.9172),
 "Natividade": (-21.0386, -41.9697), "Varre-Sai": (-20.9269, -41.8666),
 "Apiacá (ES)": (-21.1500, -41.5667), "São José do Calçado (ES)": (-21.0258, -41.6544),
 "Mimoso do Sul (ES)": (-21.0628, -41.3617), "Cachoeiro de Itapemirim (ES)": (-20.8489, -41.1128),
 "Alegre (ES)": (-20.7586, -41.5333), "Venda Nova do Imigrante (ES)": (-20.3267, -41.1367),
 "Santa Teresa (ES)": (-19.9358, -40.6003), "Alfredo Chaves (ES)": (-20.6372, -40.7506),
 "Vitória (ES)": (-20.3155, -40.3128), "Espírito Santo (geral)": (-19.8, -40.6),
 "Caparaó (ES/MG)": (-20.6, -41.85), "Montanha (ES)": (-18.13, -40.37), "Afonso Cláudio (ES)": (-20.0775, -41.1264),
 "Campos dos Goytacazes": (-21.7545, -41.3244), "Santo Eduardo (Campos)": (-21.30, -41.25),
 "Santo Antônio de Pádua": (-21.5378, -42.1819), "Santa Maria Madalena": (-21.9564, -42.0053),
 "São Francisco do Itabapoana": (-21.4717, -41.1089), "Quissamã": (-22.1053, -41.4694), "Macaé": (-22.3708, -41.7869),
 "Rio de Janeiro": (-22.9068, -43.1729), "Petrópolis": (-22.505, -43.1789), "Teresópolis": (-22.4122, -42.9656),
 "Paraty": (-23.2178, -44.7131), "Noroeste Fluminense (região)": (-21.2, -41.9),
 "Viçosa (MG)": (-20.7546, -42.8806), "Juiz de Fora (MG)": (-21.7642, -43.3503), "Belo Horizonte (MG)": (-19.9167, -43.9345),
 "Brasília (DF)": (-15.7939, -47.8828), "Salvador (BA)": (-12.9777, -38.5016), "Florianópolis (SC)": (-27.5954, -48.548),
 "Foz do Iguaçu (PR)": (-25.5163, -54.5854), "Quixadá (CE)": (-4.9686, -39.0156), "Novo Hamburgo (RS)": (-29.6783, -51.1306),
 "Pomerode (SC)": (-26.7408, -49.1764), "Belém (PA)": (-1.4558, -48.4902), "São Paulo (SP)": (-23.5505, -46.6333),
 "Jundiaí (SP)": (-23.1857, -46.8978), "Barretos (SP)": (-20.5573, -48.5678),
 "Boston (EUA)": (42.3601, -71.0589), "Portugal": (41.8058, -6.7572), "Espanha": (40.4168, -3.7038),
 "Canadá": (45.4215, -75.6972), "Moçambique": (-25.9692, 32.5732), "Colômbia": (4.711, -74.0721),
 "Irlanda": (53.3498, -6.2603), "EUA (LIGO)": (30.56, -90.77), "França": (48.8566, 2.3522),
 "Zâmbia": (-15.3875, 28.3228), "Austrália": (-33.8688, 151.2093), "Argentina": (-34.6037, -58.3816),
}
CAT = {"extensao": "Extensão e ações na comunidade", "curso_aberto": "Cursos abertos", "evento": "Eventos",
       "pesquisa_inovacao": "Pesquisa e inovação", "parceria": "Parcerias", "esporte_cultura": "Esporte e cultura",
       "premiacao": "Premiações", "selecao_admin": "Seleções e editais", "gestao_interna": "Gestão interna"}

# data | categoria | lugar canônico | título curto
RAW = """
2026-11-24|premiacao|Rio de Janeiro|Estudante recebe menção honrosa em jornada do Observatório Nacional
2026-11-23|premiacao|Brasília (DF)|Estudantes ganham prêmio nacional da Anatel
2026-11-10|pesquisa_inovacao|Quixadá (CE)|Pesquisas apresentadas no simpósio de IHC
2026-10-23|premiacao|Campos dos Goytacazes|Trabalhos premiados na Mostra de Extensão UENF/UFF/UFRRJ
2026-08-19|pesquisa_inovacao|Rio de Janeiro|Nove projetos levados à Rio Innovation Week
2026-08-05|extensao|Italva|Capacitação a grupo da Comunidade Bethânia
2026-07-20|extensao|Santa Teresa (ES)|Visita técnica de alunos de Alimentos
2026-07-20|extensao|Espírito Santo (geral)|Alunos visitam Incaper e empresa de mudas
2026-06-29|pesquisa_inovacao|Campos dos Goytacazes|Melhorias na irrigação de pastagens
2026-06-19|pesquisa_inovacao|Espírito Santo (geral)|Orientação sobre edital da FAPES
2026-06-11|pesquisa_inovacao|Varre-Sai|Visita da antropóloga Delma Pessanha Neves
2026-05-08|evento|Florianópolis (SC)|Projetos no Computer On The Beach
2025-12-27|premiacao|Belém (PA)|Projeto premiado no Pará
2025-12-16|extensao|Macaé|Parceria intercampi em agroecologia
2025-12-15|extensao|Rio de Janeiro|Projetos na FECTI
2025-11-21|evento|Noroeste Fluminense (região)|Simpósio de cafeicultura regional
2025-11-18|extensao|Italva|Alunas de padaria visitam Comunidade Bethânia
2025-11-06|pesquisa_inovacao|Foz do Iguaçu (PR)|Projetos no Latinoware 2025
2025-10-21|evento|Salvador (BA)|Projetos no SBGames
2025-10-08|extensao|Campos dos Goytacazes|Turma de Informática conhece a UENF
2025-08-06|esporte_cultura|Bom Jesus do Itabapoana|Piquenique literário no Lago José Neves
2025-07-14|extensao|Bom Jesus do Itabapoana|Ciência na Praça: expositores
2025-06-24|esporte_cultura|Rio de Janeiro|Estudantes na Bienal do Livro
2025-06-03|extensao|Viçosa (MG)|Alunos de Informática visitam a UFV
2025-05-07|evento|Bom Jesus do Itabapoana|Feira Regional de Agroecologia
2025-05-06|evento|Bom Jesus do Itabapoana|Cafeteria Escola reinaugurada
2025-04-15|parceria|Portugal|Mobilidade acadêmica no IPB
2025-04-10|evento|Bom Jesus do Itabapoana|Pesque e Pague no Lago José Neves
2025-03-07|evento|Bom Jesus do Itabapoana|III Ciclo de Diálogos
2025-02-13|pesquisa_inovacao|Bom Jesus do Itabapoana|Pesquisa sobre Patrimônio Histórico
2024-12-17|premiacao|Rio de Janeiro|Projeto premiado na XVIII Fecti
2024-12-09|evento|Brasília (DF)|4ª Semana Nacional da EPT
2024-11-27|evento|Rio de Janeiro|Café do Agrícola no Rio Coffee Nation
2024-11-12|evento|Rio de Janeiro|Projeto apresentado no CBIE
2024-11-01|parceria|Portugal|Mobilidade Estudantil em Portugal
2024-10-30|extensao|Bom Jesus do Itabapoana|Prolecaf capacita cooperados
2024-10-29|premiacao|Campos dos Goytacazes|Equipe de robótica em 2º lugar
2024-10-10|premiacao|Pomerode (SC)|Projeto premiado em evento nacional
2024-09-19|extensao|Bom Jesus do Itabapoana|Ação de limpeza do Rio Itabapoana
2024-09-04|extensao|Itaperuna|Horta em escola municipal
2024-08-20|evento|Bom Jesus do Itabapoana|Estudantes na Expocavil
2024-08-19|evento|Bom Jesus do Itabapoana|Desfile cívico
2024-08-14|evento|Viçosa (MG)|Simpósio Integrado na UFV
2024-08-13|extensao|Viçosa (MG)|Alunos visitam a UFV
2024-08-13|evento|Bom Jesus do Itabapoana|Ciência na Praça
2024-08-08|evento|Bom Jesus do Itabapoana|Participação no Ciência na Praça
2024-07-18|extensao|Bom Jesus do Itabapoana|Cineclube Debates na praça
2024-07-17|parceria|Bom Jesus do Itabapoana|Cavil seleciona bolsistas egressos
2024-07-04|parceria|Colômbia|Estudantes da UNITEC compartilham experiência
2024-06-26|premiacao|Barretos (SP)|Medalhas no IFSP Barretos
2024-04-29|extensao|Cambuci|Curso Escola da Terra
2024-04-24|parceria|Portugal|Intercâmbio no IPB
2024-04-08|evento|Cachoeiro de Itapemirim (ES)|Estudantes e egressos jurados
2024-02-26|evento|Campos dos Goytacazes|Docentes participam de evento
2024-02-09|extensao|Teresópolis|Formandos visitam empresa de software
2024-02-07|parceria|Portugal|Estudante inicia jornada em Portugal
2023-12-26|premiacao|Rio de Janeiro|Medalha de bronze em olimpíada
2023-12-21|extensao|Bom Jesus do Itabapoana|Ações em parceria com a prefeitura
2023-12-15|evento|Santa Maria Madalena|Oficinas de apicultura
2023-12-12|premiacao|Espanha|Professora em intercâmbio
2023-12-05|esporte_cultura|Paraty|Lançamento de livro na Flip
2023-12-04|evento|Rio de Janeiro|Projetos na FECTI
2023-11-30|extensao|Rio de Janeiro|Informática visita Bondinho Pão de Açúcar
2023-11-28|parceria|Bom Jesus do Itabapoana|Jovens Aprendizes na Cavil
2023-11-06|pesquisa_inovacao|Novo Hamburgo (RS)|Alunos na Mostratec
2023-10-05|evento|Santo Eduardo (Campos)|Estudantes de Agropecuária em evento
2023-09-19|parceria|Irlanda|Professora participa de atividade na Irlanda
2023-09-14|premiacao|Brasília (DF)|Equipe conquista medalha
2023-08-18|parceria|Afonso Cláudio (ES)|Campus recebe visita de empresário
2023-07-27|parceria|EUA (LIGO)|Professora em capacitação no LIGO
2023-07-24|curso_aberto|Campos dos Goytacazes|Curso na Semana da UENF
2023-07-17|curso_aberto|Bom Jesus do Itabapoana|Curso de Cafeicultor (Ponte do Itabapoana)
2023-06-30|extensao|Laje do Muriaé|Visita à Piscicultura Sol Nascente
2023-06-27|curso_aberto|Pirapetinga (Itaperuna)|Aula inaugural de curso em escola municipal
2023-06-22|evento|Rio de Janeiro|Estudantes participam de evento
2023-06-19|evento|Campos dos Goytacazes|Formatura de turmas no Campus Guarus
2023-05-30|curso_aberto|Pirapetinga (Itaperuna)|Curso gratuito de Horticultor
2023-05-25|extensao|Pirapetinga (Itaperuna)|Oficina com estudantes de Pirapetinga
2023-05-05|extensao|Campos dos Goytacazes|Curso de apicultura em escola técnica
2023-05-02|curso_aberto|Mimoso do Sul (ES)|Curso de inseminação bovina em assentamento
2023-04-05|extensao|Bom Jesus do Itabapoana|Estudantes visitam centro histórico
2023-03-20|premiacao|São Paulo (SP)|Projeto finalista na Febrace
2023-03-09|extensao|Mimoso do Sul (ES)|Oficina sobre silagem
2023-02-15|extensao|São José do Calçado (ES)|Produtores recebem mudas de café
2022-12-31|parceria|Canadá|Mobilidade acadêmica no Canadá
2022-12-20|premiacao|Portugal|Alunos em 3º lugar em Portugal
2022-12-16|premiacao|Espanha|2º lugar em concurso espanhol
2022-12-14|extensao|Petrópolis|Visita ao supercomputador Santos Dumont
2022-12-13|extensao|Venda Nova do Imigrante (ES)|Formandos visitam agroindústrias
2022-11-30|premiacao|Santo Antônio de Pádua|Projeto em 1º lugar na Jornada
2022-11-29|extensao|Rio de Janeiro|Aula de campo no centro do Rio
2022-11-25|esporte_cultura|Itaperuna|Estreia no basquete masculino
2022-11-22|evento|Belo Horizonte (MG)|Semana Internacional do Café
2022-10-18|extensao|Apiacá (ES)|Curso de inseminação artificial
2022-10-15|evento|Bom Jesus do Itabapoana|I PedalIFF abre a Mostra
2022-10-10|extensao|Juiz de Fora (MG)|Visita à Embrapa Gado de Leite
2022-10-05|evento|Bom Jesus do Itabapoana|Dia de Campo sobre café
2022-10-05|evento|Bom Jesus do Itabapoana|I PedalIFF reúne a comunidade
2022-09-28|extensao|Bom Jesus do Itabapoana|Horta no CAPS
2022-09-22|extensao|Varre-Sai|Escolas visitam o campus
2022-09-12|evento|Rosal|Apoio à II Mostra de Cafés Especiais
2022-08-18|premiacao|Bom Jesus do Itabapoana|3º lugar em concurso leiteiro na ExpoCavil
2022-07-25|parceria|Portugal|Dupla diplomação em Portugal
2022-07-18|extensao|Campos dos Goytacazes|Alunos de Alimentos visitam a UENF
2022-07-14|extensao|Cambuci|Curso de apicultura
2022-07-11|premiacao|Jundiaí (SP)|Equipes avançam na Obap
2022-06-28|evento|São Paulo (SP)|Estudantes em feiras em São Paulo
2022-06-14|extensao|Venda Nova do Imigrante (ES)|Formandos na 6ª FAVESU
2022-06-02|extensao|Caparaó (ES/MG)|Visita técnica do curso de Cafeicultor
2022-05-24|parceria|Campos dos Goytacazes|Alunos de Veterinária no campus
2022-05-11|evento|Rosal|Colação de grau de Agropecuária
2022-04-29|curso_aberto|São José do Calçado (ES)|Aula inaugural do curso de Cafeicultor
2022-04-29|evento|Boston (EUA)|Egressa embaixadora da Brazil Conference
2022-03-14|parceria|Portugal|Intercâmbio em Portugal
2022-03-07|evento|São Paulo (SP)|Jornada de Literatura da USP
2022-02-25|extensao|Petrópolis|Doações enviadas após as chuvas
2022-01-26|parceria|Campos dos Goytacazes|Parceria com a UENF em reserva legal
2021-12-24|extensao|Rosal|Identificação de árvores no Parque Sabiá-Laranjeira
2021-12-14|premiacao|Rio de Janeiro|Projetos premiados na XV FECTI
2021-12-10|premiacao|Rio de Janeiro|Campeão no Concurso de Cafés Especiais
2021-11-08|parceria|São Paulo (SP)|Seeds for the Future da Huawei
2021-10-08|parceria|Portugal|Mobilidade no IPB
2021-06-16|evento|Bom Jesus do Itabapoana|Ciclo de palestras da bacia do Itabapoana
2021-03-17|pesquisa_inovacao|França|Revista francesa publica texto do Nugedis
2021-03-02|parceria|Portugal|Primeiro TCC com instituição portuguesa
2020-10-08|parceria|Apiacá (ES)|Curso FIC de Tecnologias
2020-08-28|curso_aberto|Noroeste Fluminense (região)|Capacitação online para educadores
2020-08-21|evento|Campos dos Goytacazes|Professor em live sobre Ouro do Cerrado
2020-01-29|extensao|Noroeste Fluminense (região)|Apoio à Marinha após enchente
2019-11-18|parceria|Venda Nova do Imigrante (ES)|Desafio Fotográfico gera curso
2019-11-11|extensao|Mimoso do Sul (ES)|Visitas guiadas ao campus
2019-10-16|esporte_cultura|Itaperuna|Vôlei contra o Campus Itaperuna
2019-09-24|curso_aberto|Rosal|Aula inaugural de técnico em Agropecuária
2019-09-24|parceria|Portugal|Dupla diplomação em Portugal
2019-07-19|evento|Rio de Janeiro|Estudante lança livro na Bienal
2019-07-10|extensao|São Francisco do Itabapoana|Curso de beneficiamento de polpa
2019-07-10|pesquisa_inovacao|França|Professora apresenta pesquisa em congresso
2019-06-25|extensao|Vitória (ES)|Visita a estações de tratamento
2019-06-03|extensao|Rosal|Visita a fazenda produtora de uvas
2019-05-10|curso_aberto|Cambuci|Curso de colheita de mel
2019-05-08|evento|Santo Antônio de Pádua|Institutos Federais em livro
2019-04-29|evento|Campos dos Goytacazes|Lançamento com Gaudêncio Frigotto
2019-04-08|curso_aberto|Natividade|Curso de motosserra
2018-11-22|parceria|Moçambique|Professoras moçambicanas qualificadas
2018-11-20|parceria|Rio de Janeiro|AlQualis Jr. na RioJunior
2018-11-06|curso_aberto|Rosal|Curso técnico concomitante
2018-10-30|premiacao|Novo Hamburgo (RS)|Projeto premiado em feira de ciências
2018-10-30|evento|Bom Jesus do Itabapoana|Feira de Economia Solidária
2018-10-30|extensao|Viçosa (MG)|Visita à UFV
2018-10-25|extensao|Bom Jesus do Itabapoana|Doações ao Hospital São Vicente de Paulo
2018-09-27|evento|Campos dos Goytacazes|Encontro de Empresas Juniores
2018-09-27|pesquisa_inovacao|Austrália|Maionese do campus em evento
2018-07-16|parceria|Noroeste Fluminense (região)|Projeto com o Incra
2018-07-03|extensao|Bom Jesus do Itabapoana|Educação ambiental
2018-06-25|evento|Bom Jesus do Itabapoana|Arraiá do Agrícola
2018-05-26|curso_aberto|Apiacá (ES)|Curso FIC de Cafeicultura
2018-05-24|esporte_cultura|Santo Antônio de Pádua|Encontro de Cultura do IFF
2018-05-16|extensao|Varre-Sai|Capacitação a produtores (Aproenf)
2018-04-19|evento|Cachoeiro de Itapemirim (ES)|Arduino Day
2018-03-16|extensao|Apiacá (ES)|Curso FIC capacita produtores
2018-01-04|extensao|Noroeste Fluminense (região)|Recuperação de nascentes
2017-12-26|extensao|Apiacá (ES)|Capacitação de agricultores
2017-12-13|evento|Santo Antônio de Pádua|Jovens Talentos em evento regional
2017-11-29|extensao|Varre-Sai|Capacitação a produtores (Aproenf)
2017-11-16|extensao|Italva|Capacitação a jovens da Comunidade Bethânia
2017-11-13|parceria|Zâmbia|Projeto de escola agrícola
2017-11-06|evento|Portugal|Professores em evento científico
2017-10-23|extensao|Venda Nova do Imigrante (ES)|Visita a agroindústrias
2017-10-05|parceria|Moçambique|Profissionais moçambicanos no IFF
2017-10-03|extensao|Quissamã|Relatório quilombola
2017-08-30|esporte_cultura|Campos dos Goytacazes|JIF Sudeste de atletismo
2017-08-09|extensao|Alegre (ES)|Projeto da UFES
2017-07-17|extensao|Caparaó (ES/MG)|Visitas técnicas de Meio Ambiente
2017-06-30|extensao|Venda Nova do Imigrante (ES)|Visita a propriedades
2017-06-14|extensao|Bom Jesus do Itabapoana|Servidores ajudam o Lar dos Idosos
2017-06-14|evento|Bom Jesus do Itabapoana|Arraiá do Agrícola
2017-06-12|premiacao|Bom Jesus do Itabapoana|Rotary premia alunos em redação
2017-05-31|curso_aberto|Bom Jesus do Itabapoana|Curso FIC de Cafeicultura (Arraial Novo)
2017-05-02|parceria|Moçambique|Capacitação de profissionais
2017-04-13|evento|Brasília (DF)|Incubadora em seminário nacional
2017-03-28|parceria|Varre-Sai|Acordo de cooperação com a Aproenf
2017-03-28|extensao|Noroeste Fluminense (região)|Mutirão agroflorestal
2017-02-13|parceria|Bom Jesus do Itabapoana|Embrapii apresentada a industriais
2016-11-17|parceria|Portugal|Graduação sanduíche em Portugal
2016-10-26|parceria|Italva|Parceria com a prefeitura de Italva
2016-10-11|extensao|Bom Jesus do Itabapoana|Doação ao Hospital São Vicente de Paulo
2016-09-30|premiacao|Noroeste Fluminense (região)|Campo das Ideias premia vencedores
2016-09-23|esporte_cultura|Rio de Janeiro|Alunos assistem às paraolimpíadas
2016-09-12|extensao|Italva|Competição de ideias com produtores
2016-08-26|evento|Rio de Janeiro|Palestra sobre educação finlandesa
2016-08-18|evento|Bom Jesus do Itabapoana|Desfile escolar na Festa de Agosto
2016-08-16|parceria|Portugal|Intercâmbio no IPB
2016-07-20|evento|Belo Horizonte (MG)|WorldSkills nacional
2016-07-15|extensao|Bom Jesus do Itabapoana|Caldo solidário na praça
2016-06-24|premiacao|Bom Jesus do Itabapoana|13 troféus nos Jogos Estudantis
2016-02-19|extensao|Itaperuna|Visita técnica
2016-01-25|evento|Campos dos Goytacazes|Palestra no Campus Guarus
2016-01-04|evento|Vitória (ES)|Seminário sobre crise hídrica
2015-12-22|parceria|Montanha (ES)|Campus indicado como referência pelo IFES
2015-12-12|extensao|Bom Jesus do Itabapoana|Projeto ensina lógica e programação
2015-12-11|evento|Rio de Janeiro|Jornada Jovens Talentos da Faperj
2015-12-10|extensao|Alfredo Chaves (ES)|Visita técnica de servidores
2015-12-09|extensao|São Francisco do Itabapoana|Projeto capacita agricultores familiares
2015-11-30|extensao|São Francisco do Itabapoana|Projeto capacita agricultores familiares
2015-11-23|extensao|Bom Jesus do Itabapoana|Limpeza do Rio Itabapoana
2015-11-04|evento|Argentina|Unati promove atividade na Argentina
2015-11-03|extensao|Bom Jesus do Itabapoana|Projeto Ensinando inicia atividades
2015-11-03|evento|Novo Hamburgo (RS)|Participação em evento internacional
2015-10-26|extensao|Bom Jesus do Itabapoana|Estudantes de escola estadual conhecem o campus
2015-10-23|extensao|Bom Jesus do Itabapoana|Alunos da APAE visitam o campus
2015-05-27|extensao|Bom Jesus do Itabapoana|Gincana com alunos
2009-08-14|premiacao|Bom Jesus do Itabapoana|Festival da Canção premia alunos
"""

FOREIGN = {"Boston (EUA)", "Portugal", "Espanha", "Canadá", "Moçambique", "Colômbia", "Irlanda", "EUA (LIGO)",
           "França", "Zâmbia", "Austrália", "Argentina"}

def hav(a, b):
    R = 6371.0
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dphi, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dphi/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*R*math.asin(math.sqrt(h))

def faixa(place, d):
    if place == "Bom Jesus do Itabapoana": return "1. No município"
    if d <= 50: return "2. Entorno (até 50 km)"
    if d <= 150: return "3. Região (50 a 150 km)"
    if d <= 600: return "4. Estado e vizinhos (150 a 600 km)"
    if place in FOREIGN: return "6. Exterior"
    return "5. Brasil (acima de 600 km)"

rows = []
for line in RAW.strip().splitlines():
    dt, cat, place, tit = [x.strip() for x in line.split("|")]
    lat, lng = P[place]
    d = round(hav(CAMPUS, (lat, lng)), 1) if place != "Bom Jesus do Itabapoana" else 0.0
    rows.append([dt, dt[:4], cat, CAT[cat], place, lat, lng, d, faixa(place, d), tit])
rows.sort(key=lambda r: r[0], reverse=True)
with open(f"{OUT}/acoes.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["data","ano","categoria","categoria_nome","lugar","lat","lng","dist_km","faixa","titulo"])
    w.writerows(rows)

# contagens por ano e categoria (somadas das páginas lidas):
# ordem: extensao, curso_aberto, evento, pesquisa_inovacao, parceria, esporte_cultura, premiacao, selecao_admin, gestao_interna
ORDER = ["extensao","curso_aberto","evento","pesquisa_inovacao","parceria","esporte_cultura","premiacao","selecao_admin","gestao_interna"]
PAGES = """
2026:1,4,5,2,1,4,3,2,8
2026:1,2,11,3,1,0,3,7,2
2026:4,0,8,4,2,2,1,3,6
2026:1,3,5,0,1,1,1,12,6
2025:6,0,8,4,2,2,4,0,4
2025:5,3,11,0,0,0,2,3,6
2025:3,4,6,1,1,3,0,7,5
2025:2,4,4,1,4,1,1,7,6
2025:1,2,8,1,1,0,0,12,5
2025:0,0,0,0,0,0,0,1,1
2024:4,1,9,0,1,1,2,6,4
2024:4,1,10,3,1,0,3,6,2
2024:4,2,11,0,0,4,1,4,4
2024:4,1,6,1,3,0,1,9,5
2024:2,1,6,1,2,0,0,6,12
2024:0,0,2,0,0,1,0,2,1
2023:5,0,3,0,1,2,2,5,6
2023:4,0,10,3,2,1,2,5,3
2023:2,4,7,1,1,1,2,6,6
2023:2,2,8,1,1,0,1,9,6
2023:4,4,6,0,1,0,1,7,7
2023:3,2,4,2,0,0,2,10,6
2022:0,0,0,0,1,0,0,0,0
2022:3,0,5,2,1,4,4,8,3
2022:4,1,14,0,0,1,2,5,3
2022:1,1,0,0,2,0,3,0,1
2022:2,1,9,0,1,0,2,11,4
2022:2,2,3,2,2,0,1,9,9
2021:2,1,1,0,0,0,2,11,5
2022:0,1,0,0,0,0,0,6,1
2021:0,1,12,0,2,2,0,6,7
2021:0,0,10,2,0,0,0,13,5
2020:0,0,8,1,1,0,0,2,8
2021:0,1,0,1,1,0,0,3,4
2020:1,1,5,1,0,0,0,3,2
2020:2,0,11,1,0,0,2,8,6
2020:0,0,2,2,1,0,0,4,0
2020:1,0,4,1,0,0,0,4,1
2019:1,1,6,0,1,2,0,2,6
2019:2,1,1,1,1,0,2,3,0
2019:2,2,2,0,0,0,0,2,0
2018:3,2,8,2,2,3,2,5,3
2018:4,4,8,1,2,2,1,4,4
2018:4,2,7,1,2,5,0,7,2
2017:6,0,2,0,2,0,0,0,0
2018:0,0,0,0,0,0,0,0,1
2017:4,1,10,0,0,4,2,7,2
2017:2,1,8,1,1,2,2,6,7
2017:3,2,2,1,2,1,0,15,4
2017:1,0,2,1,1,1,0,8,3
2016:1,0,1,1,2,1,0,4,3
2016:5,0,6,0,2,4,3,4,6
2016:2,0,8,1,1,3,3,4,8
2016:2,1,4,0,0,0,1,12,6
2015:0,0,1,0,1,0,0,2,0
2015:9,1,7,1,0,0,2,5,5
"""
tot = {}
for line in PAGES.strip().splitlines():
    y, vals = line.split(":")
    vals = [int(v) for v in vals.split(",")]
    for c, v in zip(ORDER, vals):
        tot[(y, c)] = tot.get((y, c), 0) + v
with open(f"{OUT}/anual.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["ano","categoria","categoria_nome","noticias"])
    for y in sorted({k[0] for k in tot}):
        for c in ORDER:
            w.writerow([y, c, CAT[c], tot.get((y, c), 0)])
print(len(rows), "acoes;", sum(tot.values()), "noticias lidas")
from collections import Counter
print(Counter(r[8] for r in rows))
print(Counter(r[1] for r in rows))
print(Counter(r[4] for r in rows).most_common(12))
