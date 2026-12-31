# Anel das Marés v49

Projeto do gerador para Minecraft Java 26.4.1, Fabric Loader 0.20.1, Java 25 e seed 26427022. A área central mede 2048 × 2048 blocos. O JAR contém o plano do mundo. O jogo gera os chunks durante a exploração. A compilação é feita com ECJ e Bash.

## Compilar sem gerar o mundo

No Linux ou no WSL, instale Java 25, Python 3.12, venv, Bash e zip. Abra o terminal na pasta extraída e execute os comandos abaixo. A primeira compilação precisa de internet para as dependências. O código do Minecraft e o servidor não estão no pacote.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash build.sh
python3 conferir.py
```

O mod sai na raiz como `Anel_das_Mares_v49.jar`. Use esse arquivo em mods. Para iniciar um save novo, copie `inputs/empty` para `saves/Anel_das_Mares_v49`. Preserve o save anterior. Não instale o Inspect.jar, usado só para auditoria. Para apenas jogar, o pacote Fabric já enviado contém o mod e o mundo.

A compilação padrão usa os dados já preparados e executa verificações locais. O script conferir.py compara os 86 arquivos internos com os da versão distribuída. Datas do ZIP não entram na comparação. Depois de modificar o projeto, diferenças são esperadas.

## Onde editar

- `src/anel` contém as classes Java do gerador. `Relief.java` controla a densidade, `Plan.java` lê as grades e `Anchors.java` posiciona as estruturas. As integrações com o jogo ficam em `src/anel/mixin`.
- `inputs/relevo.npz` contém as alturas de origem. Os índices são Z + 1024 e X + 1024. `prepare.py` coordena as etapas de relevo e biomas. Há grades intermediárias de versões anteriores porque algumas etapas usam esses dados como referência.
- `ranges.py` controla o rio, as Badlands e o entorno da vila. `taiga48.py` ajusta a taiga, o litoral e os picos da direita. `iglu49.py` remove um iglu e desloca o que tem porão. Para mudar de novo o local, revise também a área sem árvores em `Trees.java` e as coordenadas dos testes.
- `inputs/structures46.json` é a base anterior aos ajustes dos iglus. `inputs/structures.json` contém as 54 estruturas finais. Os modelos de posicionamento ficam em `resources/anel`. Os pontos de partida das estruturas podem diferir do centro das construções.
- `inputs/entrances.json` registra as 16 entradas de caverna. Os controles que preservam os leitos e a costa atuam durante a geração.

Após editar o relevo ou os scripts, execute `bash build.sh --rebuild`. Esse comando recalcula os recursos locais antes de compilar. Os testes de regressão incluem limites e posições da v49. Se mudar o projeto deliberadamente, revise os critérios correspondentes.

## Testes opcionais

`bash test.sh` inicia uma bateria pesada em servidores locais, com comparação vanilla e duas ordens de carregamento. Reserve uma pasta nova e cerca de 10 GB de RAM disponíveis. A pasta runs guarda os resultados. A suíte devolve código diferente de zero em caso de falha. A ordem de carregamento já produziu diferenças de decoração e minérios em versões anteriores. As referências históricas em results não são resultados da v49.

A preparação de recursos, a compilação e a comparação dos 86 arquivos foram verificadas nesta entrega. A suíte completa de geração não foi repetida. O verificador `tests/iglus.py` usa os dados extraídos pelo auditor para conferir os dois iglus, o porão e as antigas posições. Execute `python3 tests/iglus.py runs/EE` depois de gerar os dados. Para renderizar uma vista aérea com g++ e ImageMagick, use `bash preview/render.sh runs/EE imagens`.
