# Anel das Marés v55

Projeto do gerador para Minecraft Java 26.4.1, Fabric Loader 0.20.1, Java 25 e seed 26427022. A área central mede 2048 × 2048 blocos. O JAR contém o plano do mundo. O jogo gera os chunks durante a exploração. A compilação é feita com ECJ e Bash.

## Jogar

[Baixe o mod v55 para Fabric](https://github.com/Pedro533237/anel-das-mares-v39/raw/refs/heads/main/dist/Anel_das_Mares_v55.jar) ou compile o código. Coloque somente a versão 55 do mod em `mods`. Use o novo save ou copie `inputs/empty` para `saves/Anel_das_Mares_v55`. Guarde o mundo anterior. Chunks já visitados mantêm o terreno antigo.

A taiga nevada fica em X −560, Z −500 e o vale de taiga normal em X −170, Z −660. O pântano chega à costa interna sem abrir um canal no terreno. O mod mantém as cavernas da revisão do Antigravity e as 54 estruturas planejadas. A busca por `/locate` pode indicar posições da seed original. Consulte [ESTRUTURAS_SUBSOLO.txt](ESTRUTURAS_SUBSOLO.txt) para os pontos verificados no save distribuído.

## Compilar sem gerar o mundo

No Linux ou no WSL, instale Java 25, Python 3.12, venv, Bash e zip. Abra o terminal na pasta extraída e execute os comandos abaixo. A primeira compilação precisa de internet para as dependências. O código do Minecraft e o servidor não estão no pacote.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash build.sh
python3 conferir.py
```

O mod sai na raiz como `Anel_das_Mares_v55.jar`. Use esse arquivo em mods. Para iniciar um save novo, copie `inputs/empty` para `saves/Anel_das_Mares_v55`. Preserve o save anterior. Não instale o Inspect.jar, usado só para auditoria. Para apenas jogar, o pacote Fabric já enviado contém o mod e o mundo.

A compilação padrão usa os dados já preparados e executa verificações locais. O script conferir.py compara os 86 arquivos internos com os da versão distribuída. Datas do ZIP não entram na comparação. Depois de modificar o projeto, diferenças são esperadas.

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
