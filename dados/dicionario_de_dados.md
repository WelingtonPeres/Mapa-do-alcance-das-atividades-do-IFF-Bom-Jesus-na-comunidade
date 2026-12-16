# Dicionário de dados

## `brutos/atividades.csv`

Uma linha por notícia publicada no site do campus Bom Jesus do Itabapoana do IFF, de 2009 a 2026.

- **Codificação:** UTF-8 com BOM, separador vírgula, fim de linha CRLF. Textos com vírgula vêm entre aspas.
- **Linhas:** 1.270 notícias, mais a linha de cabeçalho.
- **Coordenadas:** graus decimais, WGS 84 (EPSG:4326).
- Uma célula vazia quer dizer que a informação não se aplica ou não foi encontrada.

| Coluna | Tipo | Descrição |
|---|---|---|
| `data` | data (AAAA-MM-DD) | Data de publicação da notícia. Vazia quando não foi possível confirmar (ver `observacao`). |
| `ano` | inteiro | Ano da notícia, de 2009 a 2026. Vazio quando a data não foi confirmada. |
| `tipo` | categoria | Natureza da atividade. Valores abaixo. |
| `publico` | categoria | `Interno (comunidade escolar)` ou `Externo (abre para a comunidade)`. |
| `local_citado` | texto | Lugar mencionado na notícia, como aparece nela (por exemplo `campus`, `online`, o nome de uma cidade ou de uma praça). `não informado` ou `não especificado` quando a notícia não cita lugar. |
| `camada` | categoria | Faixa de alcance geográfico do lugar citado. Valores abaixo. |
| `titulo` | texto | Título da notícia no site do campus. |
| `observacao` | texto | Nota sobre a linha. Hoje só aparece `data não confirmada`. |
| `lat` | decimal | Latitude do lugar. Vazia quando não há ponto para marcar (online, sem local). |
| `lng` | decimal | Longitude do lugar. Vazia nos mesmos casos de `lat`. |
| `precisao` | texto | De onde veio a coordenada e quão exata ela é: `Google Maps` (endereço do lugar), `município` (centro da cidade), `ponto central do distrito`, `aproximada`, entre outros. |
| `grupo_local` | categoria | Só para a camada 1. Valores abaixo. Vazio nas demais camadas. |
| `localidade` | texto | Nome do lugar usado para marcar o ponto (por exemplo `Campus Bom Jesus (IFF)`). |
| `tipo_lugar` | categoria | Tipo do lugar marcado: `campus`, `espaço público`, `distrito rural`, `evento/feira`, `escola`, `saúde`, `cultura`, `natureza` e outros. |
| `bairro` | texto | Bairro do lugar em Bom Jesus do Itabapoana. Pode trazer notas como `a confirmar`. |
| `endereco` | texto | Endereço do lugar, quando encontrado. |
| `base_endereco` | texto | Fonte do endereço (por exemplo `Google Maps`, ou `sem local específico na notícia`). |

### Valores de `tipo`

- Eventos
- Extensão e ações com a comunidade
- Cursos e vagas abertas
- Premiações e reconhecimento
- Esporte e cultura
- Pesquisa e inovação
- Parcerias

### Valores de `camada`

| Valor | Significado |
|---|---|
| `1. Bom Jesus do Itabapoana` | Dentro do município, campus incluído |
| `2. Entorno (noroeste RJ, ES e MG vizinhos)` | Municípios da região do campus |
| `3. Sudeste` | Restante do Sudeste |
| `4. Brasil` | Outras regiões do país |
| `5. Mundo` | Fora do Brasil |
| `0. Online / remoto` | Atividade feita pela internet |
| `9. Sem local informado` | A notícia não diz onde foi |

### Valores de `grupo_local` (camada 1)

| Valor | Significado |
|---|---|
| `A. No campus` | Atividade feita no próprio campus |
| `B. Local nomeado` | Atividade num lugar da cidade que a notícia nomeia |
| `C. Só diz que foi feito` | A notícia diz que a atividade aconteceu na cidade, sem dizer onde |

