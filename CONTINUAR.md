# CONTINUAR: guia para quem for retomar este projeto

Este arquivo é para o professor (ou para uma nova turma) que quiser reaproveitar o trabalho. O [README](README.md) explica o que existe e onde está. Aqui ficam o que não cabe no README: as decisões tomadas, os problemas que apareceram, as dicas de QGIS e o que ficou por fazer.

Projeto: **Mapa do alcance das atividades do IFF Bom Jesus na comunidade**, da disciplina Sociedade e Tecnologia (relatório A2, segundo semestre de 2026). Autores: Vitoria Graciano da Silva e Welington Leo Peres.

## 1. Em uma página

- **Pergunta:** até onde as atividades do campus Bom Jesus do Itabapoana (IFF) alcançam a comunidade?
- **Fonte:** notícias do site do campus, de 2009 a 2026. Cada notícia sobre uma atividade virou uma linha, o que dá **1.243 atividades**.
- **Resultado:** três mapas feitos no QGIS (cidade, entorno regional e mundo) e um relatório. Os mapas finais estão em `mapas/pdf/`, as imagens usadas no relatório estão em `relatorio/`.
- **Achado principal:** 946 atividades (76%) aconteceram em Bom Jesus do Itabapoana ou em Bom Jesus do Norte, e 865 delas dentro do próprio campus. Fora de Bom Jesus são 297 atividades: 141 no entorno, 70 no Sudeste, 29 no Brasil, 28 online e 24 no exterior (12 países). Cinco não dizem onde foram.

## 2. Por onde recomeçar

1. Leia o [README](README.md) e o dicionário de dados (`dados/dicionario/dicionario_de_dados.md`).
2. Abra `qgis/mapa_iff_bom_jesus.qgz` (cidade). Os outros projetos são `mapa_iff_regional.qgz` e `mapa_iff_mundo.qgz`. O arquivo `mapa_iff_bom_jesus_layout.qgz` é uma cópia do primeiro com o layout completo (título, legenda, créditos, escala).
3. Para novas notícias, o caminho é: classificar a notícia (tipo, público, local), achar as coordenadas, acrescentar à base, regerar as camadas e atualizar os mapas. Ver a seção 6.
4. Os números do relatório (Google Doc "Sociedade e Tecnologia - A2") foram tirados das bases em `dados/processados/`. Se a base mudar, os números do texto também precisam mudar. A lista dos principais está na seção 7.

## 3. Decisões que a turma tomou (e por quê)

Estas escolhas mudam os números. Se a nova turma decidir diferente, vai obter resultados diferentes, e isso deve estar dito no relatório.

- **O rio Itabapoana conta como campus.** O rio fica ao lado do campus, então atividades feitas nele entram como atividades do campus.
- **Bom Jesus do Norte (ES) entra na camada de Bom Jesus.** A cidade fica do outro lado do rio, e quatro atividades aconteceram lá (A0091, A0708, A0957 e A0987). No mapa da cidade ela aparece junto.
- **Fora de Bom Jesus, o ponto é o centro do município.** A notícia quase nunca traz endereço. Por isso o mapa regional mostra quais municípios foram alcançados, mas não onde dentro deles. No mundo, o ponto é o centro aproximado do país.
- **A pizza (público interno e externo) só existe no ponto do campus.** Nos outros pontos há poucas atividades por lugar, e uma pizza com 1 ou 2 fatias não informa nada.
- **Nos pontos fora do campus, a cor é a moda do tipo de atividade** (o tipo mais frequente naquele lugar). Quando há empate, há uma cor própria para "Empate".
- **A precisão da coordenada não virou classificação visual.** Ela está na base (coluna `precisao_padrao`) e é descrita nas limitações do relatório, mas não muda o desenho do mapa.
- **Mapa A é a área urbana.** O primeiro mapa cobre os bairros de Bom Jesus do Itabapoana e de Bom Jesus do Norte, não o município inteiro. Um mapa do município com distritos ficou como ideia para depois.
- **Sem imagem de satélite.** O fundo é vetorial (VersaTiles, dados do OpenStreetMap) e em tons de cinza, para os rótulos do fundo não competirem com os dados.

