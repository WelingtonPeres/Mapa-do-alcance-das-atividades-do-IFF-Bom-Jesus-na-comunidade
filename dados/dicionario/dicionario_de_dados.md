# Dicionário de dados

## `dados/brutos/atividades.csv`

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
| `publico` | categoria | `Interno` ou `Externo`. Na v12 o texto vinha com uma explicação entre parênteses; a v13 mantém só a palavra. |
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

## v13: base única antes da separação (histórico, só no git)

Versão tratada da base bruta. É a base de referência para mapas e gráficos. O dicionário completo, com tipo, origem, exemplos e quantas linhas estão preenchidas em cada coluna, está em [`dicionario_de_dados.xlsx`](dicionario_de_dados.xlsx).

- **Linhas:** 1.243 atividades (a bruta tem 1.270). Saíram as 27 atividades cuja notícia não foi encontrada no site do campus, porque a base exige que toda linha tenha o link da fonte.
- **Mesmas colunas da base bruta**, menos `observacao` (estava vazia).
- **Codificação:** UTF-8 com BOM, separador vírgula.

**Mudanças da v13 em relação à v12** (a v12 e a v13 saíram das pastas e ficam só no git):

- `publico`: só `Externo` ou `Interno`.
- `camada`: só o nome (`Bom Jesus do Itabapoana`, `Entorno`, `Sudeste`, `Brasil`, `Mundo`, `Online`, `Sem local informado`), sem o número. Os números 0 a 9 valem só para a base bruta.
- `bairro_padrao` virou `bairro_distrito`, só com o nome. Notas como "distrito a confirmar" foram para `status_bairro`, e "a confirmar" deixou de ser valor (a célula fica vazia).
- `usar_no_mapa`: só `sim` ou `não`. A precisão do ponto fica em `precisao_padrao`.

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
| `bairro_distrito` | Bairro ou distrito, só o nome (`Centro`, `Rosal`, `Asa Branca`…). Para o campus aparece `Lia Márcia`, só para localizar o campus. Fica vazio quando o local ainda está a confirmar; a situação está em `status_bairro`. Chamava-se `bairro_padrao` na v12. |
| `usar_no_mapa` | `sim` ou `não`: se a linha tem coordenada e lugar específico e pode virar ponto. A exatidão do ponto está só em `precisao_padrao`; o campus se identifica por `unidade_analise`. |
| `link_noticia` | Endereço da notícia no site do campus. Preenchido em todas as linhas. |
| `link_confianca` | `alta` (data e título batem) ou `media` (data bate e o assunto confere, sem leitura do texto completo). |

`atividades_base_principal_v13.geojson` traz só as linhas com `usar_no_mapa` = `sim`, em pontos, para abrir direto no QGIS.

## v13: bases por mapa (histórico, só no git)

Uma base para cada mapa, todas geradas a partir da base principal.

- `bases_por_mapa.xlsx`: uma aba por mapa (Bom Jesus, Entorno, Sudeste, Brasil, Mundo) e o resumo do campus por ano.
- `mapa1_bom_jesus`: todos os dados de Bom Jesus do Itabapoana numa base só, 947 linhas: 855 no campus (440 abertas à comunidade, 415 internas), 53 em locais nomeados fora do campus e 39 sem lugar informado. A coluna `unidade_analise` separa os grupos; para contar por bairro use só `Local nomeado (fora do campus)`, porque as 855 do campus caem no mesmo ponto. O GeoJSON traz os 908 com `usar_no_mapa` = `sim`.
- `mapa2_entorno`, `mapa3_sudeste`, `mapa4_brasil`, `mapa5_mundo`: atividades de cada camada, em escala de município.
- `grafico_campus_por_ano.csv`: atividades do campus por ano e público.

Cada mapa vem em `.csv` (com `lat` e `lng`) e `.geojson`.

## `processados/bom_jesus/atividades_bom_jesus.csv` e `processados/fora/atividades_fora.csv`

A base principal v13 separada em duas, com a revisão manual das 63 notícias sem lugar (`dados/conferencia/conferir_sem_lugar_analisado.csv`) já aplicada. Geradas por `scripts/separar_bom_jesus.py`. Cada uma tem também um `.geojson` com as linhas `usar_no_mapa` = `sim`. Linhas com `usar_no_mapa` = `não` ficam com `lat` e `lng` vazios.

**`atividades_bom_jesus`** (946 linhas): tudo de Bom Jesus do Itabapoana e de Bom Jesus do Norte (ES), que a base trata como a mesma cidade. Tem todas as colunas da v13 mais três, logo depois de `bairro_distrito`:

| Coluna | Descrição |
|---|---|
| `municipio` | `Bom Jesus do Itabapoana` ou `Bom Jesus do Norte (ES)`. |
| `rua` | Logradouro e número, só quando o endereço é claro (`Rua Buarque Nazaret, 151`, `Praça Governador Portela`). Vazio nos demais. |
| `ponto_referencia` | Nome do lugar, para quando o endereço não é claro (`Parque das Águas`, `Laboratórios do Campus Bom Jesus`, `Rio Itabapoana`). |

O bairro continua em `bairro_distrito`. Lugar nomeado que não foi localizado vira `Sem local informado` em `unidade_analise`.

**`pontos_por_lugar`** (`processados/bom_jesus/`): atividades de Bom Jesus contadas por lugar, para o mapa de pontos proporcionais. Colunas: `id_ponto`, `grupo` (Campus ou Fora do campus), `zona` (Campus; Cidade = até 5 km do campus, incluindo Bom Jesus do Norte; Distritos = mais longe), `lugar`, `lugares_no_ponto`, `bairro_distrito`, `municipio`, `n`, `n_externo`, `n_interno`, uma coluna por tipo (`t_eventos`, `t_extensao`, `t_cursos`, `t_esporte_cultura`, `t_premiacoes`, `t_pesquisa`, `t_parcerias`), `tipo_moda` (tipo mais frequente no ponto; "Empate" quando dois ou mais tipos têm a mesma contagem máxima), `tipo_moda_n`, `ano_min`, `ano_max`, `precisao_padrao`. Lugares iguais com pontos muito próximos foram juntados. O Rio Itabapoana conta como campus.

**`atividades_fora`** (297 linhas): todo o resto, na mesma estrutura da v13 e sem campos de bairro, rua ou lugar. O ponto é sempre o centro do município. Há também um GeoJSON por camada (`fora_entorno`, `fora_sudeste`, `fora_brasil`, `fora_mundo`); Online e Sem local informado não têm ponto.