---

## `processados/atividades_base_principal_v12.csv` (base principal)

Versão tratada da base bruta. É a base de referência para mapas e gráficos. O dicionário completo, com tipo, origem, exemplos e quantas linhas estão preenchidas em cada coluna, está em [`dicionario_de_dados_v12.xlsx`](dicionario_de_dados_v12.xlsx).

- **Linhas:** 1.243 atividades (a bruta tem 1.270). Saíram as 27 atividades cuja notícia não foi encontrada no site do campus, porque a base exige que toda linha tenha o link da fonte.
- **Mesmas colunas da base bruta**, menos `observacao` (estava vazia).
- **Codificação:** UTF-8 com BOM, separador vírgula.

Colunas acrescentadas em relação à base bruta:

| Coluna | Descrição |
|---|---|
| `id_atividade` | Identificador único (A0001, A0002, ...). |
| `cd_municipio_ibge` | Código IBGE do município (3300605 = Bom Jesus do Itabapoana). |
| `cd_bairro_ibge`, `nm_bairro_ibge` | Código e nome do bairro no Censo 2022 (Agregados por bairros). Só para bairros confirmados. |
| `distrito` | Distrito do município. |
| `status_bairro` | Situação da localização por bairro (confirmado, pendente, distrito rural, fora do município, não se aplica). |
| `unidade_analise` | `Campus – aberto à comunidade`, `Campus – interno`, `Local nomeado (fora do campus)`, `Sem local informado` ou `fora da camada 1`. Só `Local nomeado` entra na análise por bairro: as atividades no campus caem todas no mesmo ponto (bairro Lia Márcia) e distorceriam a contagem. |
| `local_nome` | Rótulo do lugar para o mapa. |
| `precisao_padrao` | Precisão do ponto em 5 níveis: `endereço/ponto exato`, `centro do distrito`, `centro do município`, `aproximada`, `sem coordenada`. |
| `bairro_padrao` | Bairro com nome padronizado. Para o campus aparece `Lia Márcia`, só para localizar o campus. |
| `usar_no_mapa` | Se a linha pode ser plotada e com que cuidado (`sim – ponto exato`, `sim – campus (ponto único)`, `sim – centro do distrito (aproximado)`, `sim – escala de município/região`, `não – sem coordenada`, `não – sem local específico`). |
| `link_noticia` | Endereço da notícia no site do campus. Preenchido em todas as linhas. |
| `link_confianca` | `alta` (data e título batem) ou `media` (data bate e o assunto confere, sem leitura do texto completo). |

`processados/atividades_base_principal_v12.geojson` traz só as linhas com `usar_no_mapa` começando por `sim`, em pontos, para abrir direto no QGIS.

## `processados/por_mapa/`

Uma base para cada mapa, todas geradas a partir da base principal.

- `bases_por_mapa.xlsx`: uma aba por mapa (Bairros, Entorno, Sudeste, Brasil, Mundo, campus).
- `mapa1_bom_jesus_bairros`: as 53 atividades com local nomeado fora do campus.
- `mapa1_ponto_campus`: um ponto com o total do campus (855 atividades; 440 abertas à comunidade e 415 internas).
- `mapa2_entorno`, `mapa3_sudeste`, `mapa4_brasil`, `mapa5_mundo`: atividades de cada camada, em escala de município.
- `grafico_campus_por_ano.csv`: atividades do campus por ano e público.

Cada mapa vem em `.csv` (com `lat` e `lng`) e `.geojson`.

## `processados/ibge/`

Tabelas do Censo 2022 (Agregados por bairros, IBGE) para os 11 bairros de Bom Jesus do Itabapoana, ligadas pelo código do bairro.

- `alfab_bairros.csv`: população de 15 anos ou mais, analfabetos e taxa de analfabetismo, total e por faixa etária e sexo.
- `saneamento_bairros.csv`: água, esgoto e destino do lixo por bairro.