## 4. Problemas que o projeto teve (e como foram resolvidos)

### Dados

- **Classificação feita pelo título.** Tipo, público e camada foram atribuídos olhando o título da notícia, não o texto completo. Isso é a maior fragilidade da base. Vale validar uma amostra à mão.
- **Muitas versões da base.** Houve versões v12 e v13. A v12 e a v13 foram removidas das pastas, mas continuam no histórico do git (a v13 está no commit `e7bfad5`, em `dados/arquivo/`).
- **Colunas fora de padrão.** Foi preciso padronizar nomes e valores antes de qualquer análise.
- **Dados de fora e de dentro misturados.** A base foi separada em duas: Bom Jesus (com Norte-ES) e fora de Bom Jesus. Quem for mexer, mexa na separação, não nas bases já separadas.
- **Município errado em atividades de Bom Jesus do Norte.** A atividade A0091 (escola Rosa de Souza Pereira) aparecia como Bom Jesus do Itabapoana. Um erro do próprio script: a correção de ponto sobrescrevia o campo que decide o município. Hoje o ponto informado à mão não altera esse campo.
- **Bom Jesus do Norte não tem bairros no IBGE.** O shape do IBGE traz só setores censitários urbanos (24). Os bairros foram obtidos do OpenStreetMap (11 relações administrativas de nível 10) e estão em `qgis/camadas_base/bairros_bj_norte.gpkg`. Eles não são oficiais.
- **Lugares sem coordenada.** Sete atividades de Bom Jesus não citam local, e cinco fora. O "Centro histórico" (A0331) ficou no centro do município.
- **Conferência de pontos.** Os pontos exatos de hospitais, escolas, praças e outros foram conferidos no Google Maps e estão em `dados/conferencia/pontos_informados.csv`. Nove pontos vindos só do OpenStreetMap ainda não foram conferidos.

### QGIS

- **Poucos pontos apareciam.** Com muitas atividades por lugar, os pontos se sobrepunham. A solução foi criar a camada `pontos_por_lugar` (uma linha por lugar, com a contagem `n`) em vez de desenhar uma bolinha por atividade.
- **Dois filtros de camada, e erro de filtro.** Filtros de camadas GeoJSON usam SQL do OGR, não expressões do QGIS. Uma expressão com `distance()` dá erro. Por isso a camada tem a coluna `zona` (Campus, Cidade, Distritos) e o filtro é `"zona" = 'Cidade'`.
- **A pizza não aparecia.** No projeto, a categoria do diagrama estava desligada. Em Simbologia/Diagramas, é preciso marcar o diagrama como habilitado.
- **As frases de destaque (linhas dos rótulos) não apareciam.** Estavam desligadas. No QGIS em português o recurso chama-se **Frases de destaque** (em inglês, Callouts), dentro das configurações de rótulos.
- **Nomes de bairro que somem em certas escalas.** Foi preciso permitir que os rótulos apareçam sempre, mesmo sobrepostos, e usar as frases de destaque para os que ficam muito juntos.
- **Círculos em branco na legenda.** O Assistente de tamanho tinha "Tamanho quando NULO = 0", e na legenda (que não tem feição) o círculo ficava com tamanho zero. A cópia do projeto com layout usa 5 mm nesse campo.
- **Escala de tamanhos.** O campus tem 865 atividades e os demais pontos, no máximo 10. Em escala linear, o campus engole tudo. Foram discutidas: a escala do assistente (1 a 10 virando 4 a 9 mm), a escala por classes e a logarítmica (`3 + 3.745*log10("n")`, que vai de 3 mm para 1 atividade a 14 mm para 865). **A decisão final não foi tomada.**
- **Fundo.** O CARTO exige chave de API, e o Esri Light Gray mostra nomes de ruas e só chega ao zoom 16. O VersaTiles (vetor) resolveu. A atribuição correta é "© OpenStreetMap contributors".
- **Sobre o mapa mundial.** Na projeção Robinson o fundo mostra faixas nas bordas esquerda e direita. Portugal e Espanha ficam colados, e o círculo de Portugal cobre parte da Espanha.

