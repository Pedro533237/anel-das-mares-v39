# Anel das Marés v59

Projeto do gerador para Minecraft Java 26.4.1, Fabric Loader 0.20.1, Java 25 e seed 26427022. A área central mede 2048 × 2048 blocos. O JAR contém o plano do mundo. O jogo gera os chunks durante a exploração. A compilação é feita com ECJ e Bash.

## Mapa e downloads da v59

[Atlas interativo offline](dist/Anel_v59_Atlas.html) · [Imagem em alta resolução](dist/Anel_v59_Biomas.png) · [Mundo e mod](dist/Anel_das_Mares_v59_Fabric.zip) · [Mod Fabric](dist/Anel_das_Mares_v59.jar) · [Código do mod](dist/Anel_v59_Codigo_Fonte.zip)

Baixe o HTML pelo botão de download do GitHub e abra o arquivo no navegador. O atlas permite buscar 51 biomas de superfície e 5 subterrâneos, além de consultar 54 estruturas planejadas e 16 entradas. O botão **Até ±2040** mostra o oceano externo. A Dappled Forest é o ponto B20, a oeste do rio.

[![Anel das Marés, biomas da v59](dist/Anel_v59_Biomas.png)](dist/Anel_v59_Biomas.png)

A imagem usa o plano da v59 e a seleção de biomas do Minecraft na altura prevista da superfície. As cores identificam os biomas. O oceano externo é amostrado. A [vista da Dappled Forest](dist/Anel_v59_Dappled_Forest.jpg) mostra os blocos gerados no servidor.

Para refazer o atlas, prepare as dependências com o build abaixo, instale Pillow e as fontes Inter e Space Grotesk nos caminhos de `atlas59/poster.py` e rode `bash atlas59/generate.sh` na raiz do repositório. Os scripts de cartografia ficam em `atlas59/` no GitHub. O ZIP do código contém a distribuição original do mod.

## Jogar

Compile o código ou use o JAR do pacote Fabric. Coloque somente a versão 59 do mod em `mods`. Use o novo save ou copie `inputs/empty` para `saves/Anel_das_Mares_v59`. Guarde o mundo anterior. Chunks já visitados mantêm o terreno antigo.

A taiga nevada fica em X −560, Z −500 e o vale de taiga normal em X −170, Z −660. O pântano chega à costa interna sem abrir um canal no terreno. O mod mantém as cavernas da revisão do Antigravity e as 54 estruturas planejadas. A busca por `/locate` pode indicar posições da seed original. Consulte [ESTRUTURAS_SUBSOLO.txt](ESTRUTURAS_SUBSOLO.txt) para os pontos verificados na v56.

## Compilar sem gerar o mundo

