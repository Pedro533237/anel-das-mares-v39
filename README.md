# Anel das Marés • v39 experimental

Para jogar, veja INSTALAR.txt. Para reproduzir a geração e os testes, use este diretório. A pasta inputs/empty contém um mundo de sobrevivência inicializado com a seed 26427022, sem chunks. Os mundos dos testes são descartáveis.

## Como o gerador funciona

1. `prepare.py` lê a altura de `inputs/relevo.npz` como [Z + 1024, X + 1024]. O desenho original da costa recebe a correção de margens da v38 adaptada para a grade inteira. As três lagoas da ilha e a lagoa do deserto passam pela mesma regra de leito dos rios. Uma antiga queda d'água de nove colunas perto de X=74, Z=1 ficou fora dos contornos das lagoas. A máscara tem apenas dois valores, zero em terra e 62 na água planejada.
2. `Compiler` injeta a transformação na compilação das density functions, com a seed obtida do contexto da 26.4.1. `Relief` substitui localmente o declive, a profundidade e a previsão da superfície. O grafo original de cavernas continua ativo. A altura alvo influencia esse grafo, então o ar subterrâneo pode divergir da referência vanilla. A última etapa do campo de densidade preserva o leito e suaviza a influência da margem ao longo de 18 blocos. A mistura com o relevo vanilla usa a distância euclidiana à área central, ao longo dos 128 blocos seguintes.
3. O jogo calcula aquíferos e carvers. `Basin` define a condição da água superficial. `Carvers` protege a camada de suporte. A geração dos minérios, das plantas e das estruturas é nativa. Para preservar o leito, `Geodes` rejeita origens de geodos que poderiam perfurá-lo e `Surface` reserva a água durante a colocação das features. Quando possível, ativa apenas a propriedade waterlogged do estado proposto. O mod não executa rotinas de conserto depois de gerar o chunk.
4. `Biomes` fornece ao jogo a grade 3D de biomas da v38 em células de 4 blocos, com o detalhamento por bloco a cargo do Minecraft. A grade é mais completa do que o campo bm de relevo.npz, que é 2D. Além do quadrado vale o resolvedor de biomas vanilla. A suavização externa se aplica às alturas. Ainda pode haver mudanças de bioma na borda.
5. `Anchors` fornece os registros das peças antes de o servidor construir as referências entre chunks. Fora da área central mantém os inícios vanilla, exceto pelos 11 naufrágios fixos e por construções que invadiriam o quadrado. Oito naufrágios externos foram aceitos em terra ou margem rasa. O comando /locate pode consultar a distribuição de estruturas da seed e não refletir os pontos personalizados. Consulte inputs/structures.json para os inícios em X e Z. As caixas em Y de navios, tesouros e iglus podem ser provisórias antes de o jogo assentar as peças.
6. Os recursos já estão no projeto. O importador opcional `extract.py` lê apenas a v38 original, em modo binário de leitura, para recuperar as peças, os biomas subterrâneos e os contornos das lagoas. O mod funciona sem o mundo antigo. Não há gravador de região, cópia de classes do jogo, listas de rampas ou marcadores de caminhos. O Minecraft atualiza blocos, mapas de altura e iluminação.

## Compilação verificável

Use Linux, Bash, zip, Python 3.12 ou compatível, Java 25 e internet para a primeira compilação. O compilador usado é ECJ 3.44.0. O build usa diretamente os JARs oficiais sem mapeamentos e o Mixin distribuído pelo Fabric Loader. Não exige Gradle, Loom ou Fabric API. Para a bateria completa, reserve cerca de 10 GB de RAM disponíveis e espaço para os mundos temporários.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash build.sh
bash test.sh
```

O build baixa e confere os SHA-256 de dependencies.json e cria Anel_das_Mares_v39.jar. O JAR Inspect.jar em .build/mods é exclusivo do teste. Nunca o instale para jogar. O script test.sh inicia o GameTestServer local sem interface gráfica, em mundos separados. Não sobrescreve runs existente. A saída global é diferente de zero quando algum teste falha. Consulte runs/report para os resultados da sua máquina. O diretório results guarda a execução da entrega.

## O que os testes medem

- Probe.java lê chunks no estágio FULL. Confere cada heightmap persistente com o predicado do próprio jogo e uma varredura vertical. Na execução com Fabric grava os estados completos de todos os blocos e biomas em Y=-64 a 319, mais a grade resolvida. O arquivo de controle vanilla usa o mesmo formato para os blocos e a amostra de biomas.
- surface.py procura ar, água corrente, contato lateral com ar e vazamento para baixo em toda a área central. O teste estrito também acusa qualquer bloco sem fluido no topo planejado, inclusive troncos, terra e areia de features. locations-E.csv e locations-F.csv identificam os casos. Isso permite distinguir ocupação natural de um buraco. A verificação de emendas sinaliza oito ou mais colunas contíguas com salto residual de pelo menos 12 blocos nas fronteiras internas de regiões. Não é uma prova de ausência de qualquer emenda visual. As quedas isoladas de 12 ou mais blocos são contadas como diagnóstico, incluindo as de exatamente 12, sem remover aberturas vanilla.
- structures.py exige os 55 inícios com contagem de peças. Verifica materiais característicos, apoio e cobertura de amostras das construções conforme a categoria. Minas e estruturas subterrâneas têm critérios próprios. A amostragem inclui casas, fazendas e acessórios de vila. Não garante acesso a cada porta nem todos os detalhes internos.
- caves.py mede ar por Y entre -54 e 45, componentes de ar com dois blocos livres ligados pelas faces e minérios com pelo menos uma face adjacente ao ar. Calcula os componentes sobre toda a área. Desconsidera só a camada externa do volume na contagem dos minérios para não perder vizinhos. Os limites em caves.json são tolerâncias de engenharia escolhidas para este projeto e não foram publicados pela Mojang. Cada par é [diferença medida, limite].
- order.py compara todos os estados, biomas por bloco, amostras e grade resolvida, mais a identidade e o número de peças dos inícios. A ordem E é crescente e F é decrescente. Os 17.011 pedidos cobrem 16.999 chunks distintos, incluindo o centro, os limites e áreas de controle. O CSV compactado lista cada divergência de estado e bioma. Os IDs remetem a states.txt.gz e biomes.txt. Não compara entidades, inventários, ticks futuros ou luz. A verificação independente native_order.py usa 256 chunks vanilla nas duas ordens. Diferenças também no controle mostram que o jogo pode variar. Não demonstram que cada diferença do mod seja inevitável.
- regression.py contém defeitos sintéticos, incluindo ar simultâneo em Y=16 e Y=62. O teste não usa a máscara grp. Não execute o Python com -O.

## Referências técnicas

- https://www.minecraft.net/pt-br/article/minecraft-java-edition-26-4-1
- https://www.minecraft.net/en-us/article/minecraft-java-edition-26-4
- https://www.fabricmc.net/2026/12/08/264.html
- https://meta.fabricmc.net/v2/versions/loader/26.4.1/0.20.1/server/json
- As assinaturas específicas dos mixins foram verificadas no JAR oficial do servidor 26.4.1 e exercitadas com o Fabric Loader. O mod depende de APIs internas desta versão, inclusive do contexto anônimo RandomState$1. Não use em outra versão sem revisar essas assinaturas.
