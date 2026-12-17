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

Na base v13, a coluna `camada` traz só o nome (Bom Jesus do Itabapoana, Entorno, Sudeste, Brasil, Mundo, Online, Sem local informado). Os números abaixo são os códigos da base bruta.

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
│   ├── processados/            # bases prontas para usar (v14)
│   │   ├── bom_jesus/          # atividades_bom_jesus.csv / .geojson
│   │   └── fora/               # atividades_fora.csv / .geojson e um GeoJSON por camada
│   ├── conferencia/            # listas usadas para conferir as notícias à mão
│   └── dicionario/             # dicionario_de_dados.md e dicionário em planilha/CSV
├── qgis/
│   ├── estilos/                # estilos das camadas (.qml) e modelo de layout (.qpt)
│   ├── layouts/                # layout pronto do mapa da cidade (.qpt)
│   └── camadas_base/           # limites de municípios, estados e outras camadas de fundo
├── mapas/
│   └── pdf/                    # mapas finais exportados do QGIS
├── relatorio/
│   └── (relatório em PDF e imagens dos três mapas, em PNG)
└── CONTINUAR.md                # guia para quem for retomar o projeto
```

Os projetos do QGIS (`.qgz`) ficam direto na pasta `qgis/`: `mapa_iff_bom_jesus.qgz` (cidade), `mapa_iff_regional.qgz`, `mapa_iff_mundo.qgz` e `mapa_iff_bom_jesus_layout.qgz` (cidade com layout). A pasta `scripts/` foi removida da cópia de trabalho; os scripts estão no histórico do git (commit `c07f70f`). Para continuar o projeto, leia o [CONTINUAR.md](CONTINUAR.md).

Os arquivos em `dados/brutos/` não devem ser editados. Qualquer limpeza ou filtro vai para `dados/processados/`, para que a origem de cada número continue rastreável.

## Qual arquivo usar

- **Bom Jesus do Itabapoana e Bom Jesus do Norte:** `dados/processados/bom_jesus/atividades_bom_jesus.csv` (946 linhas). Além das colunas da base, tem `municipio`, `rua` e `ponto_referencia`. Para o mapa use o `.geojson`, que só traz as 938 linhas com ponto.
- **Mapa de pontos proporcionais de Bom Jesus:** `dados/processados/bom_jesus/pontos_por_lugar.geojson` (uma linha por lugar, com `n` atividades; a coluna `grupo` separa o campus dos demais).
- **Todo o resto:** `dados/processados/fora/atividades_fora.csv` (297 linhas), com o ponto sempre no centro do município. Para uma camada de cada vez, use `fora_entorno.geojson`, `fora_sudeste.geojson`, `fora_brasil.geojson` ou `fora_mundo.geojson`. As atividades online e sem local não têm ponto e ficam só no CSV.
- **Colunas e valores:** `dados/dicionario/dicionario_de_dados.md`.
- **Base bruta:** `dados/brutos/atividades.csv` é a versão original, sem os links e sem as correções, e não se altera.
- **Histórico:** a v12 e a v13 não estão mais nas pastas, mas ficam no git (`git log -- dados`). O script `separar_bom_jesus.py` (ver `git show c07f70f:scripts/separar_bom_jesus.py`) parte da v13, que está no commit `e7bfad5` (`dados/arquivo/`).

## Como abrir no QGIS

1. Clone ou baixe o repositório inteiro, mantendo a estrutura de pastas.
2. Abra o arquivo `.qgz` da pasta `qgis/`. As camadas apontam para os dados por caminhos relativos, então o projeto abre em qualquer computador.
3. Para montar a camada de pontos: o jeito mais simples é **Camada > Adicionar camada > Adicionar camada vetorial** e escolher um `.geojson` de `dados/processados/`. Para usar o CSV: **Camada > Adicionar camada > Texto delimitado**, escolha `atividades_bom_jesus.csv` ou `atividades_fora.csv`, codificação UTF-8, delimitador vírgula, campo X = `lng`, campo Y = `lat`, SRC EPSG:4326 (WGS 84).
4. Antes de salvar o projeto, confira em **Projeto > Propriedades > Geral** que **Salvar caminhos** está como **Relativo**. Com caminho absoluto, o projeto quebra quando aberto em outra máquina.
5. Camadas de fundo baixadas (limites do IBGE, por exemplo) vão em `qgis/camadas_base/`, e os estilos salvos com **Estilos > Salvar estilo** vão em `qgis/estilos/`.

## Fonte

Notícias do site do campus Bom Jesus do Itabapoana do IFF, de 2009 a 2026.
