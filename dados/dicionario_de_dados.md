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