No Linux ou no WSL, instale Java 25, Python 3.12, venv, Bash e zip. Abra o terminal na pasta extraída e execute os comandos abaixo. A primeira compilação precisa de internet para as dependências. O código do Minecraft e o servidor não estão no pacote.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash build.sh
python3 conferir.py
```

O mod sai na raiz como `Anel_das_Mares_v59.jar`. Use esse arquivo em mods. Para iniciar um save novo, copie `inputs/empty` para `saves/Anel_das_Mares_v59`. Preserve o save anterior. Não instale o Inspect.jar, usado só para auditoria. Para apenas jogar, o pacote Fabric já enviado contém o mod e o mundo.

A compilação padrão usa os dados já preparados e executa verificações locais. O script conferir.py compara os arquivos internos com os da versão distribuída. Datas do ZIP não entram na comparação. Depois de modificar o projeto, diferenças são esperadas.

## Onde editar

- `src/anel` contém as classes Java do gerador. `Relief.java` controla a densidade, `Plan.java` lê as grades e `Anchors.java` posiciona as estruturas. As integrações com o jogo ficam em `src/anel/mixin`.
- `inputs/relevo.npz` contém as alturas de origem. Os índices são Z + 1024 e X + 1024. `prepare.py` coordena as etapas de relevo e biomas. Há grades intermediárias de versões anteriores porque algumas etapas usam esses dados como referência.
- `ranges.py` controla o rio, as Badlands e o entorno da vila. `taiga48.py` ajusta a taiga, o litoral e os picos da direita. `iglu49.py` remove um iglu e desloca o que tem porão. Para mudar de novo o local, revise também a área sem árvores em `Trees.java` e as coordenadas dos testes.
- `inputs/structures46.json` é a base anterior aos ajustes dos iglus. `inputs/structures.json` contém as 54 estruturas finais. Os modelos de posicionamento ficam em `resources/anel`. Os pontos de partida das estruturas podem diferir do centro das construções.
- `inputs/entrances.json` registra as 16 entradas de caverna. Os controles que preservam os leitos e a costa atuam durante a geração.

A v54 preserva a hidrografia da v49 e usa os arquivos Java da revisão `7351b6d` do Antigravity. Para reproduzir os ajustes locais da v54, edite `margem.py` e execute `bash build.sh --rebuild`. O script parte das grades preservadas em `inputs/v49`. O ajuste restaura a taiga nevada da v52 no sopé oeste, mantém a taiga normal no vale, remove neve isolada e estende o pântano pela faixa seca até o oceano central. As alturas de leito e as posições de água são comparadas bloco a bloco com a v49. Para refazer também as etapas históricas, use `python3 prepare.py` e depois `bash build.sh`.

## Testes opcionais

`bash test.sh` inicia uma bateria pesada em servidores locais, com comparação vanilla e duas ordens de carregamento. Reserve uma pasta nova e cerca de 10 GB de RAM disponíveis. A pasta runs guarda os resultados. A suíte devolve código diferente de zero em caso de falha. A ordem de carregamento já produziu diferenças de decoração e minérios em versões anteriores. Os relatórios anteriores à v55 são históricos.

A compilação e o conteúdo do JAR foram verificados nesta entrega. A suíte completa de geração não foi repetida. O verificador `tests/iglus.py` usa os dados extraídos pelo auditor para conferir os dois iglus, o porão e as antigas posições. Execute `python3 tests/iglus.py runs/EE` depois de gerar os dados. Para renderizar uma vista aérea com g++ e ImageMagick, use `bash preview/render.sh runs/EE imagens`.

A verificação curta desta entrega está em `tests/amostra54.py`. Use `bash amostra.sh` para gerar uma nova amostra com o servidor de teste e o mod desta versão. O mapa em planta representa as grades de bioma e altitude. Para reproduzi-lo com Pillow instalado, execute `python3 mapa.py mapa.png`.

## Oceano externo da v55

A grade da v54 continua em X e Z de −1024 a 1023. As alturas, estruturas, entradas e biomas empacotados são os mesmos. Em `src/anel/OuterOcean.java`, o leito se junta à borda da grade por 80 blocos e segue por ruído contínuo. A distância é o maior valor entre |X| e |Z|. O oceano vai até 2040 inclusive, a água de superfície fica em Y 62 e o peso do relevo próprio cai suavemente até zero em 2168. A fronteira de biomas serpenteia dentro da transição. As estruturas externas mantêm X/Z. As alturas dos 11 navios acompanham o novo leito. Use um mundo novo para evitar misturar chunks antigos.

Para pré-gerar o quadrado com a transição inteira, selecione no Chunky o centro 0 0, formato square e raio de 2176 blocos. A seleção não muda o limite do gerador.

`bash ocean-test.sh` compara duas amostras de 251 chunks com a mesma seed e ordem de solicitação. O teste verifica a água e os biomas oceânicos, os quatro cantos, as emendas nos quatro eixos e os mapas de altura. Com `--strict`, qualquer diferença de bloco nos 60 chunks de controle além da transição também causa falha. Os biomas externos coincidiram. A comparação estrita dos blocos encontrou 10.207 diferenças em 47 chunks, inclusive em folhas, minérios, ar e rocha. Consulte `results/sea55.csv.gz`, com coordenadas e IDs de estado nas duas execuções, e `results/states55.txt.gz` para decodificar os IDs. Não foi determinada uma causa única. A amostra central de 1.000 chunks inclui também os naufrágios. A suíte completa não foi executada nesta revisão.

## Auditoria da v56

Execute `bash build.sh --rebuild` para fazer o processamento da v54 e depois `biomas56.py`. A resolução do atlas é de quatro blocos. O filtro reatribui pequenas manchas a vizinhos por faces e preserva as ilhotas. O servidor ainda aplica a variação de borda por bloco. As colunas sem bioma de caverna usam o bioma da superfície. `cave_profile.gz` conserva o perfil anterior do Antigravity para o cálculo de densidade e entradas. A revisão não altera a curva de cavernas.

Os resultados de validação com sufixo 56 estão em `results`. Os anteriores são históricos. O teste de 25.165.824 células do resolvedor não encontrou erros. Nos 4.194.304 pontos da superfície, 84.876 blocos foram atribuídos a vizinhos pelo jogo, todos dentro da vizinhança local. A auditoria de estruturas confirmou as 54 origens em 147 verificações. A água passou nos testes de leito, fluxo, vazamento, superfície e emendas. As 344 colunas com relevo observado pelo menos 12 blocos abaixo do plano são um diagnóstico separado, sem concluir que correspondam a 344 entradas.

A avaliação das cavernas de Y −54 a 45 usou todos os 16.384 chunks centrais em FULL e o controle vanilla previamente gerado com a mesma seed. Ar em 2,59% do volume contra 10,11%. A maior componente com dois blocos de altura representa 8,98% do espaço analisado contra 72,83%. Minérios expostos em 1,46% contra 3,35%. O teste de exposição passou na tolerância do projeto. Os testes de perfil de ar e de participação da maior componente falharam. As 16 descidas têm caminho até o destino e 12 passam também no teste de continuação. As exceções são E03, E04, E06 e E13.

Na faixa externa, `bash belt56.sh` mede os outros 49.152 chunks até ±2040 no estágio TERRAIN. A execução foi dividida em lotes por memória. O teste de perfil de ar falhou com 1,70% contra 8,78%. Abaixo de zero foram 2,64% contra 9,32%. Não use o resultado exterior para inferir a distribuição final dos minérios. A transição de 2040 a 2168 fica fora desta análise. Os testes de ordem não foram repetidos. Os limites de comparação são critérios do projeto.

Para verificar a grade e exportar a superfície, use `python3 tests/biomes56.py runs/EE results/biomes_server56.json atlas56/surface.raw` após a geração com auditoria. Os scripts do atlas usam Pillow, fontes Inter e Space Grotesk. O material cartográfico em atlas56 usa a superfície real do núcleo e uma amostragem do plano oceânico. O atlas é independente da instalação do mod.
Com os dados incluídos, rode na raiz do projeto `python3 atlas56/base.py`, `python3 atlas56/poster.py` e `python3 atlas56/html.py`, nessa ordem. As fontes estão configuradas pelos caminhos da máquina de renderização e podem ser ajustadas em poster.py.

## Banhado da v57

O processamento de `banhado57.py` vem após `biomas56.py`. A entrada `inputs/plan56.gz` preserva o plano anterior para a comparação. Ajuste as curvas em PATHS com X, Z e raio local, em blocos. Execute `bash build.sh --rebuild`. A rotina limita as mudanças aos dois biomas úmidos e verifica a área inundada do oceano central com oito vizinhos. O servidor continua usando os biomas de pântano e manguezal. O arquivo de perfil das cavernas permanece igual.

Para repetir a verificação no servidor, após a compilação, use uma pasta nova na raiz do projeto com os comandos a seguir.

```bash
. ./classpath.sh
cp -r inputs/empty mundo57
"$JAVA" -Xmx3150m -Dfabric.modsFolder=.build/mods -Danel.audit=true -Danel.export=true "-Danel.args=mundo57 Wet57 1 11,-20,48,-4" -cp "$CP:$FP" net.fabricmc.loader.impl.launch.knot.KnotServer
python3 tests/wet57.py Wet57 results/wet57.json
```

As medições de água usam os blocos exportados na região do banhado e o plano fora dela. As medições de cavernas, estruturas e biomas da v56 foram mantidas como histórico.

## Picos da v58

Depois de `banhado57.py`, o script `picos58.py` usa a referência imutável de `inputs/v57` para elevar as cristas. Cada sequência em RIDGES contém pontos X, Z, altura e alcance lateral. Os limites evitam as áreas das estruturas, entradas e águas. `Coast.java` reforça os veios de calcita nas faces rochosas. As alturas do arquivo picos58.json representam o relevo planejado. Para os blocos gerados, consulte o campo top em picos_server58.json.

Para conferir o terreno após a compilação, execute na raiz do projeto em pastas novas.

```bash
. ./classpath.sh
cp -r inputs/empty mundo58
"$JAVA" -Xmx3150m -Dfabric.modsFolder=.build/mods -Danel.audit=true -Danel.export=true "-Danel.args=mundo58 Peak58 1 -37,-19,-19,-6 16,5,49,26 29,27,44,39 18,40,37,46 27,47,37,47 2,47,26,53 11,-20,48,-4" -cp "$CP:$FP" net.fabricmc.loader.impl.launch.knot.KnotServer
python3 tests/picos_server.py Peak58 results/picos_server58.json
python3 tests/litoral_server.py Peak58 results/litoral58.json
python3 tests/wet57.py Peak58 results/wet58.json
bash preview/picos.sh Peak58 imagens58
```

O último comando usa g++, OpenMP e ImageMagick para ilustrar os blocos exportados. O diretório atlas56 ainda é material histórico.

A etapa litoral58.py é chamada pelo gerador dos picos. A faixa continental sudeste passa a usar o bioma badlands, mantendo a profundidade do mar e os níveis dos rios. A zona 53 usa areia vermelha na margem seca. O arquivo litoral58.json separa a divisa terrestre da borda que toca a água. As pequenas ilhas fora da costa não foram recobertas.

## Dappled Forest na v59

A floresta agora ocupa a margem a oeste do rio, em X 311, Z −108, com dois trechos ao norte dos córregos em X 249, Z −254 e X 490, Z −243. O acampamento permaneceu na posição original e a floresta escura voltou ao local antigo. A etapa dappled59.py é executada por bash build.sh --rebuild. O atlas da v56 é histórico.

Para conferir a área, gere a auditoria Forest59 com os limites de chunks 9,-29,52,5 e execute os comandos abaixo.

    python3 tests/floresta59.py Forest59 results/floresta_server59.json
    python3 tests/wet57.py Forest59 results/banhado_server59.json
    bash preview/floresta59.sh Forest59 Anel_v59_Dappled_Forest.jpg