### Ferramentas e processo

- O Overpass principal (para baixar bairros do OpenStreetMap) ficou lotado. Um espelho público funcionou.
- A API de geocodificação (Nominatim) tem política de uso: poucas consultas, com identificação do cliente. Nunca mande dados pessoais nas consultas, só nomes de lugares.
- O histórico do git teve um conflito: o GitHub tinha dois commits feitos antes da reorganização das pastas (`a22ad30` e `8625354`). Foram unidos mantendo a estrutura atual. **Do commit `a22ad30` ainda faltam trazer:** as 6 correções de bairro (Lago José Neves em Lia Márcia, Praça da Bíblia em Bairro Novo), as colunas `cd_distrito_ibge`, `nm_distrito_ibge` e `bairro_padrao`, e o arquivo `bairros.csv` do dicionário. Para ver o que tinha: `git show a22ad30 --stat`.

## 5. Dicas de QGIS (para quem está começando)

- **Sistema de coordenadas:** os dados estão em EPSG:4326 (WGS 84). Para Bom Jesus e o Sudeste, use **EPSG:31984** (SIRGAS 2000 / UTM 24S) no projeto e no layout. A grade de 1 km só faz sentido em coordenadas planas. O mapa mundial usa Robinson (ESRI:54030).
- **Caminhos relativos.** Em Projeto > Propriedades > Geral, deixe "Salvar caminhos" como Relativo. Se não, o projeto não abre em outro computador.
- **Estilos.** Salve o estilo de cada camada em `qgis/estilos/` (Estilos > Salvar estilo) antes de mexer muito. Os fundos VersaTiles não foram guardados em estilo (cada um tem cerca de 2 MB), mas são fáceis de recriar.
- **Layout igual ao modelo:** mapa à esquerda; à direita título, subtítulo, "Legenda", legenda, créditos (sistema de coordenadas, base cartográfica, fonte, autores, ano). Barra de escala e rosa dos ventos ficam dentro do mapa. O modelo está em `qgis/estilos/modelo.qpt`, e o layout pronto do mapa da cidade em `qgis/layouts/mapa_a_cidade.qpt` (Layout > Adicionar a partir de modelo).
- **Exportar para PDF:** no layout, Layout > Exportar como PDF. Os PDFs finais ficam em `mapas/pdf/`, e as imagens (PNG) dos mapas usadas no relatório ficam em `relatorio/`.
- **Pontos proporcionais:** Simbologia > Símbolo único > Tamanho > Assistente. Veja "Tamanho quando NULO" para a legenda.
- **Cor por categoria:** Simbologia > Categorizado, valor `tipo_moda`. Mantenha as mesmas cores entre os mapas.
- **Camada Google Satellite.** O projeto da cidade ainda tem uma camada de satélite do Google (desligada). Remova antes de publicar: o uso desse serviço fora do Google tem restrições.
- **Interface em português:** "Frases de destaque" = callouts; "Armazenamento auxiliar" = onde ficam posições de rótulo movidas à mão; "Gráfico de pizza" fica em Diagramas.

## 6. Como acrescentar atividades novas

1. Acrescente a linha à base (colunas conforme o dicionário): data, ano, tipo, público, local citado, título, link.
2. Defina a camada do alcance (Bom Jesus, entorno, Sudeste, Brasil, mundo, online, sem local).
3. Se for em Bom Jesus, diga o lugar nomeado. Procure o endereço no Google Maps e registre em `dados/conferencia/pontos_informados.csv`. Para fora de Bom Jesus, o ponto é o centro do município.
4. Regere as bases separadas, a camada `pontos_por_lugar` e o dicionário. Os scripts usados estão no histórico do git (pasta `scripts/` no commit `c07f70f`: `separar_bom_jesus.py`, `pontos_por_lugar.py`, `atualizar_dicionario.py`, `mapa_regional.py`). Para ver um deles: `git show c07f70f:scripts/separar_bom_jesus.py`. O README ainda cita a pasta `scripts/`, que foi removida da cópia de trabalho.
5. Abra o projeto do QGIS e atualize os mapas. Reexporte os PDFs e as imagens de `relatorio/`.

