# Mapa do alcance das atividades do IFF Bom Jesus na comunidade

Trabalho da disciplina Sociedade e Tecnologia (relatório A2).

## Objetivo

Mapear até onde chegam as atividades do campus Bom Jesus do Itabapoana do Instituto Federal Fluminense (IFF). A base reúne as notícias publicadas no site do campus de 2009 a 2026. Cada notícia virou uma linha, com o tipo de atividade, o público, o lugar citado e as coordenadas desse lugar. O mapa feito no QGIS mostra quais atividades ficam dentro do campus, quais saem para a cidade e quais chegam à região, ao país ou ao exterior.

## Como os dados foram classificados

Cada notícia recebeu estes campos (a descrição completa de todas as colunas está em [`dados/dicionario_de_dados.md`](dados/dicionario_de_dados.md)):

- **tipo**: a natureza da atividade, como evento, extensão e ações com a comunidade, curso ou vaga aberta, premiação, esporte e cultura, pesquisa e inovação, parceria.
- **publico**: se a atividade é interna (comunidade escolar) ou externa (aberta à comunidade).
- **local_citado**: o lugar que a notícia menciona, escrito como aparece nela.
- **camada**: a faixa de alcance geográfico do lugar citado (tabela abaixo).
- **bairro**: o bairro do lugar, quando a atividade é em Bom Jesus do Itabapoana.
- **lat** e **lng**: latitude e longitude do lugar, em graus decimais (WGS 84). A coluna `precisao` diz de onde veio cada coordenada.

### Camadas de alcance

| Camada | Significado |
|---|---|
| 1 | Bom Jesus do Itabapoana |
| 2 | Entorno: noroeste do RJ e municípios vizinhos do ES e de MG |
| 3 | Sudeste |
| 4 | Brasil |
| 5 | Mundo |
| 0 | Online ou remoto |
| 9 | Sem local informado na notícia |

Dentro da camada 1, a coluna `grupo_local` separa as atividades feitas no campus (A), as feitas num lugar nomeado da cidade (B) e as que só dizem que foram feitas, sem lugar (C).

As linhas das camadas 0 e 9, e as que não têm `lat`/`lng`, não viram ponto no mapa. Elas continuam na base para as contagens.

## Estrutura das pastas

```
.
├── README.md
├── .gitignore
├── .gitattributes          # mantém o CSV bruto sem conversão de fim de linha
├── dados/
│   ├── brutos/                 # dados como foram exportados, sem alteração
│   │   └── atividades.csv
│   ├── processados/            # base principal e tudo o que deriva dela
│   │   ├── atividades_base_principal_v12.csv / .geojson
│   │   ├── por_mapa/           # uma base para cada mapa (CSV, GeoJSON e planilha)
│   │   └── ibge/               # tabelas do Censo 2022 por bairro
│   ├── dicionario_de_dados.md  # o que significa cada coluna
│   └── dicionario_de_dados_v12.xlsx  # dicionário completo da base principal
├── qgis/
│   ├── estilos/                # estilos das camadas (.qml)
│   └── camadas_base/           # limites de municípios, estados e outras camadas de fundo
├── mapas/
│   └── pdf/                    # mapas finais exportados do QGIS
├── relatorio/
│   └── figuras/                # imagens usadas no relatório
└── scripts/                    # scripts de preparação dos dados (links, dicionário); historico/ guarda as versões anteriores
```

O arquivo do projeto do QGIS (`.qgz`) fica direto na pasta `qgis/`.

Os arquivos em `dados/brutos/` não devem ser editados. Qualquer limpeza ou filtro vai para `dados/processados/`, para que a origem de cada número continue rastreável.

## Qual arquivo usar

- **Base principal:** `dados/processados/atividades_base_principal_v12.csv`. Cada linha tem o link da notícia de origem e a coluna `usar_no_mapa` diz se o ponto pode ir ao mapa.
- **Bases por mapa:** `dados/processados/por_mapa/`. Só o mapa dos bairros usa as atividades fora do campus; as 855 atividades no campus ficam num ponto único.
- **Versões em CSV das planilhas:** `dados/dicionario_csv/` (dicionário, códigos, bairros IBGE e pendências) e `dados/processados/por_mapa/abas_csv/` (uma aba por arquivo).
- **Base bruta:** `dados/brutos/atividades.csv` é a versão original, sem os links e sem as correções, e não se altera.
- O PDF em `mapas/pdf/` foi feito com a versão anterior da base e será refeito.

## Como abrir no QGIS

1. Clone ou baixe o repositório inteiro, mantendo a estrutura de pastas.
2. Abra o arquivo `.qgz` da pasta `qgis/`. As camadas apontam para os dados por caminhos relativos, então o projeto abre em qualquer computador.
3. Para montar a camada de pontos do zero: **Camada > Adicionar camada > Texto delimitado**, escolha `dados/processados/atividades_base_principal_v12.csv` (ou uma base de `por_mapa/`), codificação UTF-8, delimitador vírgula, campo X = `lng`, campo Y = `lat`, SRC EPSG:4326 (WGS 84).
4. Antes de salvar o projeto, confira em **Projeto > Propriedades > Geral** que **Salvar caminhos** está como **Relativo**. Com caminho absoluto, o projeto quebra quando aberto em outra máquina.
5. Camadas de fundo baixadas (limites do IBGE, por exemplo) vão em `qgis/camadas_base/`, e os estilos salvos com **Estilos > Salvar estilo** vão em `qgis/estilos/`.

## Fonte

Notícias do site do campus Bom Jesus do Itabapoana do IFF, de 2009 a 2026.