## 7. Números de referência (para conferir o relatório)

| Item | Valor |
|---|---|
| Atividades no total | 1.243 (2009 a 2026) |
| Em Bom Jesus ou Bom Jesus do Norte | 946 (76%) |
| No campus | 865 (449 abertas à comunidade, 416 internas) |
| Em outros lugares nomeados de Bom Jesus | 74 (59 com público externo) |
| Fora de Bom Jesus | 297: entorno 141, Sudeste 70, Brasil 29, online 28, exterior 24, sem local 5 |
| Pontos no mapa da cidade | 33 (campus 1, cidade 28, distritos 4) |
| Exterior | 24 atividades em 12 países; Portugal 6, Canadá 4, EUA 3, França 3 |
| Por tipo (total) | Eventos 491, Extensão 261, Cursos 114, Premiações 110, Esporte e cultura 103, Pesquisa 95, Parcerias 69 |
| Ano de pico | 2013 (112); mínimo depois de 2009: 2021 (37) |
| Online | 28, sobretudo em 2020 (9) e 2021 (11) |

## 8. O que ficou por fazer (ideias para a próxima turma)

- **Validar a classificação.** Pegar uma amostra de notícias e conferir tipo e público lendo o texto completo, com duas pessoas, para medir a concordância.
- **Medir pessoas, não menções.** O mapa conta atividades, não participantes. Cruzar com listas de presença ou relatórios de extensão do campus mudaria a leitura.
- **Escolher a escala dos círculos** (linear, classes ou logarítmica) e acrescentar a legenda de tamanhos ao layout.
- **Mapa do município inteiro,** com os distritos (Rosal, Arraial Novo e outros). Há 16 atividades em distritos. O distrito de Arraial Novo é incerto (Pirapetinga de Bom Jesus ou Calheiros).
- **Refinar pontos.** São 202 coordenadas por município e 75 aproximadas. Onde a notícia traz endereço, trocar o centro do município por ele.
- **Pendências de dados:** conferir no Google Maps os 9 pontos do OpenStreetMap; achar o ponto do Centro histórico (A0331); confirmar Fábrica Bousquet (cerca de 4 km do campus, fora do enquadramento do mapa da cidade, falta uma frase na nota), Instituto de Menores, Rotary, Sítio Cerejeiras e CAPS; conferir se a formatura do Clube da 3ª Idade (A1251) foi mesmo no campus. A lista completa está em `dados/dicionario/dicionario_csv/pendencias.csv`.
- **Trazer o que falta do `a22ad30`** (ver seção 4).
- **Outras perguntas possíveis:** quais bairros nunca aparecem? O alcance mudou depois da pandemia? Que tipos de atividade vão para o exterior?
- **Acesso e tempo.** O Nominatim e o Overpass são serviços públicos gratuitos. Para uma base maior, use poucas consultas e guarde os resultados.

## 9. Cuidados

- **Não edite `dados/brutos/`.** Qualquer limpeza vai para `dados/processados/`, para sempre dar para rastrear de onde veio cada número.
- **Arquivos grandes.** `qgis/camadas_base/RJ_setores_CD2022.dbf` tem 86 MB, e `mapas/pdf/Mundo.pdf` tem 12 MB. O GitHub aceita, mas avisa. Para novos arquivos desse tamanho, considere o Git LFS.
- **Dados do IBGE.** O shape do IBGE foi baixado pelos próprios autores. Se for baixar de novo, use a Malha de Bairros 2022 (RJ) e os setores censitários do Censo 2022.
- **Privacidade e fontes.** Cite sempre as fontes: IBGE, OpenStreetMap contributors, QGIS e o site do campus. Não publique dados pessoais que apareçam em notícias.
- **Histórico.** Nunca use `git push --force` neste repositório: a `main` já foi unida com o histórico antigo do GitHub.
