# Artigo — modelos mais fracos no KOA

Estado vivo do experimento. Cada passo registra o que rodou, o número e o que conclui.
Tese do artigo: **a metodologia KOA (Seabra, 2026) compra capacidade de modelo** — se a
ancoragem ontológica e a execução simbólica carregam o raciocínio, um LLM barato basta,
e isso é argumento de **custo**, além de explicabilidade. Citar: A. Seabra de Medeiros,
*Constructing and Exploring Knowledge for Decision Support*, tese de doutorado, PUC-Rio, 2026.

## Perguntas

- **Q1** Vários modelos Gemini: a partir de que ponto a qualidade cai?
- **Q2** O limite de contexto influencia? (tamanho do prompt por chamada)
- **Q3** Reduzir a ontologia enviada por embedding ajuda? (vocabulário no contexto)
- **Q4** Texto muito grande extrai pior? (título × título+resumo; lote grande)
- **Q5** Quais etapas do processo — extração, busca — precisam de modelo melhor?
- **Entregável:** tabela por modelo — que entrada aguenta, se precisa de embedding, qualidade, custo/tempo.

Fora por ora: modelos locais (Ollama tem `qwen2.5:3b` e `qwen2.5:0.5b` prontos; rodar depois).

## Escada de modelos

`gemini-2.5-flash-lite` (produção) · `gemini-3.1-flash-lite` · `gemini-3.5-flash-lite` ·
`gemini-2.5-flash` · `gemini-3.5-flash` · teto opcional `gemini-2.5-pro`.
Não existem mais: 2.0 e 1.5 (aposentados pelo Google). `gemini-4-argon`: sem cota.

## Método

**Texto de método para o artigo:** `koa-modelos-fracos/METODOLOGIA.md`. Lá estão o sistema
medido, os modelos, os fatores, as amostras e o isolamento entre rodadas; como avaliamos
(acerto contra as palavras-chave do autor, com exemplo trabalhado, limiar calibrado e o
que conta como erro); o núcleo dos fortes; o ruído medido por modelo e a regra de
decisão; o protocolo afinar → validar → generalizar → escalar; e as ameaças à validade.
Este caderno guarda o registro passo a passo; a METODOLOGIA é o texto consolidado.

Métricas **sem juiz** (o juiz muda o resultado mais que o sistema — ±7pp, pódio invertido),
comparação **pareada** (mesmas obras para todo modelo). Ferramentas:
`scripts/experimentos/modelos_extracao.py` (uma condição) e `grade_modelos.py` (varredura).

*Nota de cobertura (24/10, 2ª rodada)*: obras em coautoria entre professores da mesma
amostra são enviadas duas vezes. Até o passo 7 a cobertura foi dividida pelos ENVIOS; as
amostras têm 229/240, 114/120, 125/130 e 527/600 obras distintas, então as coberturas
antigas estão subestimadas em ~5% (12% na de contexto, já corrigida). Comparações entre
células da mesma amostra não mudam. Do passo 8 em diante a conta é sobre obras distintas.

## Passos

1. [x] **Banco de ensaio + piso de ruído** (24/10). Mesmo modelo, 240 obras, 3 execuções,
   temperatura **0,2** (a de produção, fixada no `koa-framework`; corrigido em 24/10 — antes
   constava 0): jaccard entre execuções **0,65–0,70** (pares obra×conceito); só **55%**
   dos pares estáveis nas 3. Agregados estáveis: fatos 523–545, controlados 58–62%,
   cobertura 0,91 nas três. ⇒ diferença de **qualidade agregada > ~4pp é sinal**;
   concordância entre modelos se lê contra o **teto de ~0,68**, não contra 1,0.
2. [x] **Q3 — vocabulário/embedding** (24/10, 29 min). Escada × {emb30, nenhum, grande:2000},
   lote 80, 3 professores × 40 obras. Resultado e leitura em «Resultados — Q3».
3. [x] **Q2/Q4 — contexto** (24/10, 45 min). 2 professores prolíficos × 300 obras, lotes
   {25, 100, 300}. Resultado em «Resultados — contexto».
4. [x] **Q4 — texto** (24/10). Título × título+resumo nas MESMAS 130 obras com resumo
   (4 professores). Resultado em «Resultados — texto».
5. [x] **Q5 — busca por etapa** (24/10, 2h47). Bateria de 34 perguntas, sem juiz, 13 rodadas.
   Resultado em «Resultados — Q5».
6. [x] **Tabela final** por modelo e respostas Q1–Q5 (abaixo). Dados brutos em
   `docs/artigo-modelos-dados/`.
7. [x] **Q6 — ideia central × prompt** (24/10). Ver «Resultados — Q6».

### Segunda rodada (24/10 →) — um passo por vez, registrar resultado aqui

8. [x] **Cenários** (F5 — tese em pedaços — registrado) (rodando no servidor, `cenarios.log`; JSONs `/tmp/cen_*.json` no contêiner):
   F1 texto natural (título/300/1200/integral), F2 ontologia (nenhum/emb10–300/controlada/
   tudo), F3 tese do Antony 1k→643k, F4 proposta da Luciana. Analisar e registrar.
9. [x] **Posição no lote** (sem chamada nova): obras do fim do lote saem piores?
   `grade_contexto.json`, ordem = uid ordenado dentro do professor.
10. [x] **Gabarito dos autores**: contar obras com PALAVRAS-CHAVE nos XML do Lattes; se houver
    volume, medir precisão/recall por modelo contra elas (casamento normalizado + embedding).
11. [x] **Fim a fim**: KB de um recorte (professores de CC da bateria) reconstruída com modelo
    fraco (3.5-flash-lite/central) × produção → bateria de 34 sem juiz (intent/atoms/top3).
12. [x] **Cascata** (FrugalGPT): lite extrai; obras com 0–1 conceito sobem ao forte. Custo ×
    núcleo × controlados contra «tudo no forte».
13. [x] **Recortar antes × mapear depois** (DNB): vocab nenhum + mapeamento por embedding ao
    vocabulário controlado, por modelo, contra emb30/controlada.
14. [x] **Baseline CSO Classifier** (sem LLM) nas mesmas 130 obras.
15. [x] **Votação**: lite ×3 com voto 2/3 contra forte ×1. → voto não ajuda; união das 3 +4–8pp, supera o forte a ~1/13 do custo.
16. [x] **Custo em US$** por modelo/cenário (tokens enviados/recebidos × preço da API).
17. [x] **Prompt por modelo**: 3–4 variantes por modelo. Enquadramento (revisão de
    24/10): cada modelo tem um **perfil de comportamento** e a instrução precisa compensar
    o desvio dele. Não é só quantidade (fala demais / de menos): também apego à lista,
    literalidade, carga por chamada, texto longo, erro de sentido e custo de raciocínio.
    Analisar as variantes nesses eixos e preencher «prompt recomendado por modelo» em
    `koa-modelos-fracos/PERFIS.md`.

#### Protocolo: afinar numa amostra, validar em outra, só então rodar em escala

Decisão de 24/10, 14h40, tomada **antes** de ver qualquer resultado da afinação. O fim a
fim (passo 11) e a outra área (passo 18) só rodam com o prompt que cada modelo ganhou na
afinação. Rodar a escala inteira com um prompt que não é o melhor daquele modelo mediria
o prompt, não o modelo. A KB do 3.1-flash-lite/central que estava em curso termina e fica
como ponto de comparação. O resto da fila foi suspenso.

1. **Afinação** (`afinar.sh` → `cen_afinar.json`): amostra do Q3, 3 professores de CC × 40
   obras, 120 obras, 98 delas com gabarito do autor. São 4 modelos (2.5-flash-lite,
   3.1-flash-lite, 3.5-flash-lite, 3.5-flash) × 5 prompts (padrão, central, top3, literal,
   conter) com `emb30`, mais os dois lite 3.x com central e literal **sem** lista
   (`nenhum`). Todas as rodadas são da mesma data, e o padrão roda de novo junto, em vez
   de vir do Q3.
2. **Critério fixado antes** de ver os resultados:
   - **elegível**: cobertura ≥ 0,90 das obras distintas;
   - **primário**: `acerta` contra o autor (obra com ≥ 1 palavra-chave do autor achada,
     limiar 0,75);
   - **desempate** dentro do ruído (≤ 2pp): F1 de recall e precisão contra o autor; depois,
     o menor custo em tokens de saída;
   - **padrão por inércia**: o prompt de produção só é trocado se o vencedor ganhar por
     mais de 2pp.
3. **Validação** em amostra DIFERENTE: as 130 obras do Q4, com resumo. Vencedor contra
   padrão, por modelo, medidos pelo núcleo dos fortes e pelo gabarito. Se a vantagem não
   se repetir, fica o padrão.
4. **Escala, em degraus** (decisão de 24/10, 15h): explorar em amostra, porque é rápido e
   permite testar mais coisas, e só subir quando a configuração estiver escolhida.
   - **Amostras** (120–130 obras, minutos por célula): prompts, complemento, vocabulário,
     votação (passo 15), outra área (passo 18) e tese em pedaços (F5).
   - **Fim a fim reduzido**: ~~reextrair só os professores citados na bateria~~. Não serve:
     22 das 34 perguntas são «quem pesquisa X?» sobre o departamento inteiro, e só 12 citam
     professores (Lifschitz, S. Barbosa, Endler, Casanova, Haeusler, Kalinowski, A. Garcia).
     Reextrair esses 7 mediria as 12 e diluiria as outras. Como as KBs de CC inteira com
     «central» já existem, o fim a fim barato é **só a bateria** sobre elas, pagando só as
     chamadas da busca. Roda depois da afinação.
   - **CC inteira, uma vez, no fim**, com a configuração vencedora de cada modelo, para ver o
     comportamento em escala.

   Primeira medida de escala, já feita antes da afinação: KBs de CC inteira (58
   professores, 7.276 obras, lote 80, `emb30`):

   | KB | cobertura | fatos | conceitos | controlados | tempo | tokens entrada / saída | US$ |
   |---|---|---|---|---|---|---|---|
   | 2.5-flash-lite / padrão | 0,91 | 18.092 | 6.910 | 2.524 (37%) | 100 min | 556k / 813k | 0,38 |
   | 3.5-flash-lite / central | 0,93 | 12.631 | 3.767 | 1.720 (46%) | 59 min | 544k / 492k | 1,39 |
   | 3.1-flash-lite / central | **0,97** | 11.552 | 2.543 | 1.229 (48%) | 44 min | 533k / 463k | 0,83 |

   Com o prompt «central», os lite 3.x **não** perderam obras em lote de 80, ao contrário
   do prompt padrão nas amostras (cobertura 0,82–0,91). Extraem 35–40% menos fatos e
   menos da metade dos conceitos distintos, com fração controlada maior. São mais rápidos,
   mas custam 2 a 3,6 vezes mais que o 2.5-flash-lite, porque a saída é cara. As bases
   ficam em `/tmp/kb_*.pl` no contêiner, para o fim a fim de busca.

**Complemento dirigido (2ª passagem), proposta da revisão de 24/10.** Quando a extração
traz pouco ou deixa algo de fora, uma segunda chamada ao MESMO modelo pede só o que
falta. A lacuna é achada por regra determinística, sem LLM, fixada antes dos dados
(`modelos_extracao.lacunas`, sufixo `+completar` no prompt):
1. obra devolvida vazia → «o conceito CENTRAL»;
2. obra com resumo (≥ 300 car.) e 1 conceito só → «conceitos secundários: método e domínio
   de aplicação»;
3. obra com resumo, ≥ 2 conceitos e nenhum `usa_metodo` → «o método/técnica usado».

A 2ª chamada leva só essas obras, cada uma com `ja_extraido` e `falta`, e a ordem de
devolver só o que falta, só se o texto disser, sem repetir. Obra em coautoria vai uma vez
só. Mede-se, separado da 1ª passagem: obras reenviadas, obras ganhas, pares novos e os
tokens da 2ª passagem. Também entram as obras e pares que a 2ª passagem acerta contra o
gabarito do autor, para ver se o complemento traz acerto ou só volume.

Na afinação: `padrao+completar` e `central+completar` nos 4 modelos (8 células a mais,
32 no total). No critério de escolha o complemento é uma variante como as outras, e o
custo extra entra no desempate.

Relação com o estado da arte: é o *gleaning* do GraphRAG (Edge et al., 2024, «From Local
to Global»), que pergunta de novo ao LLM se entidades ficaram de fora. A diferença aqui
é que a pergunta é **dirigida**: a regra diz o que falta e em qual obra, e só essas obras
voltam. É também a alternativa barata à cascata (passo 12): o mesmo modelo, perguntado de
novo, em vez de mandar ao modelo forte. **Fine-tuning** (treinar pesos, por exemplo
destilar as saídas do forte num modelo pequeno) é outra coisa e fica como trabalho futuro.

Smoke test (Lifschitz, 8 obras com resumo, 3.5-flash-lite/central): 5 obras reenviadas
(3 vazias, 2 sem método), 2 obras ganhas, 4 pares novos, ~2,3k tokens de entrada e 198 de
saída na 2ª passagem.

**Condição que mudava entre rodadas: conceitos crescidos no grafo (achado em 24/10, 15h20).**
A extração grava no grafo de PRODUÇÃO todo conceito que não casa com a ontologia
(`growth._anchor_or_grow`: `MERGE (:OntologyClass {grown: true})`), e esses nós passam a
ser alvo de casamento (limiar 0,88) nas rodadas seguintes. Há 21.984 crescidos, ao lado
de 15.070 controlados, sem data nem ligação; não dá para separar quais vieram dos
experimentos. Os candidatos que vão no prompt **já excluíam** os crescidos
(`so_ontologia`), então `emb30` e a métrica de controlados não foram afetados. O que
mudava era o rótulo final dos conceitos novos e o vocabulário `tudo`. Havia ainda o cache
de processo (`_ATOM_CACHE`), que passava o mapeamento de uma célula para a seguinte.

Correção (`modelos_extracao._isolar_crescimento`), proposta na revisão:
- cada rodada tem uma **etiqueta**;
- o que ela cresce vai ao grafo marcado com `experimento = <etiqueta>`;
- a rodada só enxerga os nós de produção (sem marca) e os seus, como uma execução de
  produção;
- **no fim, apaga só os nós com a sua etiqueta**, e o grafo volta ao estado de produção;
- o cache é zerado a cada célula.

Teste: um conceito inventado é criado marcado, a variante no plural casa com ele na
mesma rodada, e no fim ele é apagado; o grafo volta a 37.057 nós. No `kb_variante`, os
marcados ficam até a bateria rodar sobre a KB, e depois se apagam com `--apagar ETIQUETA`.

**Parâmetros novos** (revisão de 24/10), como modificadores do prompt
(`modelos_extracao.ler_prompt`):

| modificador | o que faz |
|---|---|
| `fechado` | use SOMENTE a lista; nada de criar conceito |
| `aberto` | ignore a lista; crie com os termos do texto e mapeie depois |
| `+t0`, `+t0.7` | temperatura; a de produção é 0,2 |
| `+pensar:low` | nível de raciocínio (família 3.x) |
| `+pensar:N` | orçamento de raciocínio (família 2.5) |

No smoke test, o 3.5-flash com `pensar:low` gastou **0 tokens de raciocínio, contra
2.286**, rodou 2,4× mais rápido e devolveu 14 fatos em vez de 18. Já `pensar:0` na família
3.x volta vazio (a API não aceita orçamento ali), então não se usa.

**A afinação foi refeita do zero com isolamento (v1, 50 células).** As 32 de antes, mais:
- `fechado` e `aberto` nos 4 modelos;
- `t0` e `t0.7` nos 4 modelos;
- `pensar:low` no 3.5-flash, com o padrão e o central.

A v0 (16 células sem isolamento) fica guardada em `/tmp/cen_afinar_v0_sem_isolamento.json`.

**Base de referência limpa (24/10, 15h36, autorizado na revisão: «pode fazer o que quiser
com a base»).** Para nenhuma rodada herdar o que outra deixou, saíram
do grafo os **10.701 conceitos crescidos que nenhum fato da KB de produção usa**: sobras
de experimentos e de execuções antigas, sem relação com nenhum nó. Saiu também o marcado
da rodada interrompida. Ficam os **15.070 controlados** (CSO + VIVO) e os **11.286
crescidos que a KB de produção usa**, que são a base fixa de todos os testes daqui em
diante, cada um isolado pela sua etiqueta. O backup (rótulos + embeddings) está em
`dados_artigo/backup_crescidos_20261024T183538.{json,npz}`, para restauração exata.

Verificação: os temas da bateria continuam casando (machine learning, bancos de dados,
deep learning, ontologias, IoT, blockchain, PLN, sistemas de recomendação, visão
computacional), e o site responde. A afinação v1 recomeçou do zero sobre essa base.

Consequências:
- **as três KBs de CC inteira** (fim a fim) foram construídas antes da limpeza, e os
  crescidos delas foram apagados. Não servem para rodar a bateria; a rodada final de
  escala refaz as KBs já com isolamento;
- **os experimentos anteriores** rodaram com o grafo maior. O teste de deriva na v1
  (células padrão/`emb30` contra o Q3) diz se precisam ser refeitos.

**Teste de deriva — 2.5-flash-lite: sem deriva.** Mesma amostra Q3, prompt padrão, `emb30`:

| | Q3 (manhã, grafo antigo) | v1 (base limpa, isolada) |
|---|---|---|
| fatos | 270 | 274 |
| conceitos | 201 | 201 |
| controlados | 101 | 102 |
| cobertura (obras distintas) | 0,92 | 0,92 |

O jaccard dos pares entre as duas é 0,63, no piso de ruído (0,65–0,70, medido em 240
obras; numa amostra menor varia mais). Os resultados anteriores do modelo de produção
valem. Os outros modelos são conferidos quando as células deles saírem. Cada célula da
v1 apagou de 3 a 22 conceitos crescidos próprios.

| modelo | Q3 (manhã): fatos / conceitos / ctr / cob | v1: fatos / conceitos / ctr / cob | jaccard |
|---|---|---|---|
| 2.5-flash-lite | 270 / 201 / 101 / 0,92 | 274 / 201 / 102 / 0,92 | 0,63 |
| 3.1-flash-lite | 97 / 19 / 16 / 0,77 | 95 / 19 / 15 / 0,75 | **0,94** |
| 3.5-flash-lite | 128 / 69 / 39 / 0,75 | 148 / 76 / 47 / **0,87** | **0,41** |

O 3.5-flash-lite variou além do piso do 2.5-flash-lite: cobertura +12pp, jaccard 0,41.
Mas esse piso (0,68) é de OUTRO modelo, e a cobertura do 3.5-flash-lite já oscilava muito
em outras condições (0,55–0,91). Sem o ruído próprio dele, não dá para atribuir a
diferença à base limpa. Por isso foi para a fila (`ruido_modelos.sh`, depois da
afinação) o **piso de ruído por modelo**: padrão/`emb30` r2 e r3 para 3.1-flash-lite,
3.5-flash-lite e 3.5-flash, somando-se ao r1 da v1. Se o Q3 da manhã cair dentro da
faixa r1–r3, é ruído do modelo; se não, os resultados antigos do modelo são refeitos sob
isolamento. Esse ruído também serve à votação (passo 15).

**Teste de deriva:** as células padrão/`emb30` da v1 repetem as condições do Q3
(`grade_vocab`, manhã de 24/10). Se baterem dentro do ruído (~2pp contra o autor;
concordância ~0,68), os resultados anteriores valem. Se não, re-rodamos os experimentos
afetados sob isolamento.

Para o artigo: «Os prompts foram calibrados por modelo numa amostra de afinação; o
critério de escolha foi fixado antes de os resultados serem conhecidos, e o prompt
escolhido foi validado em amostra independente antes da execução em escala.» Isso também
responde a uma objeção previsível: «o modelo fraco perdeu porque o prompt era do forte».
18. [x] **Outra área** (não-CC): repetir Q6 numa área sem CSO. → Psicologia, todos os modelos (API e locais), padrão × calibrado; fechado/aberto.
19. [x] **Ollama** — liberado na revisão; 5 modelos locais numa máquina própria (GTX 980 Ti 6 GB, só GPU): afinação, formato, ruído, validação Q4, Psicologia.

> **Parado em 24/10, 11h30: os créditos pré-pagos da API Gemini acabaram** (HTTP 402
> «prepayment credits are depleted»). O primeiro 402 aparece no meio da KB de controle
> (2.5-flash-lite, `fim_a_fim.log` linha 67): ela saiu com cobertura de 0,05, e as KBs de
> 3.5-lite e 3.1-lite saíram vazias. Os três `/tmp/kb_*.pl` do contêiner **não valem** e
> precisam ser refeitos. `fim_a_fim.sh`, `rodada3.sh` e `rodada4.sh` foram interrompidos sem
> gastar nada. Os passos 11, 15, 16, 17, 18 e o F5 esperam crédito novo. Ao retomar, rodar
> de novo `fim_a_fim.sh` → `rodada3.sh` → `rodada4.sh`. O `rodada3.sh` espera o
> `== FIM`, então tirar do `fim_a_fim.log` a linha de aborto ou apontar para log novo.

## Resultados

### Q3 — vocabulário no contexto (embedding × nada × ontologia grande)

3 professores, 120 obras, lote 80, título+resumo. `controlados` = conceitos distintos do
vocabulário controlado (CSO/VIVO), em número absoluto; `%ctr` é razão e **engana quando o
volume desaba** (19 conceitos a 84% são 16 controlados). Prompt: ~2,8k tokens (emb30 / nada)
e ~15k tokens (2.000 conceitos).

| modelo | vocab | fatos | conceitos | controlados | %ctr | cobertura | seg |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | emb30 | 270 | 201 | 101 | 50% | 0,88 | 162 |
| 2.5-flash-lite | nenhum | 305 | 241 | 115 | 48% | 0,91 | 116 |
| 2.5-flash-lite | grande:2000 | 351 | 278 | **127** | 46% | **0,93** | 107 |
| 3.1-flash-lite | emb30 | 97 | 19 | 16 | 84% | 0,73 | 22 |
| 3.1-flash-lite | nenhum | 187 | 96 | 59 | 62% | 0,88 | 54 |
| 3.1-flash-lite | grande:2000 | 185 | 52 | 34 | 65% | 0,93 | 39 |
| 3.5-flash-lite | emb30 | 128 | 69 | 39 | 56% | 0,72 | 34 |
| 3.5-flash-lite | nenhum | 177 | 95 | 59 | 62% | 0,87 | 40 |
| 3.5-flash-lite | grande:2000 | 132 | 24 | 19 | 79% | 0,88 | 24 |
| 2.5-flash | emb30 | 269 | 197 | 99 | 50% | 0,88 | 204 |
| 2.5-flash | nenhum | 321 | 232 | 112 | 48% | 0,88 | 237 |
| 2.5-flash | grande:2000 | 343 | 265 | 129 | 49% | 0,90 | 253 |
| 3.5-flash | emb30 | 258 | 188 | 89 | 47% | 0,93 | 122 |
| 3.5-flash | nenhum | 257 | 197 | 83 | 42% | 0,93 | 142 |
| 3.5-flash | grande:2000 | 279 | 199 | 89 | 45% | 0,95 | 155 |

Concordância com 2.5-flash-lite (emb30), contra o teto de ruído ~0,68: 2.5-flash **0,51** ·
3.5-flash **0,39** · 3.5-flash-lite **0,18** · 3.1-flash-lite **0,06**.

**Leitura.**
1. **Reduzir a ontologia por embedding NÃO melhorou nenhum modelo.** Na família 2.5, mandar
   2.000 conceitos (~15k tokens) deu MAIS conceitos controlados (101→127) e cobertura maior
   (0,88→0,93) — acima do piso (cobertura era 0,91 constante nas 3 repetições). Nos *lite* novos,
   a lista curta de 30 candidatos foi a PIOR condição (cobertura 0,72–0,73): o modelo se agarra
   aos candidatos e pula obras. O embedding se justifica por **custo de tokens**, não por qualidade.
2. **Sem efeito de limite de contexto nesta escala:** 2,8k → 15k tokens não degradou ninguém
   (todos longe de 1M). O teste de contexto de verdade é a etapa 3.
3. **Escada (prévia de Q1):** 2.5-flash-lite ≈ 2.5-flash em tudo (99–129 controlados, mesma
   cobertura) com **metade do tempo** — o maior não compra nada. 3.5-flash tem a melhor cobertura
   (0,93–0,95) mas menos conceitos controlados (83–89). O **ponto de quebra** são os *lite* das
   gerações 3.x: rápidos (22–54 s) e esparsos — 16–59 controlados, concordância 0,06–0,18,
   muito abaixo do teto; extraem pouco e outra coisa.
4. Ressalva: «controlado» ≠ «correto». Esta etapa mede ancoragem e completude, não acerto do
   conceito; o acerto entra na etapa 5 (busca) e no gabarito.

### Q2/Q4 — contexto: lote de 25, 100 e 300 obras por chamada

2 professores mais prolíficos de CC, 600 obras, vocabulário emb30, título+resumo. O lote
define o tamanho do prompt: ~2,8k, ~6k e ~15k tokens (todos a ~1,5% do limite de 1M).
*Correção (24/10, 2ª rodada)*: as 600 obras são **527 distintas** (coautorias entre os
dois professores vão nos dois lotes); a cobertura abaixo é sobre as 527 — antes estava
dividida por 600 e saía subestimada (0,83–0,88). As leituras relativas não mudam.

| modelo | lote | tokens | fatos | conceitos | controlados | cobertura | seg |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | 25 | 2,8k | 1212 | 568 | 279 | 0,94 | 472 |
| 2.5-flash-lite | 100 | 6,1k | 1471 | 726 | **329** | 0,99 | 387 |
| 2.5-flash-lite | 300 | 14,9k | 1507 | 727 | 301 | 0,99 | **350** |
| 3.5-flash | 25 | 2,8k | 1280 | 552 | 268 | 1,00 | 519 |
| 3.5-flash | 100 | 6,1k | 1239 | 514 | 229 | 1,00 | 405 |
| 3.5-flash | 300 | 14,9k | 947 | 340 | **165** | 1,00 | 287 |
| 3.5-flash-lite | 25 | 2,8k | 656 | 201 | 123 | 0,82 | 127 |
| 3.5-flash-lite | 100 | 6,1k | 662 | 134 | 88 | 0,91 | 85 |
| 3.5-flash-lite | 300 | 14,9k | 322 | 17 | **15** | **0,55** | 38 |

**Leitura.**
1. **O limite anunciado (1M tokens) não é o limite útil.** A degradação começa duas ordens de
   grandeza antes, e o ponto depende do modelo — é isso que entra na tabela final.
2. **2.5-flash-lite é robusto até ~15k tokens**: cobertura 0,94→0,99 e mais conceitos
   controlados com lote maior; o lote pequeno (25) é o PIOR (−5pp de cobertura, −15% de
   controlados) e o mais lento. Para este modelo, juntar obras numa chamada ajuda.
3. **3.5-flash mantém a cobertura (1,00) mas extrai mais raso** com texto grande: −38% de
   conceitos controlados de 25 para 300 obras. Responde todas as obras, com menos em cada.
4. **3.5-flash-lite desaba**: a partir de ~6k tokens perde profundidade e em ~15k responde
   só metade das obras (cobertura 0,55) com 17 conceitos. Limite útil: lotes de ≤25 obras.
5. Resposta a «texto muito grande extrai pior?»: **sim, mas não para todos** — o modelo mais
   barato da família 2.5 é o mais tolerante; os maiores e os *lite* novos pioram.

### Q4 — texto: só título × título+resumo

As mesmas 130 obras, todas com resumo (média 1.088 caracteres, ~270 tokens por obra; o
extrator corta em 1.200), lote 80, emb30. Única variável: mandar ou não o resumo.

| modelo | só título: fatos · controlados · cobertura | título+resumo: fatos · controlados · cobertura | Δ controlados | seg (resumo) |
|---|---|---|---|---|
| 2.5-flash-lite | 314 · 116 · 0,95 | 553 · **190** · 0,96 | **+64%** | 282 |
| 2.5-flash | 386 · 132 · 0,92 | 755 · **246** · 0,96 | **+86%** | 520 |
| 3.5-flash | 295 · 89 · 0,96 | 380 · 119 · 0,96 | +34% | 200 |
| 3.5-flash-lite | 169 · 73 · 0,76 | 225 · 65 · **0,91** | −11% | 46 |
| 3.1-flash-lite | 138 · 41 · 0,75 | 204 · 43 · **0,90** | +5% | 46 |

**Leitura.**
1. **Mais texto por obra ajuda — muito — quando o modelo sabe usar.** Na família 2.5 o resumo
   quase dobra os conceitos controlados (+64% e +86%). Isso confirma por medição o que a
   seção de capacidade do documento de arquitetura dizia por argumento: o maior ganho
   pendente da base é **cobrir os 93% de obras sem resumo**, não trocar de modelo.
2. **Nos *lite* 3.x o resumo não acrescenta conhecimento**: só conserta a cobertura
   (0,75 → 0,90). Eles respondem mais obras, mas não extraem mais em cada uma.
3. **Texto «grande» por obra ≠ texto grande por chamada.** Aqui cada obra cresce ~15× (título
   → título+resumo) e nenhum modelo piora; na etapa de contexto, o que derrubava os *lite* era
   o NÚMERO de obras por chamada. O inimigo é a lista longa, não o texto longo.
4. 2.5-flash com resumo é o mais rico (246), mas o 2.5-flash-lite entrega **77% disso na
   metade do tempo** — o mesmo padrão das etapas anteriores.

### Q5 — quais etapas da busca precisam de modelo melhor

Bateria de 34 perguntas, KB de produção, sem juiz. Referência: `gemini-3.5-flash` em todas as
etapas. Cada número é a **concordância com a referência**: mesma intenção, jaccard dos
conceitos ancorados, jaccard do top-3 de pessoas. A referência rodada duas vezes dá o piso de
ruído — só conta o que cair claramente abaixo dele.

| rodada | intenção | conceitos | top-3 | zeros | seg |
|---|---|---|---|---|---|
| *referência × referência (ruído)* | 0,94 | 0,92 | 0,94 | 7 | 938 |
| busca inteira em 2.5-flash-lite | 0,97 | 0,82 | 0,88 | 6 | **405** |
| busca inteira em 3.1-flash-lite | 0,94 | 0,84 | 0,89 | 6 | **282** |
| busca inteira em 3.5-flash-lite | 0,94 | 0,82 | 0,88 | 9 | **281** |
| busca inteira em 2.5-flash | 0,91 | 0,82 | 0,86 | 7 | 806 |
| só **extrair entidades** fraca (3.1-flash-lite) | 0,94 | 0,93 | 0,94 | 6 | 798 |
| só **pessoa ou tema** fraca | 1,00 | 0,95 | 0,95 | 7 | 990 |
| só **resolver o tema** fraca | 0,97 | **0,84** | **0,89** | 6 | 799 |
| só **gerar a consulta** fraca | 1,00 | 0,95 | 0,97 | 7 | 805 |
| só **executar a consulta** fraca | 1,00 | 0,92 | 0,93 | 7 | 946 |
| só **evidência combinada** fraca | 1,00 | 0,98 | 1,00 | 7 | 904 |
| só **explicar evidência** fraca | 1,00 | 0,95 | 0,96 | 7 | 857 |

**Leitura.**
1. **Na busca, o tamanho do modelo quase não importa.** Os quatro modelos, do maior
   (2.5-flash) ao mais barato (3.x-lite), se afastam da referência na MESMA medida
   (conceitos 0,82–0,84). O desvio é de «trocou de modelo», não de «trocou por um mais
   fraco» — e os *lite* rodam a bateria **3 a 4× mais rápido**.
2. **Uma única etapa responde por esse desvio: resolver o tema.** Com o modelo fraco só ali,
   os conceitos caem para 0,84 — exatamente o desvio da busca inteira. As outras seis
   etapas com LLM ficam dentro do ruído.
3. **Gerar a consulta com o modelo fraco não muda nada** (0,95 / 0,97). A hipótese de que essa
   seria a etapa exigente estava errada: o contrato estruturado (a consulta tem de caber no
   TBox) e o executor simbólico seguram o modelo pequeno. É a tese do artigo medida.
4. Ressalva: concordância com a referência não é acerto. Esta bateria mede estabilidade da
   resposta; o acerto (precisão julgada, gabarito humano) é a próxima medição. E a etapa de
   explicação vem depois do ranking — a qualidade do TEXTO dela não é medida aqui.

### Passo 8 — cenários: tamanho do texto × quanto da ontologia vai no prompt

`scripts/experimentos/cenarios.py`; dados `cen_texto.json`, `cen_ontologia.json`,
`cen_tese.json`. Modelos: 2.5-flash-lite (produção), 3.5-flash-lite (fraco), 3.5-flash (forte).

**F1 — texto natural de tamanhos diferentes.** 59 obras (10 professores de qualquer
área) com resumo ≥2.000 caracteres (média ~2,6k); emb30. O extrator corta o resumo em
1.200; aqui o corte é refeito para 300, 1.200 e o resumo inteiro.

| modelo | só título | resumo 300 | resumo 1.200 (produção) | resumo inteiro |
|---|---|---|---|---|
| 2.5-flash-lite — conceitos/obra | 2,71 | 3,16 | 5,59 | 6,29 |
| 2.5-flash-lite — controlados | 17 | 22 | 56 | 51 |
| 3.5-flash — conceitos/obra | 2,67 | 3,00 | 3,28 | 3,24 |
| 3.5-flash-lite — conceitos/obra | 1,41 (cob 0,79) | 1,72 | 1,97 | 2,10 |

**Há teto por obra, e ele é do modelo**: o 3.5-flash para em ~3 conceitos/obra a partir
de 300 caracteres; o 3.5-flash-lite em ~2; o 2.5-flash-lite continua subindo até ~6 e
ganha pouco depois do corte de 1.200 (+0,7 conceito/obra, controlados iguais). O
corte atual de 1.200 caracteres não está deixando qualidade na mesa.

**F2 — quanto da ontologia mandar.** As 125 obras com resumo do Q4, resumo 1.200.
`embN` = os N vizinhos por embedding (o limiar de similaridade do `growth` corta antes:
emb300 só acrescenta ~1,6k tokens, não 300 rótulos); `controlada` = CSO+VIVO inteiras
(~15 mil rótulos, **95k tokens** por chamada); `tudo` = + os crescidos (**224k tokens**).
Medidas: controlados; núcleo dos fortes (acerta/confirm, como no Q6); gabarito dos
autores nas 32 obras que o têm (rec/prec, limiar 0,75).

| modelo | vocab | tokens/chamada | controlados | cob. | acerta núcleo | confirm | rec autor | prec autor |
|---|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | nenhum | 10,7k | 195 | 1,00 | 1,00 | 0,86 | 0,50 | 0,40 |
| 2.5-flash-lite | emb10 | 10,7k | 206 | 1,00 | 0,99 | 0,88 | 0,42 | 0,47 |
| 2.5-flash-lite | emb30 | 10,8k | 188 | 1,00 | 0,98 | 0,91 | 0,48 | 0,40 |
| 2.5-flash-lite | emb100 | 11,0k | 186 | 1,00 | 0,99 | 0,83 | 0,47 | 0,43 |
| 2.5-flash-lite | controlada | **95k** | **331** | 1,00 | 0,98 | **0,59** | **0,56** | **0,27** |
| 2.5-flash-lite | tudo | **224k** | 177 | **0,55** | 0,53 | 0,56 | 0,19 | 0,25 |
| 3.5-flash-lite | nenhum | 10,7k | 79 | 0,99 | **0,72** | 0,71 | 0,26 | 0,41 |
| 3.5-flash-lite | emb10 | 10,7k | 85 | 1,00 | 0,74 | 0,65 | 0,24 | 0,38 |
| 3.5-flash-lite | emb30 | 10,8k | 51 | 0,88 | 0,49 | 0,54 | 0,26 | 0,49 |
| 3.5-flash-lite | emb100 | 11,0k | 44 | 0,99 | 0,38 | 0,38 | 0,24 | 0,69 |
| 3.5-flash-lite | controlada | 95k | 59 | **0,54** | 0,39 | 0,73 | 0,22 | 0,48 |
| 3.5-flash-lite | tudo | 224k | 41 | **0,43** | 0,26 | 0,54 | 0,27 | 0,31 |
| 3.5-flash | nenhum | 10,7k | 127 | 1,00 | 0,96 | 0,82 | 0,45 | 0,51 |
| 3.5-flash | emb30 | 10,8k | 110 | 1,00 | 0,94 | 0,82 | 0,47 | 0,59 |
| 3.5-flash | emb100 | 11,0k | 57 | 0,68 | 0,54 | 0,70 | 0,38 | 0,53 |
| 3.5-flash | controlada | 95k | 130 | 1,00 | 0,79 | 0,66 | 0,40 | 0,49 |
| 3.5-flash | tudo | 224k | 147 | 1,00 | 0,96 | 0,75 | 0,51 | 0,45 |

(cobertura reescalada para as 125 obras distintas; a célula 3.5-flash/emb100 tem uma
falha de chamada — cobertura 0,68 — e deve ser lida como ruído de API.)

Leitura:
1. **Mandar a ontologia controlada inteira (95k tokens, ~9× a entrada) não compensa**:
   no 2.5-flash-lite dá +76% de «controlados» e o maior recall contra o autor (0,56),
   mas a precisão cai de ~0,40–0,47 para 0,27 e a concordância com os outros modelos
   de 0,91 para 0,59 — o modelo passa a **escolher rótulos da lista** em vez de dizer
   do que a obra trata. «Mais conceitos controlados» não é «melhor».
2. **Ontologia inteira + crescidos (224k) quebra o 2.5-flash-lite** (responde metade
   das obras); o 3.5-flash aguenta 224k sem perder cobertura. Limite útil de lista no
   prompt: 2.5-flash-lite ≤ ~100k tokens, 3.5-flash-lite ≤ ~11k, 3.5-flash ≥ 224k.
3. **Embedding × nada**: para os fortes, empate dentro do ruído (núcleo 0,94–1,00; rec
   autor 0,45–0,50). Para o 3.5-flash-lite, **nada ou só 10 vizinhos é melhor** que
   30–100 (núcleo 0,72–0,74 × 0,38–0,49) — a lista longa o faz repetir rótulos dela. O
   embedding serve para **economizar contexto**, e só com lista curta.
4. Como o mapeamento ao vocabulário controlado acontece DEPOIS (`resolve_or_grow`), a
   linha «nenhum» já é a estratégia do DNB (gerar livre, mapear depois) — ver passo 13.

**F3 — um documento uma ordem de grandeza maior: a tese do Antony** (643 mil caracteres;
cada corte enviado como UMA obra).

| corte | 2.5-flash-lite emb30 | 2.5-flash-lite controlada | 3.5-flash emb30 | 3.5-flash-lite emb30 |
|---|---|---|---|---|
| 1k caracteres | 5 | 1 | 2 | 2 |
| 4k | 7 | 6 | 3 | 3 |
| 16k | 14 | 11 | 4 | 4 |
| 64k (~17k tokens) | 17 | 17 | 5 | 5 |
| 256k (~65k tokens) | 15 | 14 | 3 | **0** |
| inteira (~150k tokens) | 31 | 14 | 5 | **0** |

O 3.5-flash devolve, para a tese inteira, exatamente as ideias centrais —
decision_support_systems, knowledge_construction, knowledge_representation,
neurosymbolic_ai, ontological_support — **com o mesmo número de conceitos (≈5) para 4k
ou 643k caracteres**. O 2.5-flash-lite vai a 15–31, com duplicatas e periferia
(«architectural_knowledge_exploiting» duas vezes, «it_service_contracts», «bndes»).
O 3.5-flash-lite devolve **vazio** a partir de ~65k tokens.

Leitura:
1. **Bate no teto, sim**: tratado como uma obra só, um documento de 643k caracteres
   rende o mesmo que um de 16–64k. Texto 40× maior ≠ 40× mais conceitos — o modelo
   resume. Para extrair o documento todo é preciso **picotar** (F5, na fila).
2. **«Extrai menos mas pega a ideia central» é exatamente o 3.5-flash** com texto longo.
3. O limite útil de TEXTO do 3.5-flash-lite (~17k tokens) é o mesmo do de LISTA
   (~11k): o problema dele é tamanho de entrada, não o tipo.

**F4 — segundo documento: a proposta de dissertação da Luciana** (21 mil caracteres,
~7k tokens; agora com tokens reais da API):

| corte | 2.5-flash-lite | 3.5-flash | 3.5-flash-lite |
|---|---|---|---|
| 1k | 3 | 2 | 2 |
| 4k | 4 | 3 | 2 |
| 16k | 19 | 5 | 4 |
| inteira (21k) | 25 | 4 | 4 |
| tokens saída / raciocínio (inteira) | 574 / 0 | 111 / **1.587** | 83 / 0 |

Mesmo padrão da tese: o 3.5-flash fica em 4–5 conceitos centrais (on_dbtuning,
tuning_method, spin, swrl, database_tuning); o 2.5-flash-lite vai a 25 com detalhe
útil (allegrograph, dexter, tpc_h, materialized_view) **e erros de sentido**
(«parameter_efficient_tuning», «fine_tuning_learning», «intelligent_tutoring_systems»:
confunde *tuning* de banco de dados com ajuste fino de redes). Mais conceitos traz
mais periferia e mais erro — o que o gabarito dos autores já mostrava (passo 10).
Custo escondido: o 3.5-flash gasta ~14× mais tokens **raciocinando** do que respondendo,
cobrados como saída.

#### F5 — a tese em pedaços de 16k (lote 1: um pedaço por chamada)

`cen_tese_pedacos_l1.json`: a tese de Seabra (2026) em 38 pedaços de 16k caracteres, com a
configuração validada de cada modelo. «Frequência» = em quantos pedaços o conceito apareceu.

| modelo | tese inteira de uma vez | 38 pedaços: distintos (pedaços com conceito) | mais frequentes |
|---|---|---|---|
| **3.5-flash-lite** (literal/nenhum) | **0 conceitos** | **49 (38/38)** | decision support techniques 20, semantic service 15, neurosymbolic AI 9, LLM 9 |
| 3.1-flash-lite (central/nenhum) | — | 48 (38/38) | decision support techniques 26, LLM 18, neurosymbolic AI 14, ontology 13 |
| 2.5-flash-lite (top3) | 31 (com ruído) | 24 (38/38) | knowledge representation 24, decision support system 18, knowledge graphs engineering 16 |
| 3.5-flash (padrão) | 5 | 26 (38/38) | decision support system 29, knowledge representation 20, knowledge construction 16 |

**Leitura.**
1. **Pedaços resolvem o colapso por tamanho**: o 3.5-flash-lite, que devolvia lista vazia com
   o texto inteiro, extrai de todos os 38 pedaços.
2. **A frequência entre pedaços ordena por importância**: os conceitos mais repetidos são o
   núcleo da tese (apoio à decisão, representação de conhecimento, IA neurossimbólica,
   construção de conhecimento). Um «map-reduce» barato: o modelo fraco lê cada pedaço, a
   contagem decide o que é central, e o modelo forte não é necessário para documento longo.
3. Nos detalhes, os pedaços trazem também os temas laterais de cada capítulo (LLM,
   semantic service). Se o uso pedir só o tema central, basta um corte de frequência.

**Lote 8** (`cen_tese_pedacos_l8.json`: 8 pedaços, ~128k caracteres, por chamada): **todos os
modelos cobrem os 38 pedaços** e rodam 1,5–3× mais rápido que com lote 1. Conceitos distintos
(lote 8 / lote 1): 2.5-flash-lite 12 / 24; 3.5-flash 19 / 26; 3.1-flash-lite 65 / 48;
3.5-flash-lite 65 / 49. O 3.5-flash-lite, que colapsava com o texto inteiro (643k), aguenta
128k por chamada quando o texto vem dividido em itens: o que o derruba é o bloco único
longo, não o volume total. Os fortes ficam mais concisos com lote maior; os lite 3.x, mais
prolixos.

### Passo 9 — posição dentro do lote («lost in the middle»?)

Sem chamada nova (`scripts/experimentos/posicao_lote.py` sobre `grade_contexto.json`,
ordem em `ordem_contexto.json`). Só as 454 obras exclusivas de um professor (as em
coautoria vão em dois lotes, em posições diferentes). Posição do lote em 5 faixas;
cobertura por faixa (entre parênteses, a MESMA obra no lote de 25, controle):

| modelo | lote | faixa 1 (início) | 2 | 3 | 4 | 5 (fim) |
|---|---|---|---|---|---|---|
| 2.5-flash-lite | 300 | 0,96 (0,95) | 1,00 (0,93) | 0,99 (0,90) | 1,00 (0,90) | 1,00 (0,99) |
| 3.5-flash | 300 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 |
| 3.5-flash-lite | 100 | 0,90 (0,68) | 0,92 (0,78) | 0,86 (0,84) | 0,92 (0,82) | 0,88 (0,90) |
| 3.5-flash-lite | 300 | 0,49 (0,82) | 0,50 (0,65) | 0,55 (0,79) | 0,48 (0,75) | 0,50 (0,95) |

Conceitos por obra seguem o mesmo padrão (3.5-flash cai de 2,3 para 1,6 em todas as
faixas por igual com lote 300).

**Leitura.** **Não há efeito de posição** nesta tarefa: nem a curva em U de Liu et al.
(2024), nem queda no fim do prompt (que indicaria saída truncada). Quando um modelo
piora com lote grande, piora **igual em todas as posições**: o 3.5-flash-lite com 300
obras pula ~metade delas espalhadas pelo lote todo, e o 3.5-flash fica mais raso em
todas. O efeito é de **carga** (quantas obras por chamada), não de **onde** a obra está —
reordenar o lote não resolveria; diminuir o lote, sim. Diferença para os benchmarks de
agulha-no-palheiro: lá a informação útil é uma; aqui toda obra é «agulha».

### Passo 10 — gabarito dos autores (palavras-chave do Lattes)

O XML do Lattes traz `PALAVRAS-CHAVE` (até 6) por produção, escritas pelo próprio
autor; a ingestão não as carrega. `scripts/experimentos/gabarito_autores.py construir`
lê os zips dos 69 professores de CC com CV e casa por título normalizado:
**4.289 de 8.478 produções (51%) têm palavras-chave do autor** — mas só 263 delas
têm também resumo (quem tem resumo raramente tem palavra-chave, e vice-versa).

Medida: o autor escreve em PT e o extrator em EN, então o casamento é por
similaridade de embedding (o mesmo embedder da busca) ≥ limiar; calibrado à mão
(`calibrar`): ≥0,75 os pares batem («Aprendizado por Reforço»↔reinforcement learning
0,73; «Redes Neurais»↔neural networks 0,75; «Interpretação Sísmica»↔seismic
interpretation 0,85); abaixo de ~0,70 aparecem vizinhos errados. Relato 0,75 (e 0,70
entre parênteses; a ordem entre modelos não muda). `rec` = palavras do autor achadas
entre os conceitos; `prec` = conceitos que batem com alguma palavra do autor (limite
INFERIOR: o autor dá poucas palavras); `acerta` = obras com ≥1 palavra do autor achada.
Denominador = todas as obras da amostra que têm gabarito (as não respondidas contam).

**Piso de ruído** (2.5-flash-lite, mesmas 153 obras, 3 execuções): rec 0,270–0,279,
prec 0,344–0,364, acerta 0,58–0,60 → diferenças de ~2pp são ruído.

**Amostra do Q3** (98 obras com gabarito, quase todas só com título):

| modelo | vocab | c/obra | rec | prec | acerta |
|---|---|---|---|---|---|
| 2.5-flash-lite | emb30 | 2,23 | 0,32 (0,41) | 0,38 (0,48) | 0,64 (0,74) |
| 2.5-flash-lite | grande:2000 | 3,01 | 0,31 (0,43) | 0,29 (0,38) | 0,59 (0,72) |
| 2.5-flash | emb30 | 2,26 | 0,29 (0,41) | 0,36 (0,48) | 0,62 (0,74) |
| 3.5-flash | emb30 | 2,27 | 0,26 (0,38) | 0,33 (0,45) | 0,57 (0,72) |
| 3.5-flash-lite | emb30 | 1,01 | 0,19 (0,27) | **0,53 (0,68)** | 0,43 (0,53) |
| 3.5-flash-lite | nenhum | 1,51 | 0,25 (0,34) | 0,45 (0,58) | 0,59 (0,74) |
| 3.1-flash-lite | emb30 | 0,90 | 0,13 (0,20) | 0,41 (0,52) | 0,34 (0,43) |
| 3.1-flash-lite | nenhum | 1,62 | 0,24 (0,36) | 0,40 (0,56) | 0,57 (0,71) |

**Amostra do Q4/Q6** (só 32 obras com resumo E gabarito — indicativo):

| modelo / prompt | c/obra | rec | prec | acerta |
|---|---|---|---|---|
| 2.5-flash-lite / padrão | 3,72 | **0,52** | 0,45 | **0,94** |
| 2.5-flash / padrão | 3,56 | 0,48 | 0,47 | 0,91 |
| 3.5-flash / padrão | 3,16 | 0,46 | 0,49 | 0,91 |
| 3.5-flash-lite / padrão | 2,00 | 0,34 | 0,59 | 0,81 |
| 3.5-flash-lite / central | 1,41 | 0,30 | **0,69** | 0,78 |
| 3.1-flash-lite / padrão | 1,91 | 0,21 | 0,34 | 0,53 |
| 3.1-flash-lite / central | 2,25 | 0,26 | 0,35 | 0,63 |
| 2.5-flash-lite / só título | 2,31 | 0,41 | 0,54 | 0,81 |

**Leitura.**
1. **Primeira medida de ACERTO (não de concordância) — e confirma a hierarquia**:
   2.5-flash-lite ≥ 2.5-flash ≥ 3.5-flash > 3.5-flash-lite > 3.1-flash-lite em recall e
   em «acerta». O modelo de produção (o mais barato da família 2.5) é o melhor também
   contra o autor.
2. **A hipótese «extrai menos mas acerta» vale para a PRECISÃO**: o 3.5-flash-lite tem
   a maior precisão de todos (0,53–0,69 contra 0,33–0,49 dos fortes) — o pouco que
   diz bate com o autor. O que ele perde é recall: acha ~60% do que os fortes acham.
3. **Mais vocabulário no prompt = menos precisão** (2.5-flash-lite: 0,38 com emb30 →
   0,29 com grande:2000): mais conceitos por obra, mais deles fora do que o autor diria.
   Reforça que «mais conceitos controlados» (Q3) não é o mesmo que «melhor».
4. **Para os lite 3.x, tirar o recorte por embedding ajuda contra o autor também**
   (acerta 0,34→0,57 e 0,43→0,59 com «nenhum») — mesma direção do Q3.
5. Resumo ajuda o forte (2.5-flash-lite rec 0,41→0,52 de só título para título+resumo).
6. Limites: recall absoluto baixo (~0,3) porque palavra do autor nem sempre está no
   título (e 93% das obras não têm resumo); amostra com resumo pequena (32).

### Passo 17 — afinação do prompt por modelo (v1, base limpa, isolada)

`cen_afinar.json` tem 50 células na amostra Q3: 114 obras distintas, 98 com gabarito do
autor. As métricas estão em `aval_autor.json` (limiar 0,75). A escolha foi feita por
`escolher_prompt.py` com o critério fixado antes, e o resultado está em
`escolha_afinacao.json`. `acerta` = obras com ≥ 1 palavra-chave do autor achada. «inel.» =
cobertura < 0,90.

| prompt / vocab | 2.5-flash-lite | 3.1-flash-lite | 3.5-flash-lite | 3.5-flash |
|---|---|---|---|---|
| padrão / emb30 | 0,63 | 0,34 inel. | 0,61 inel. | 0,58 |
| central / emb30 | 0,59 | 0,55 | 0,57 | 0,60 |
| top3 / emb30 | **0,67** | 0,31 inel. | 0,45 inel. | 0,55 |
| literal / emb30 | 0,57 | 0,51 | 0,58 | 0,58 |
| conter / emb30 | 0,65 | 0,24 inel. | 0,39 inel. | 0,61 |
| fechado / emb30 | 0,48 | 0,22 inel. | 0,15 inel. | 0,18 inel. |
| aberto / emb30 | 0,58 | 0,26 inel. | 0,44 inel. | 0,56 |
| padrão + t0 | 0,64 | 0,34 inel. | 0,45 | **0,65** |
| padrão + t0,7 | 0,65 | 0,32 inel. | 0,41 inel. | 0,56 |
| padrão + completar | **0,67** | 0,46 | 0,44 inel. | 0,59 |
| central + completar | 0,61 | 0,52 | 0,59 inel. | 0,58 |
| central / **nenhum** | — | **0,70** | 0,61 | — |
| literal / **nenhum** | — | 0,61 | **0,63** | — |
| padrão + pensar:low | — | — | — | 0,56 (1/3 da saída) |
| central + pensar:low | — | — | — | 0,43 |

**Vencedores pelo critério fixado antes** (a validar na Q4):

| modelo | vencedor | padrão → vencedor | motivo |
|---|---|---|---|
| 2.5-flash-lite | top3 / emb30 | 0,63 → 0,67 | +4pp; empate com padrão+completar, desempate por F1 |
| 3.1-flash-lite | **central / nenhum** | 0,34 (inel.) → **0,70** | +37pp |
| 3.5-flash-lite | literal / nenhum | 0,61 (inel., cob 0,87) → 0,63 | cobertura 0,87 → 0,99 |
| 3.5-flash | padrão + t0 | 0,58 → 0,65 | +7pp |

**Leitura.**
1. **O modelo mais fraco, com o prompt certo, chega ao nível do de produção.** O
   3.1-flash-lite vai de 0,34 a **0,70** com «central» sem lista. Pela métrica do autor, é o
   maior «acerta» da afinação, à frente do 2.5-flash-lite (0,63–0,67), com precisão 0,41
   contra 0,38–0,40. É a hipótese da revisão medida: o fraco perdia pelo prompt, não pela
   capacidade.
2. **Os lite 3.x vencem SEM lista de candidatos.** Com `emb30` eles se prendem à lista e
   devolvem pouco. É a mesma direção do passo 13 (DNB: extrair livre, mapear depois).
3. **Vocabulário fechado é o pior em todos os modelos** (0,15–0,48). Proibir conceito fora
   da lista derruba o recall (0,06–0,21) e mal sobe a precisão. Pedir o oposto («aberto»)
   também não ajuda com a lista no prompt: a instrução e a lista se contradizem.
4. **No 2.5-flash-lite, o prompt quase não importa.** Tudo entre 0,57 e 0,67, exceto o
   fechado. O ganho do top3 (+4pp) está no limite. Temperatura 0 / 0,2 / 0,7: 0,64 / 0,63
   / 0,65, sem efeito.
5. **3.5-flash com raciocínio baixo** dá 0,56 contra 0,58 do padrão, dentro do ruído, com
   **um terço dos tokens de saída** (8,3k contra 22,7k). É candidato a configuração de
   custo. Com «central», o raciocínio baixo cai para 0,43: a instrução mais exigente
   precisa de raciocínio.
6. **O complemento dirigido** ajuda quem deixa obras vazias: 3.1-flash-lite padrão 0,34 →
   0,46, e a cobertura vai de 0,75 a 0,94. No 2.5-flash-lite empata com o melhor. Nos
   outros, não ajuda.
7. **O 3.5-flash-lite oscila muito entre condições quase iguais** (padrão 0,61; t0 0,45;
   t0,7 0,41). Com 98 obras, só a binomial já dá ±5pp. O ruído próprio de cada modelo
   (`cen_ruido_modelos.json`) diz quanto disso é acaso. Por isso o vencedor só vale
   depois da validação em outra amostra.

**Piso de ruído POR MODELO** (`cen_ruido_modelos.json`): o padrão/`emb30` repetido 3 vezes
(r1 da afinação + r2, r3), na mesma amostra.

| modelo | acerta r1 / r2 / r3 | cobertura | jaccard entre repetições | Q3 (manhã) | deriva? |
|---|---|---|---|---|---|
| 3.1-flash-lite | 0,34 / 0,34 / 0,34 | 0,75–0,76 | 0,93–0,99 | 0,34 | não |
| 3.5-flash | 0,58 / 0,57 / 0,56 | 0,97 | 0,45–0,51 | 0,57 | não |
| 3.5-flash-lite | **0,61 / 0,42 / 0,58** | 0,87–0,89 | 0,37–0,59 | 0,43 | não (dentro da faixa) |
| 2.5-flash-lite | 0,63 (piso antigo: 0,58–0,60) | 0,92 | 0,65–0,70 | 0,64 | não |

**Leitura.**
1. **Nenhum modelo derivou.** O Q3 da manhã cai na faixa r1–r3 de cada um, então os
   resultados anteriores, feitos antes da limpeza da base, valem.
2. **O ruído é propriedade do modelo, não da tarefa.**
   - O 3.1-flash-lite é quase determinístico (jaccard ~0,95).
   - O 3.5-flash tem agregado estável (±1pp) com pares instáveis (jaccard ~0,48): diz a
     mesma coisa com outras palavras.
   - O 3.5-flash-lite varia **±10pp no próprio agregado**.

   O piso de «~2pp / ~0,68» que usávamos era do 2.5-flash-lite e não serve para os outros.
   **Regra corrigida:** diferença é sinal quando sai da faixa r1–r3 DO MODELO.
3. **Releitura da afinação com o ruído de cada um:**
   - 3.1-flash-lite: o salto 0,34 → 0,70 é sinal, sem dúvida.
   - 3.5-flash: t0 (0,65) fica 7pp acima da faixa 0,56–0,58. É provável sinal, a validar.
   - 3.5-flash-lite: as diferenças de `acerta` entre prompts (0,39–0,63) estão quase todas
     dentro do ruído dele. O que é sinal é a **cobertura sem lista: 0,99 contra 0,87–0,89**.
4. **Ressalva retroativa:** as conclusões antigas sobre o 3.5-flash-lite valem para a
   direção, não para a diferença exata. «Maior precisão» (passo 10: 0,53–0,69) aqui fica
   em 0,43–0,52, ainda alta, mas a ±10pp. O artigo deve trazer o ruído por modelo junto
   de cada comparação.

**Validação na amostra independente** (`cen_validar.json`): Q4, 4 professores × 40 obras
com resumo, outros professores, 125 obras distintas. Autor = `acerta`, n = 32 (±8pp só
de amostragem). Núcleo = `acerta núcleo` contra os 3 fortes do `q4_resumo` (n = 125).

| modelo | padrão: autor / núcleo / cob | vencedor da afinação | 2º colocado | veredito |
|---|---|---|---|---|
| 2.5-flash-lite | 0,72 / 0,78 / 0,80 | top3: 0,81 / **0,95** / 1,00 | padrão+completar: **0,88 / 0,99** / 1,00 | **validado** |
| 3.1-flash-lite | 0,53 / 0,60 / 1,00 | central/nenhum: 0,81 / **0,84** / 1,00 | literal/nenhum: **0,84 / 0,94** / 1,00 | **validado** |
| 3.5-flash-lite | 0,69 / 0,56 / 0,95 | literal/nenhum: 0,84 / 0,68 / **0,74** (inel.) | central/nenhum: 0,63 / 0,82 / 1,00 | **inconclusivo → padrão** |
| 3.5-flash | 0,84 / 0,92 / 1,00 | t0: 0,78 / 0,94 / 1,00 | pensar:low: 0,56 / **0,73** / 1,00 | **não validado → padrão** |

**Leitura.**
1. **Os vencedores dos dois modelos estáveis se confirmam fora da amostra de afinação.**
   - 2.5-flash-lite: o núcleo vai de 0,78 a 0,95.
   - 3.1-flash-lite: o núcleo vai de 0,60 a 0,84; com o 2º colocado, 0,94.
   - Nos dois, o 2º colocado é ainda melhor na Q4. A diferença entre 1º e 2º é menor que o
     ruído conjunto das duas amostras; a direção («sair do padrão») é o que se valida.
2. **O complemento dirigido no 2.5-flash-lite tapa o buraco de cobertura:** 0,80 → 1,00,
   com núcleo 0,99. O padrão do modelo de produção deixou 20% das obras vazias nesta
   rodada, e a 2ª passagem as recupera. É candidato a mudança em produção, a confirmar
   em escala.
3. **3.5-flash-lite: nenhuma vantagem se repete de forma consistente.** O vencedor perde
   cobertura (0,74), e o 2º ganha no núcleo (+26pp) mas não no autor (−6pp). Com o ruído
   de ±10pp dele, a regra de inércia fixada antes manda ficar com o padrão. A Psicologia
   roda o padrão e o central/nenhum, para juntar evidência.
4. **3.5-flash: t0 não se repete.** E o **raciocínio baixo, que na Q3 parecia empate,
   perde 19pp no núcleo na Q4** (0,92 → 0,73). Economizar raciocínio custa qualidade; uma
   amostra só teria enganado.

**Configurações validadas para a escala:**

| modelo | configuração |
|---|---|
| 2.5-flash-lite | top3 / `emb30` |
| 3.1-flash-lite | central / `nenhum` |
| 3.5-flash-lite | padrão / `emb30` |
| 3.5-flash | padrão / `emb30` |

**Matriz completa (revisão de 24/10, 18h30): todos os modelos em todos os testes.** Entram
o 2.5-flash (que ficou fora da afinação) e os **Gemma 4** (`gemma-4-26b-a4b-it`,
`gemma-4-31b-it`), de pesos **abertos**, que a PUC poderia hospedar. São servidos pela
mesma API.

Três ajustes nos experimentos foram necessários:
1. `provedor_de` mandava todo modelo que não começa com «gemini» para o Ollama, sem chave.
   Agora o Gemma vai para a API.
2. O Gemma devolve o raciocínio em partes marcadas `thought`, antes da resposta, e o
   koa-framework lê só `parts[0]`, que é raciocínio. A interceptação agora deixa só as
   partes de resposta. A produção não muda: os Gemini não devolvem essas partes.
3. Nova tentativa com espera para 429/5xx, depois de um 500 intermitente no 31b. Nenhuma
   célula anterior teve esse erro, então as condições anteriores não mudam.

Smoke test (6 obras com resumo): 16 fatos e cobertura 0,83 nos dois, com conceitos
próximos dos Gemini. São **lentos**: 187 s (26b) e 100 s (31b), com raciocínio de 7,5k e
2,5k tokens para ~650 de saída.

Fase A (`matriz_a.sh`): afinação dos 3 novos nas MESMAS 13 variantes e amostra (39
células) e ruído r2/r3 de 2.5-flash-lite, 2.5-flash e Gemma (8 células). Fase B, depois
da escolha: validação na Q4 dos novos; Psicologia, votação, tese em pedaços e fim a fim
para os 7. O fim a fim do Gemma na CC inteira depende do tempo medido.

**Modelos locais (passo 19 liberado na revisão de 24/10).** Rodam no Ollama de uma
máquina local: Linux, GPU NVIDIA GeForce GTX 980 Ti com 6 GB de VRAM, 31 GB de RAM, Ollama
0.40 (atualizado da 0.13 durante os testes; o `gemma3:4b` exige versão nova). O servidor que
roda os experimentos não enxerga a rede local, então as chamadas chegam ao Ollama por um
túnel SSH reverso mais um repasse TCP no servidor (`repasse_ollama.py`), que expõe o túnel
à rede Docker do contêiner. O experimento aponta `OLLAMA_URL` para lá por variável de ambiente
(o koa-framework a lê a cada chamada), e a produção não muda.

- **Só GPU, regra da autora: modelo que não cabe trava a máquina.** O pré-voo
  (`ollama_preflight.sh`) acha o maior `num_ctx` (16k → 4k) em que o modelo carrega 100%
  na GPU, e o modelo que não cabe fica fora. Toda chamada leva `num_gpu=999` para falhar
  em vez de descer para a CPU.
- **Contexto:** o koa-framework não define `num_ctx`, e o padrão do Ollama cortaria em
  silêncio o prompt de um lote de 80 obras. O experimento usa o do pré-voo.
- **Modelos** (um por família e porte, para não demorar demais):
  - `qwen2.5:3b-instruct-q8_0`, o local padrão do próprio KOA (`OLLAMA_MODEL`);
  - `gemma3:4b`, Google, aberto;
  - `llama3.1:8b`, outra família, o maior candidato;
  - `qwen2.5:0.5b`, o piso.

  Reservas, só se algum falhar: `phi4-mini`, `llama3.2:3b`, `qwen2.5:7b`, `qwen3:8b`.
  O `gemma3:4b` exige um Ollama mais novo que o 0.13; atualizar depois dos testes em curso.
- **Pré-voo:** qwen2.5:0.5b e qwen2.5:3b cabem 100% na GPU com 16k (o 3b ocupa 4,5 GB).
- **Trava da GPU (24/10, ~19h10):** o qwen2.5:3b q8, 100% na GPU com 16k de contexto
  (4,5 de 6 GB), travou o driver depois de ~1 h de geração contínua, na célula 7 de 16.
  O `nvidia-smi` não responde, e reiniciar o serviço do Ollama não resolve; precisa
  reiniciar a máquina. As 6 células feitas estão salvas. Nada rodou na CPU. Mudanças:
  `num_ctx` 8k (margem de ~1,5 GB; os prompts da Q3 cabem) e tempo limite de 10 min por
  chamada (o koa chama o Ollama sem limite, e a fila ficou presa).
- **Causa real da trava: a máquina SUSPENDEU** às 18h58 (log do `systemd`:
  `nvidia-resume.service`), e o driver da NVIDIA não voltou da suspensão. O modelo não
  estourou a GPU. Depois do reboot:
  - suspensão desligada de vez: `systemctl mask` de sleep/suspend/hibernate/hybrid-sleep,
    `logind` ignorando ociosidade e tampa, GNOME com `sleep-inactive-*=nothing`;
  - Ollama atualizado de 0.13 para **0.40.11** (o `gemma3:4b` exige versão nova);
  - pré-voo refeito: qwen2.5 3b e 0.5b com 8k, 100% GPU (3b em 3,7 GB).

  As condições mudaram (versão do Ollama, contexto), então as 6 células feitas antes
  foram guardadas à parte (`/tmp/cen_local_v0_ollama013_ctx16k.json`) e **as 16 recomeçaram
  do zero** sob as condições novas.
- **qwen2.5:0.5b entra em repetição.** Com o padrão, uma chamada gerou por 10 min até o
  tempo limite (HTTP 500), e a célula cobriu **2%** das obras: o 0.5b está abaixo do piso
  útil para o KOA. Para não pagar 10 min por chamada, a saída do Ollama tem teto de 4.096
  tokens (`num_predict`); a resposta de 40 obras cabe com folga, e o 3b nunca chegou perto.
  A célula padrão do 0.5b foi refeita com o teto.
- **Pré-voo da fase B** (8k → 4k):
  - gemma3:4b: 100% GPU com 8k;
  - **gemma4:e4b** (o Gemma 4 pequeno, local): 100% GPU com 8k;
  - **llama3.1:8b**: com 8k dá **erro CUDA** (falta de memória; a trava de `num_gpu`
    funcionou e ele falhou em vez de ir para a CPU). Só cabe com 4k, pouco para o prompt
    de um lote (~2,8k) mais a resposta. Sai do estudo;
  - **llama3.2:3b** entra no lugar dele, como reserva da família Llama: 100% GPU com 8k.
- **Os dois qwen locais** (amostra Q3, autor `acerta`):
  - **qwen2.5:3b**: 0,27–0,35, o melhor com literal + lista. Fica bem abaixo dos baratos da
    API com prompt validado (0,61–0,70). **Nele a lista AJUDA**: sem lista, «central»
    desaba (2 conceitos distintos para 120 obras, a mesma resposta para tudo). É o
    contrário dos lite da API, outra prova de que o prompt certo é por modelo.
  - **qwen2.5:0.5b**: 0,00. Não inventa uid (conferido: todos existem). **Joga todos os
    conceitos na PRIMEIRA obra do lote**, muitos copiados da lista de candidatos, e deixa
    as outras vazias: cobertura 1–5% com 20–29 pares.
- **Afinação de FORMATO por modelo (revisão de 24/10, 21h).** O defeito de cada modelo pede
  correção própria, não só outra instrução. Três correções de formato, como modificadores:
  - `separado`: «dê a CADA trabalho os conceitos do SEU título/resumo; nunca ponha num
    trabalho conceitos de outro, nem repita a mesma lista». Contra o 0.5b, que joga tudo
    na 1ª obra, e o 3b sem lista, que repete;
  - `+idcurto`: as obras viram `t1, t2…` no prompt e são traduzidas de volta para o uid
    real. O uid de 16 caracteres é difícil de copiar, e até o 2.5-flash-lite errou um;
  - `+lote5`: 5 obras por chamada em vez de 80.

  As mesmas 4 células em **todo** modelo: `separado`, `padrao+idcurto`, `padrao+lote5` e
  `separado+idcurto+lote5`. São 7 da API (os Gemma com raciocínio mínimo; `formato_api.sh`)
  e 5 locais (`formato_local.sh`), 48 células. Smoke test (2.5-flash-lite, 10 obras):
  prompt com `t1…t5`, fatos de volta no uid real, 0 inventados, cobertura 1,00.
- **Erro de roteamento, corrigido (24/10, 21h50):** `provedor_de` mandava todo «gemma*» para a
  API do Gemini, inclusive os LOCAIS `gemma3:4b` e `gemma4:e4b`, que voltaram HTTP 404. As
  16 células deles saíram vazias em 1–3 s e foram **descartadas e refeitas** (`local_c.sh`).
  Regra corrigida: nome com «:» (etiqueta do Ollama) é local.
- **llama3.2:3b** (local, reserva no lugar do llama3.1:8b): autor `acerta` 0,31–0,58. O
  melhor é **literal / nenhum = 0,58**, perto dos baratos da API com prompt validado
  (0,61–0,70) e bem acima do qwen2.5:3b (0,35). O padrão oscila muito (0,31 / 0,38 / 0,47
  nas 3 repetições), e a cobertura alterna entre 0,70 e 0,97.
- **Gemma locais, primeira medida** (amostra Q3, autor `acerta`):
  - **gemma3:4b**: padrão 0,26 / 0,28 / 0,36; **central / nenhum = 0,58** (cobertura 0,96).
    As coberturas caem em ~1/3, ~2/3 e ~3/3 das obras: lotes INTEIROS de um professor se
    perdem sem erro registrado. A suspeita é JSON cortado pelo teto de 4.096 tokens de
    saída, num modelo verboso. O `lote5` da afinação de formato (respostas menores) decide.
  - **gemma4:e4b**: 11 de 24 chamadas voltaram com «success without usable text output».
    Ele raciocina, o raciocínio gasta o teto de saída, e a resposta fica VAZIA. Com
    `think:false` no Ollama (= `pensar:minimal`, como o Gemma 4 da API) ele responde direto.
    As 8 células foram refeitas sem raciocínio (`local_d.sh`); as antigas ficam em
    `/tmp/cen_local_gemma4_com_raciocinio.json`.
- **gemma4:e4b SEM raciocínio** (`think:false`): **0 respostas vazias**, e o modelo fica
  muito estável. Padrão 0,62 / 0,62 / 0,61 (r1–r3, cobertura 0,92–0,96); **top3 = 0,64**
  (cobertura 1,00). É o **melhor modelo local** e está no nível do 2.5-flash-lite de
  produção via API (0,63–0,67), rodando de graça numa GTX 980 Ti de 6 GB (2015). As
  instruções longas (central, literal) voltam a perder lotes inteiros (cobertura 0,37, o
  padrão de 1/3), o mesmo sintoma do gemma3:4b: suspeita de JSON cortado pelo teto de
  saída, a decidir pelo `lote5`.
- **Afinação de FORMATO nos locais** (`local_d.sh`; critério fixado; `escolha_local.json`):

  | modelo local | padrão | vencedor | acerta | ganho |
  |---|---|---|---|---|
  | **gemma3:4b** | 0,26–0,36 | **separado + idcurto + lote5** | **0,68** | **+35pp** |
  | **gemma4:e4b** (sem raciocínio) | 0,61–0,62 | padrão + idcurto | **0,65** | +3pp (ruído ~1pp) |
  | **llama3.2:3b** | 0,31–0,47 | padrão + lote5 | **0,60** | +13–29pp |
  | qwen2.5:3b | 0,27–0,29 | literal | 0,35 | teto de capacidade |
  | qwen2.5:0.5b | 0,00 | nenhum elegível | 0,07 (cobertura 0,17) | inutilizável |

  1. **O formato, não a instrução, resgata os modelos locais.** O gemma3:4b perdia lotes
     inteiros (JSON cortado pelo teto de saída num lote de 80): com `lote5` a cobertura vai
     de 0,34–0,68 para 0,91–1,00, e com as três correções o acerto vai a **0,68**, acima do
     2.5-flash-lite de produção (0,63–0,67).
  2. **Dois modelos abertos de 4B, numa GPU de 6 GB de 2015, chegam ao nível de produção**
     (gemma3:4b 0,68; gemma4:e4b 0,65). Para o artigo: com o formato calibrado por modelo, o
     KOA roda com modelo aberto pequeno em hardware modesto.
  3. **Há um piso de capacidade que nenhuma calibração vence**: qwen2.5:3b para em 0,35 e o
     0.5b em 0,07, mesmo com as três correções juntas.
- **Validação local na Q4** (`cen_validar_local.json`; 16k; autor n = 32, núcleo n = 125):

  | modelo local | padrão: autor / núcleo / cob | vencedor: autor / núcleo / cob | veredito |
  |---|---|---|---|
  | **gemma4:e4b** (sem raciocínio) | 0,88 / 0,94 / 1,00 | idcurto: **0,88 / 0,95 / 1,00** | validado (empata) |
  | **gemma3:4b** | 0,47 / 0,26 / 0,42 | separado+idcurto+lote5: **0,88 / 0,86 / 0,92** | **validado** |
  | **llama3.2:3b** | 0,00 / 0,19 / 0,30 | lote5: **0,81 / 0,68 / 0,91** | **validado** |
  | qwen2.5:3b | 0,00 / 0,00 / 0,57 | literal: 0,38 / 0,06 / 0,34 | sem salvação |

  1. **O gemma4:e4b local empata com os melhores da API na validação**: núcleo 0,95, contra
     0,95 do 2.5-flash-lite/top3 e 0,92 do 3.5-flash.
  2. **Com resumo, o lote de 40 obras quebra os modelos pequenos**: a cobertura do padrão
     cai a 0,30–0,42 (gemma3, llama3.2). Com o formato calibrado vai a 0,91–0,92. No gemma3:4b
     e no llama3.2:3b, o formato é a diferença entre não funcionar e funcionar.
- **Psicologia, locais** (`cen_psicologia_local.json`; autor `acerta`, 57 obras):

  | modelo local | padrão (cob) | calibrado (cob) | ganho |
  |---|---|---|---|
  | **gemma3:4b** | 0,35 (0,54) | **0,67** (0,98) | +32pp |
  | **gemma4:e4b** | 0,30 (0,61) | **0,61** (1,00) | +31pp |
  | **llama3.2:3b** | 0,05 (0,38) | **0,54** (0,96) | +49pp |
  | qwen2.5:3b | 0,00 (0,75) | 0,18 (0,71) | — |

  A calibração feita em CC **generaliza**. Fora da área de afinação, os locais calibrados
  chegam a 0,54–0,67, perto dos melhores da API (0,61–0,68); com o padrão ficam em 0–0,35.
  O ganho vem quase todo da cobertura: com o lote de 40 obras com resumo, os locais perdem
  metade das obras.
- **Contexto na validação local:** com resumo (Q4, Psicologia), o prompt de 40 obras chega a
  ~12k tokens, e com `num_ctx` 8k o Ollama corta o COMEÇO do prompt, que é a instrução, em
  silêncio. A validação local usa 16k (pré-voo: os 4 modelos cabem 100% na GPU com 16k).
  Na Q3 os prompts tinham no máximo ~2,9k tokens e cabiam em 8k; o tamanho do contexto em
  si não muda a resposta.
- **Fila local B** (`local_b.sh`): gemma3:4b, gemma4:e4b e llama3.2:3b × as mesmas 8 células.
- **Fila local** (`local_a.sh` → `cen_local.json`): as 6 variantes que mais discriminaram
  na afinação (padrão, central, top3, literal, central/nenhum, literal/nenhum) mais o
  ruído r2/r3, na amostra Q3. Roda em paralelo à fila Gemini, porque o recurso é outro (a
  GPU local, não a cota da API).

**Corte do Gemma (24/10, 20h30).** Via API, cada célula do gemma-4-26b leva **~55 min**
(3.304 s; 85k tokens de raciocínio para 9,6k de saída), contra 4–6 min do 2.5-flash. A
fase A completa levaria ~17 h. Os dois Gemma ficam nas **6 configurações que mais
discriminaram**, as mesmas dos locais: padrão, central, top3, literal, central/nenhum,
literal/nenhum. Ruído: r2 no 26b, r2/r3 no 31b (`matriz_a2.sh`). O 2.5-flash fez as 13.
**Raciocínio mínimo no Gemma (24/10, 20h45).** A API aceita `thinkingLevel: minimal` no
Gemma 4 (`low` não). Smoke test com 6 obras: 31b 133 s → **30 s**, 26b 187 s → **28 s**,
raciocínio 3,6k → 0 tokens, e a mesma saída (16 fatos, 15–16 conceitos, cobertura 0,83).
A fila do Gemma passou a: padrão com raciocínio NORMAL (comparação) + as 6 configurações
com raciocínio mínimo, e ruído r2/r3 com mínimo. Falta medir se o mínimo perde qualidade:
no 3.5-flash, baixar o raciocínio custou 19pp de núcleo na validação.

**Afinação dos modelos que entraram depois** (amostra Q3, autor `acerta`, critério fixado):

| modelo | padrão | vencedor | acerta do vencedor | observação |
|---|---|---|---|---|
| 2.5-flash | 0,39 (cob 0,73, inel.) | **central / emb30** | **0,66** | fala muito mas deixa obras vazias com o padrão; o «central» conserta (+27pp) |
| gemma-4-26b | 0,59 (normal) / 0,58 (mínimo) | **central / nenhum, raciocínio mínimo** | 0,63 | raciocínio mínimo **não perde** (−1pp) e é 5–13× mais rápido |
| gemma-4-31b | **0,64** (normal) / 0,60 (mínimo) | **padrão, raciocínio normal** | 0,64 | quase não depende do prompt (0,58–0,64), como um modelo forte |

Os dois Gemma abertos, via API, ficam no nível do modelo de produção (0,63–0,67).

**Ruído de todos os modelos da API** (padrão/`emb30`, r1–r3, amostra Q3):

| modelo | acerta r1 / r2 / r3 | jaccard entre repetições |
|---|---|---|
| 2.5-flash-lite | 0,63 / 0,64 / 0,63 | 0,60–0,86 |
| 3.1-flash-lite | 0,34 / 0,34 / 0,34 | 0,93–0,99 |
| gemma-4-26b (mínimo) | 0,58 / 0,57 / 0,59 | 0,72–0,84 |
| gemma-4-31b (mínimo) | 0,60 / 0,58 / 0,59 | 0,89–0,93 |
| 3.5-flash | 0,58 / 0,57 / 0,56 | 0,45–0,51 |
| **2.5-flash** | **0,39 / 0,59 / 0,56** | 0,36–0,38 |
| 3.5-flash-lite | 0,61 / 0,42 / 0,58 | 0,37–0,59 |

Releituras:
- **2.5-flash:** o 0,39 do padrão foi uma rodada ruim (cobertura 0,73), não o nível dele. O
  «central» (0,66) fica 7pp acima da melhor repetição do padrão (0,59), provável sinal, a
  validar.
- **Gemma com raciocínio mínimo é quase determinístico.** O 31b com raciocínio normal (0,64)
  fica ~4pp acima da faixa do mínimo (0,58–0,60): o raciocínio talvez ajude o 31b, no
  limite. No 26b não ajudou.

Validação na Q4 e Psicologia para os três: `validar2.sh`, depois da afinação de formato.

**Afinação de FORMATO nos modelos da API** (Q3, autor `acerta`; mesmas 4 células em todos):

| modelo | separado | padrão + idcurto | padrão + lote5 | as 3 juntas | vencedor final (critério) |
|---|---|---|---|---|---|
| 2.5-flash-lite | 0,62 | 0,61 | 0,63 | **0,68** | top3 0,67 (empate ≤ 2pp; desempate por custo) |
| 2.5-flash | 0,63 | 0,61 | **0,67** | 0,67 | **padrão + lote5** |
| 3.1-flash-lite | 0,44 | 0,34 | 0,50 | 0,53 | central / nenhum 0,70 (o formato não superou) |
| 3.5-flash-lite | 0,57 | 0,41 | 0,44 | 0,49 | literal / nenhum 0,63 |
| 3.5-flash | 0,60 | 0,61 | **0,66** | 0,64 | **padrão + lote5** (+8pp; ruído ±1pp) |
| gemma-4-26b (mín.) | 0,62 | 0,57 | 0,62 | **0,67** | **separado + idcurto + lote5** |
| gemma-4-31b (mín.) | 0,62 | 0,57 | 0,60 | 0,64 | padrão normal 0,64 (inércia) |

Leitura:
1. **Menos obras por chamada ajuda até o modelo mais forte**: 3.5-flash +8pp só com `lote5`,
   fora do ruído dele. A sobrecarga de contexto não é exclusiva dos fracos.
2. **Os que mais ganham com o formato são os que se perdem no lote**: o Gemma 26b (+5pp, as
   3 juntas) e os Gemma locais (+35pp no gemma3:4b).
3. **`idcurto` sozinho não ajuda nenhum modelo da API** e piora alguns (3.1-flash-lite
   0,34; 3.5-flash-lite 0,41). O erro de copiar uid é raro nos modelos da API; o ganho
   dele aparece combinado com o lote pequeno.
4. **Nos lite 3.x, tirar a lista vence qualquer correção de formato** (0,70 e 0,63, contra
   0,53 e 0,57). O defeito deles é o apego ao contexto, não o formato.

**Validação na Q4 dos que entraram depois** (`validar2.sh`; autor n = 32 / núcleo n = 125):

| modelo | padrão: autor / núcleo / cob | vencedor: autor / núcleo / cob | veredito |
|---|---|---|---|
| 2.5-flash | 0,34 / 0,78 / 0,78 | central: **0,88 / 0,93 / 0,98** | **validado** (+54pp autor) |
| gemma-4-26b (mín.) | 0,88 / 0,90 / 0,99 | central/nenhum: **0,91 / 0,92 / 1,00** | validado (ganho pequeno) |
| gemma-4-31b normal | **0,91 / 0,91 / 0,99** | — | fica o padrão normal |
| gemma-4-31b mínimo | 0,69 / 0,77 / 0,95 | central: 0,81 / 0,90 / 0,98 | **o raciocínio mínimo custa ao 31b** |

**O raciocínio mínimo não custa nada ao Gemma 26b, mas custa 14–22pp ao 31b na validação**
(na Q3 a diferença ficou no limite, ~4pp; com resumo ela aparece). É o padrão do 3.5-flash,
que perdeu 19pp. A configuração certa muda até entre dois modelos da mesma família, e só a
validação em outra amostra mostrou isso.

Vencedores que mudaram (3.5-flash, 2.5-flash, Gemma 26b, e o empate do 2.5-flash-lite):
validação na Q4 e Psicologia em `validar3.sh`.

**Validação dos vencedores de formato na Q4** (`validar3.sh`; autor n = 32 / núcleo n = 125):

| modelo | padrão: autor / núcleo | calibrado: autor / núcleo |
|---|---|---|
| 3.5-flash | 0,84 / 0,92 | lote5: **0,88 / 0,94** |
| 2.5-flash | 0,34 / 0,78 | lote5: **0,88 / 0,93** (central: 0,88 / 0,93) |
| 2.5-flash-lite | 0,72 / 0,78 | 3 correções: **0,88 / 0,96**; top3: 0,81 / 0,95 |
| gemma-4-26b (mín.) | 0,88 / 0,90 | 3 correções: 0,88 / 0,91; central/nenhum: 0,91 / 0,92 |
| 3.1-flash-lite | 0,53 / 0,60 | central/nenhum: 0,81 / 0,84; literal/nenhum: 0,84 / 0,94 |
| 3.5-flash-lite | 0,69 / 0,56 | central/nenhum: 0,63 / 0,82; literal/nenhum: 0,84 / 0,68 (cob 0,74) |
| gemma-4-31b (normal) | 0,91 / 0,91 | — |

**Leitura: calibrados, os modelos da API convergem.** Na amostra independente, toda
configuração calibrada fica em 0,81–0,91 contra o autor e 0,91–0,96 no núcleo, salvo o
3.5-flash-lite, instável. As diferenças ENTRE calibrações estão dentro do ruído (±9pp com
n = 32). A diferença grande é entre padrão e calibrado: até +54pp (2.5-flash) e +28pp
(3.1-flash-lite). Para o artigo: escolhida a configuração de cada modelo, a escolha do
modelo pesa pouco na qualidade da extração, e passa a pesar o custo (passo 16).

**Psicologia dos vencedores de formato** (autor `acerta`, 57 obras): 3.5-flash/lote5 **0,70**;
2.5-flash-lite/3 correções **0,70** (top3: 0,61); 2.5-flash/lote5 0,67; gemma-26b/3 correções
0,67; 3.1-flash-lite/central-nenhum 0,63; 3.5-flash-lite/literal-nenhum 0,60. A mesma
convergência da Q4.

**Recomendação para o modelo de produção (2.5-flash-lite):** as 3 correções juntas
(`separado + idcurto + lote5`) ficaram ACIMA do top3 nas duas validações (Q4 +6pp autor;
Psicologia +9pp). Na afinação o top3 só ganhou por desempate de custo (diferença ≤ 2pp).
A mudança em produção é decisão da autora; o custo extra é o de mais chamadas (lote de 5).

**Fim a fim com Gemma** (CC inteira, 134 chamadas) fica de fora: levaria dias. Fica como
limitação: a latência do raciocínio do Gemma via API inviabiliza a extração em lote
nessa escala.

Fila de escala antiga (`escala.sh`, iniciada às 18h05; encerrada depois da Psicologia, que
é reaproveitada, porque a fase B a substitui com os 7 modelos): Psicologia (passo 18) → votação (passo 15)
→ tese em pedaços (F5) → fim a fim (passo 11). No fim a fim, cada KB é construída, testada
pela bateria e só então tem os crescidos apagados, para uma não enxergar a outra.

### Passo 18 — outra área: Psicologia (prompt padrão × validado)

`cen_psicologia.json` tem 5 professores de Psicologia × 40 obras (200 envios), 57 obras com
gabarito do autor (`gabarito_psicologia.json`, construído do Lattes como o de CC). As
configurações são as validadas em CC (passo 17). O 2.5-flash, os Gemma e os locais entram
pela matriz.

| modelo | prompt / vocab | cob | c/obra | controlados / conceitos | autor rec / prec / **acerta** |
|---|---|---|---|---|---|
| 2.5-flash-lite | padrão / emb30 | 0,92 | 2,50 | 46 / 324 | 0,17 / 0,25 / **0,37** |
| 2.5-flash-lite | **top3 / emb30** | 0,98 | 2,34 | 44 / 292 | 0,29 / 0,36 / **0,61** |
| 3.1-flash-lite | padrão / emb30 | 0,97 | 1,18 | 17 / 74 | 0,02 / 0,05 / **0,05** |
| 3.1-flash-lite | **central / nenhum** | 0,99 | 2,02 | 30 / 231 | 0,29 / 0,37 / **0,63** |
| 3.5-flash-lite | padrão / emb30 | 0,96 | 1,42 | 25 / 124 | 0,10 / 0,18 / **0,21** |
| 3.5-flash-lite | **central / nenhum** | 1,00 | 2,29 | 34 / 266 | 0,30 / 0,36 / **0,67** |
| 3.5-flash | padrão / emb30 | 1,00 | 2,08 | 33 / 234 | 0,31 / 0,42 / **0,68** |

**Leitura.**
1. **O ajuste de prompt feito em CC generaliza, e o ganho fora de CC é muito maior**: +24pp
   (2.5-flash-lite), **+58pp** (3.1-flash-lite) e +46pp (3.5-flash-lite). Em CC os ganhos
   eram de +4 a +37pp.
2. **Com o prompt padrão, os modelos fracos quase não acertam em Psicologia.** O
   3.1-flash-lite acerta **5%** das obras, com precisão 0,05. A lista de candidatos
   (`emb30`) sai de um vocabulário controlado de Computação (CSO): só 10–15% dos conceitos
   extraídos estão nele. O modelo fraco se prende a essa lista inadequada, e o forte não.
   Sem lista («central / nenhum»), os fracos extraem do texto e acertam.
3. **O 3.5-flash-lite sai do «inconclusivo»** (passo 17): fora de CC, central/nenhum ganha
   +46pp, muito além do ruído próprio dele (±10pp). Recomendação para ele: central /
   nenhum, a mesma configuração do 3.1-flash-lite.
4. **Com o prompt certo, os três baratos chegam ao forte**: 0,61–0,67 contra 0,68 do
   3.5-flash com o padrão. Em área fora do vocabulário controlado, a configuração de
   prompt importa mais que o modelo.
**Psicologia, modelos que entraram depois** (autor `acerta`, 57 obras):

| modelo | padrão | vencedor da CC |
|---|---|---|
| 2.5-flash | **0,63** | central 0,61 |
| gemma-4-26b (mín.) | 0,63 | central/nenhum **0,67** |
| gemma-4-31b | 0,65 (normal) / 0,65 (mín.) | — |

Os três ficam em 0,61–0,67 com qualquer prompt, a faixa do 3.5-flash (0,68): a lista de
Computação no prompt NÃO os confunde. Confirma que **os fortes ignoram a lista
inadequada e os lite 3.x não** (0,05–0,21 com o padrão). A calibração de prompt muda muito
os fracos e quase nada os fortes.

**Hipótese da revisão (24/10, 19h): «os modelos menores vão melhor quando não precisam
inventar, só usar termos fixos da ontologia»?** Os dados até aqui apontam o contrário.
Em CC, «fechado» (só termos da lista) foi o PIOR caso em todos os modelos, e pior nos
menores: 3.5-flash-lite 0,15, 3.1-flash-lite 0,22, contra 0,61–0,70 extraindo livre. O
recall cai para 0,06–0,09, e a precisão não sobe (~0,41).

Mas o teste tinha um viés: com `emb30` só ~20 candidatos vão no prompt, e se o termo
certo não está entre eles o modelo é obrigado a devolver vazio. Isso não separa «não sabe
usar termo fixo» de «o termo não estava na lista». Teste justo na fila (`fechado.sh`,
depois da matriz A):
- fechado com **100 e 300 candidatos** em CC, onde a ontologia é rica;
- fechado e aberto na **Psicologia**, para completar os dois casos lá. Ali se espera que
  o fechado vá mal, porque a ontologia é de Computação, e isso mede o efeito de uma
  ontologia que não cobre a área.

**Resultado do teste justo em CC** (fechado com 30 / 100 / 300 candidatos; autor `acerta`):

| modelo | fechado 30 | fechado 100 | fechado 300 | melhor livre | precisão fechado 300 | cobertura fechado 300 |
|---|---|---|---|---|---|---|
| 2.5-flash-lite | 0,48 | 0,41 | 0,58 | **0,67** | 0,39 | 0,92 |
| 3.1-flash-lite | 0,22 | 0,29 | 0,43 | **0,70** | 0,46 | 0,83 |
| 3.5-flash-lite | 0,15 | 0,20 | 0,28 | **0,63** | **0,60** | 0,46 |
| 3.5-flash | 0,18 | 0,28 | 0,48 | **0,65** | 0,43 | 0,79 |

Leitura:
1. **Parte da derrota do fechado era a lista curta.** Com 300 candidatos ele melhora muito
   (3.1-flash-lite 0,22 → 0,43; 3.5-flash 0,18 → 0,48): o termo certo muitas vezes não
   estava entre os 30.
2. **Mesmo com a lista grande, «só termos fixos» fica abaixo de «extrair livre e mapear
   depois» em TODOS os modelos** (−9 a −35pp), e mais nos menores. Em CC, onde a ontologia
   é rica, a hipótese é rejeitada.
3. **Mas há um ganho real: precisão.** Presos à lista, os pequenos quase não erram o que
   dizem. O 3.5-flash-lite com 300 candidatos tem **precisão 0,60, a mais alta do estudo**,
   mas acha pouco (recall 0,11, cobertura 0,46). O fechado troca cobertura por exatidão;
   serve se o uso pedir «poucos conceitos, mas certos», não para a busca, que precisa
   achar a obra.

**Psicologia: fechado × aberto × sem lista** (autor `acerta`, 57 obras com gabarito):

| modelo | fechado (só lista) | aberto (ignore a lista, com ela no prompt) | sem lista (central) | padrão |
|---|---|---|---|---|
| 2.5-flash-lite | **0,00** (15 conceitos) | **0,68** | — | 0,37 |
| 3.1-flash-lite | **0,00** (12) | 0,21 | **0,63** | 0,05 |
| 3.5-flash-lite | **0,00** (9) | 0,18 | **0,67** | 0,21 |
| 3.5-flash | **0,00** (8) | **0,68** | — | 0,68 |

1. **«Só termos fixos» zera em todos os modelos quando a ontologia não cobre a área.** A
   lista de Psicologia vem de uma ontologia de Computação: 8–15 conceitos para 200 obras,
   nenhum que o autor usaria. A hipótese «termos fixos são melhores» pressupõe uma
   ontologia que cubra a área; em CC, que é coberta, o fechado ainda perdeu.
2. **Os fortes conseguem IGNORAR a lista quando mandados; os fracos não.** Com «ignore a
   lista» e a lista no prompt, 2.5-flash-lite e 3.5-flash chegam a 0,68. Os lite 3.x ficam
   em 0,18–0,21, e só **tirar** a lista resolve (0,63–0,67). Para o modelo fraco, o que
   está no contexto vence a instrução. Implicação de projeto: com modelo fraco não se
   manda «material de apoio» que ele não deve usar; o que não deve influenciar não entra
   no prompt.

5. Consequência para o QuemPUC: em áreas sem ontologia rica, **mandar a lista de
   candidatos atrapalha** os modelos baratos. É um argumento para «extrair livre e mapear
   depois» (passo 13) como padrão fora de CC.

### Passo 11 — fim a fim: KB de CC inteira reextraída + bateria de busca

Cada KB é a de produção com os fatos de produção das 7.276 obras de CC reextraídos
(`kb_variante.py`). A bateria tem 34 perguntas, com o 3.5-flash em todas as etapas da busca,
sem juiz. Concordância com a busca na KB de produção (`e2e_*.json`, `comparar_buscas.py`).
Os crescidos de cada KB ficam no grafo só durante a bateria dela e depois são apagados.

| KB | fatos | cobertura | intenção | conceitos ancorados | top-3 de pessoas | sem resposta |
|---|---|---|---|---|---|---|
| produção × produção (ruído da busca) | — | — | 0,94 | 0,91 | 0,90 | 6 / 8 |
| **controle**: 2.5-flash-lite, padrão | 16.951 | 0,89 | 0,97 | **0,70** | **0,80** | 7 |
| 2.5-flash-lite, **top3** | 17.328 | 0,95 | **1,00** | **0,80** | **0,86** | 6 |
| 3.1-flash-lite, **central / nenhum** | 15.320 | **0,99** | 0,94 | **0,75** | 0,76 | 6 |
| **gemma4:e4b local**, padrão + idcurto, sem raciocínio | 12.349 | 0,81 | 0,94 | **0,77** | 0,79 | 8 (+1 erro) |

**Leitura.**
1. **Só reconstruir a KB já muda a busca:** com o mesmo modelo e prompt de produção, os
   conceitos ancorados ficam em 0,70 (top-3: 0,80). Esse é o piso de ruído do fim a fim, mais
   largo que o da busca repetida (0,91); as variantes se leem contra ele.
2. **O modelo mais fraco, calibrado, fica dentro desse piso.** A KB do 3.1-flash-lite dá 0,75
   em conceitos (acima do controle) e 0,76 em top-3 (−4pp, no limite), com a maior
   cobertura de obras (0,99). Para a busca, trocar o extrator pelo modelo mais fraco
   calibrado equivale a reconstruir a KB com o de produção.
3. **O top3 é a reconstrução mais estável**: é a mais próxima da produção (0,80 / 0,86) e a
   que melhor cobre as obras entre as do 2.5-flash-lite (0,95 contra 0,89).
4. Concordância não é acerto: a bateria mede estabilidade da resposta. Nenhuma variante
   aumentou as perguntas sem resposta (6–7, como a produção).
5. Incidente: dois restarts do contêiner do app às 09h43 e 09h47 de 25/10 (outra sessão de
   trabalho, não o experimento) mataram as KBs em construção. Elas foram refeitas do zero.
   Na mesma ocasião apareceu um defeito: o `--apagar` exigia `--modelo` e falhava calado.
   Os crescidos do controle ficaram no grafo durante a construção do top3, mas o
   isolamento por etiqueta impediu que fossem usados. O defeito foi corrigido e o grafo
   limpo.

**Fim a fim com o gemma4:e4b local** (`e2e_local.sh`; padrão + idcurto, sem raciocínio,
contexto 16k, 100% na GPU local de 6 GB). A KB levou 200 min (134 chamadas, 454 mil
tokens de entrada e 417 mil de saída, custo de API zero) e cobriu 0,81 das obras, a menor das
KBs (o modelo devolve lista vazia para mais obras, sem inventar uids). Na busca, mesmo assim,
fica **dentro do piso**: 0,77 em conceitos ancorados (acima do controle, 0,70) e 0,79 em top-3
(−1pp do controle). Duas perguntas a mais ficaram sem resposta (8, como a 2ª rodada da
produção contra ela mesma) e uma deu erro na etapa de tradução (JSON cortado), um defeito da
busca, não da KB. Os 587 conceitos crescidos dessa KB foram apagados ao fim. Leitura: um
modelo aberto de 4B rodando numa GPU doméstica gera uma KB que, para a busca, vale tanto
quanto reconstruir com o modelo de produção; o custo é cobertura menor (0,81 contra 0,89) e
tempo (≈3h20 contra 68–98 min das KBs da API).

### Passo 15 — votação: o barato ×3 contra o forte ×1

`cen_votacao.json` traz r2 e r3 das configurações vencedoras (r1 está em `cen_afinar.json`);
`votacao_agregada.json` traz o voto e a união. Amostra Q3, autor `acerta` (98 obras). Voto
2 de 3 = par (obra, conceito normalizado) presente em ≥ 2 das 3 rodadas; união = presente
em qualquer uma.

| modelo (configuração) | rodadas isoladas | voto 2 de 3 | união das 3 | precisão: isolada / voto / união |
|---|---|---|---|---|
| 3.1-flash-lite (central/nenhum) | 0,70 / 0,70 / 0,69 | 0,69 | **0,74** | 0,41 / 0,42 / 0,38 |
| 3.5-flash-lite (literal/nenhum) | 0,63 / 0,57 / 0,57 | 0,59 | 0,64 | 0,35 / 0,37 / 0,32 |
| 2.5-flash-lite (top3) | 0,67 / 0,65 / 0,62 | 0,64 | **0,74** | 0,34–0,40 / 0,39 / 0,32 |
| *forte ×1: 3.5-flash* | *0,56–0,58 (padrão); 0,66 (lote5)* | | | |

**Leitura.**
1. **O voto 2 de 3 não ajuda o acerto.** Ele fica igual a uma rodada isolada, com precisão um
   pouco maior. O modelo não erra ao acaso entre rodadas; votar quase não filtra.
2. **A união das 3 ajuda: +4 a +8pp.** Cada rodada acha conceitos certos diferentes. A
   precisão cai pouco.
3. **Três rodadas de um modelo barato superam uma do forte, por bem menos**: a união do
   2.5-flash-lite (0,74) supera o 3.5-flash (0,58–0,66), a ~US$ 0,15 contra ~US$ 1,9 por
   mil obras (cerca de 13×; passo 16). Para a busca, que precisa achar a obra, a união vale
   o custo.

### Passo 16 — custo em US$ (tokens REAIS cobrados × preço)

Tokens de `usageMetadata` (entrada, saída e raciocínio; raciocínio é cobrado como saída)
× preço por 1M tokens (Anexo E). O preço do 3.5-flash (US$ 1,50 / 9,00) é de fonte
secundária e precisa ser conferido. Custo por **mil obras**, na afinação (Q3, quase só
título) e na validação (Q4, só obras com resumo), com o `acerta` do autor da mesma célula.

| modelo / configuração | US$/1k obras Q3 | acerta Q3 | US$/1k obras Q4 | acerta Q4 |
|---|---|---|---|---|
| 2.5-flash-lite / padrão | 0,052 | 0,63 | 0,087 | 0,72 |
| **2.5-flash-lite / top3** (validado) | **0,050** | **0,67** | **0,076** | **0,81** |
| 2.5-flash-lite / padrão + completar | 0,055 | 0,67 | 0,101 | 0,88 |
| 3.1-flash-lite / padrão | 0,078 | 0,34 | 0,146 | 0,53 |
| **3.1-flash-lite / central, nenhum** (validado) | 0,139 | **0,70** | 0,217 | 0,81 |
| 3.5-flash-lite / padrão | 0,171 | 0,61 | 0,218 | 0,69 |
| 3.5-flash-lite / central, nenhum | 0,286 | 0,61 | 0,319 | 0,63 |
| 3.5-flash / padrão | 1,918 | 0,58 | 2,937 | 0,84 |
| 3.5-flash / padrão + pensar:low | 0,773 | 0,56 | 1,278 | 0,56 |

CC inteira (7.276 obras, lote 80): 2.5-flash-lite/padrão **US$ 0,38**; 3.1-flash-lite/central
US$ 0,83; 3.5-flash-lite/central US$ 1,39.

**Leitura.**
1. **«Mais fraco» não é «mais barato» na família Gemini.** O modelo de produção, o
   2.5-flash-lite, é o mais barato **e** o de maior acerta com o prompt validado (top3):
   US$ 0,05–0,08 por mil obras. Os lite 3.x custam 1,5–3× mais, porque o preço da saída
   é 4–6× maior.
2. **Com o prompt certo, o 3.1-flash-lite iguala a qualidade** (acerta 0,70 / 0,81 contra
   0,67 / 0,81), mas a **2,8×** o custo. O prompt que o salva («central», sem lista) o faz
   falar mais: a saída sobe de 4,5k para 9k tokens, e o custo dobra junto.
3. **O raciocínio é a maior parte do custo do 3.5-flash**: 13,8k de raciocínio para 8,9k de
   saída. Ele fica a **38×** o custo do 2.5-flash-lite. Cortar o raciocínio reduz o custo
   a 40%, mas perde 19pp no núcleo na Q4 (passo 17).
4. **O complemento dirigido custa pouco**: +6% (Q3) a +33% (Q4) no 2.5-flash-lite, e é ele
   que tapa os buracos de cobertura.
5. **Texto com resumo custa ~1,5×** o de título só, mesma ordem para todos os modelos.
6. Ordem de grandeza: com o 2.5-flash-lite/top3, cada **10 mil obras custam ~US$ 0,5–0,8**
   (a CC inteira, 7.276 obras, custou US$ 0,38 com o padrão). O custo de LLM da extração é irrelevante perto
   do de manter o sistema; o argumento de custo do artigo vale para o tempo e para a
   busca (chamada por pergunta), não para a extração em lote.

### Passo 12 — cascata (FrugalGPT): o barato extrai, o caso difícil sobe

**Achado de preço que muda o desenho** (tabela oficial da API, out/2026, US$ por milhão
de tokens entrada/saída): 2.5-flash-lite **0,10/0,40**; 3.1-flash-lite 0,25/1,50;
3.5-flash-lite 0,30/2,50; 2.5-flash 0,30/2,50; 3.5-flash ~1,50/9,00 (fonte secundária;
a página oficial não o lista). **O modelo de produção é o mais barato da escada** — os
*lite* novos são mais fracos E 2,5–6× mais caros. «Modelo mais fraco» ≠ «mais barato»;
uma cascata que comece num 3.x-lite não faz sentido. A cascata útil é 2.5-flash-lite → forte.

Sem chamada nova (`scripts/experimentos/cascata.py`): na amostra do Q3 (114 obras, 98 com
gabarito dos autores), as obras em que o 2.5-flash-lite devolveu ≤ k conceitos recebem
os conceitos do modelo forte nas mesmas obras.

| cascata | obras que sobem | rec autor | prec autor | acerta autor |
|---|---|---|---|---|
| só 2.5-flash-lite (referência) | 0% | 0,315 | 0,384 | 0,643 |
| → 2.5-flash, k=0 (vazias) | 8% | 0,322 | 0,384 | 0,663 |
| → 2.5-flash, k=1 | 10% | 0,326 | 0,387 | 0,673 |
| → 2.5-flash, k=2 | 60% | 0,330 | 0,399 | 0,684 |
| → 3.5-flash, k=1 | 10% | 0,326 | 0,377 | 0,673 |
| 3.5-flash-lite → 2.5-flash-lite, k=1 | 68% | 0,315 | 0,402 | 0,673 |

**Leitura.** A cascata ganha +2–3pp em «acerta» subindo 8–10% das obras — no limite do
piso de ruído (~2pp). As obras em que o barato fica vazio são, em geral, difíceis para
todos (títulos vagos, sem resumo): o forte acerta pouco mais nelas. Subir 60% das obras
dá +4pp — sinal pequeno por um custo ~4× maior. Conclusão: **o 2.5-flash-lite sozinho já
está perto do teto que o forte alcança nesta tarefa**; o retorno de qualidade está em dar
mais texto às obras (resumo), não em modelo melhor. A cascata do FrugalGPT compensa
quando há distância de qualidade entre os degraus — aqui, na extração, quase não há.

### Passo 13 — recortar antes (embedding no prompt) × mapear depois (DNB)

Não precisou de rodada nova: o extrator já mapeia DEPOIS todo conceito ao vocabulário
(`resolve_or_grow` por embedding; o que não casa vira conceito crescido). Logo:
`nenhum` = gerar livre + mapear depois (a estratégia do DNB na SemEval-2025);
`embN` = recortar antes + mapear depois; `controlada` = a lista toda antes.
Juntando Q3 (98 obras com gabarito, quase só título), F2 (125 obras com resumo, núcleo
+ 32 com gabarito) e passo 10:

| modelo | melhor estratégia | evidência |
|---|---|---|
| 2.5-flash-lite | **empate** nenhum ≈ emb10–30; lista toda piora a precisão | núcleo 0,98–1,00 nas três; rec autor 0,48–0,50; prec 0,40–0,47 × 0,27 com a lista toda |
| 3.5-flash | **empate** nenhum ≈ emb30 | núcleo 0,96 × 0,94; rec autor 0,45 × 0,47 |
| 3.5-flash-lite | **mapear depois** (nenhum) ou recorte mínimo (emb10) | núcleo 0,72–0,74 × 0,49 (emb30); acerta autor (Q3) 0,59 × 0,43 |
| 3.1-flash-lite | **mapear depois** (nenhum) | acerta autor (Q3) 0,57 × 0,34; controlados 59 × 16 |

**Leitura.** Recortar a ontologia antes **não melhora a qualidade de nenhum modelo** e
**piora a dos fracos**; o ganho do recorte é só de contexto (que, com ~10k tokens, já
é pequeno). Para o modelo fraco, a ordem certa é a do DNB: deixar o LLM dizer do que
a obra trata com as próprias palavras e mapear ao vocabulário depois, por embedding —
um passo barato e determinístico (o lado simbólico de novo absorvendo trabalho do LLM).

### Passo 14 — baseline sem LLM: CSO Classifier

`scripts/experimentos/baseline_cso.py` (cso-classifier 4.0.1, Salatino et al. 2019;
módulos sintático+semântico, sem enriquecimento por ancestrais), num ambiente à parte,
nas mesmas obras. Custo: zero chamadas de API, ~2 min para 468 obras numa CPU ARM.

Contra o gabarito dos autores (limiar 0,75; 0,70 entre parênteses):

| amostra | sistema | c/obra | rec | prec | acerta |
|---|---|---|---|---|---|
| Q3, 98 obras (quase só título) | CSO Classifier | 2,34 | 0,17 (0,21) | 0,31 (0,41) | 0,40 (0,44) |
| | 2.5-flash-lite emb30 | 2,23 | **0,32** (0,41) | **0,38** (0,48) | **0,64** (0,74) |
| | 3.5-flash-lite emb30 | 1,01 | 0,19 (0,27) | 0,53 (0,68) | 0,43 (0,53) |
| | 3.1-flash-lite emb30 | 0,90 | 0,13 (0,20) | 0,41 (0,52) | 0,34 (0,43) |
| ruído, 153 obras | CSO Classifier | 2,61 | 0,16 (0,22) | 0,27 (0,38) | 0,38 (0,47) |
| | 2.5-flash-lite (3 exec.) | 2,30 | **0,27** (0,36) | **0,35** (0,45) | **0,59** (0,69) |
| Q4, 32 obras com resumo | CSO Classifier | **7,91** | 0,39 (0,50) | 0,27 (0,40) | 0,78 (0,88) |
| | 2.5-flash-lite | 3,72 | **0,52** (0,63) | **0,45** (0,55) | **0,94** (1,00) |
| | 3.5-flash-lite | 2,00 | 0,34 (0,39) | 0,59 (0,73) | 0,81 (0,88) |

Contra o núcleo dos modelos fortes (Q4, 125 obras): CSO Classifier acerta o núcleo em
0,67 das obras (3.5-flash-lite 0,65; 3.1-flash-lite 0,45; fortes ≥0,98) — mas o
casamento ali é por rótulo normalizado e o CSO usa rótulos canônicos, o que o
desfavorece; o gabarito dos autores (por embedding) é a comparação justa.

**Leitura.**
1. **O LLM barato de produção supera o baseline sem LLM com folga**: ~2× o recall
   contra o autor só com título (0,32 × 0,17) e +16pp em «acerta» com resumo, com
   precisão maior. O LLM se paga.
2. **Os lite 3.x com o prompt padrão empatam com o CSO Classifier** (recall 0,13–0,19 ×
   0,17; «acerta» 0,34–0,43 × 0,40) — com eles, o LLM não acrescenta nada sobre um
   classificador gratuito. Só com prompt ajustado/sem recorte (Q6, passo 10) passam dele.
3. Com resumo, o CSO Classifier dispara muitos conceitos (7,9 por obra) — recall sobe,
   precisão cai; é o perfil oposto ao dos lite (poucos e precisos).

### Q6 — extrair menos é extrair pior? Ideia central e prompt

Pergunta levantada na revisão: um modelo que extrai MENOS pode ainda pegar a ideia
central da obra. Medida sem juiz (`scripts/experimentos/centralidade.py`): o
**núcleo** de uma obra = conceitos que ≥2 dos 3 modelos fortes (2.5-flash-lite,
2.5-flash, 3.5-flash; prompt padrão) extraíram. `acerta` = obras em que o modelo
pegou ≥1 conceito do núcleo; `recall` = fração do núcleo extraída; `confirm` =
fração dos conceitos do modelo que algum forte também extraiu. Mesmas 130 obras
com resumo do Q4. Rótulos normalizados (caixa, acento, plural, separador).

Variante de prompt `central`: troca «para títulos vagos, extraia POUCO» por «o
PRIMEIRO item é o conceito CENTRAL; toda obra tem um; depois até 4 secundários,
nunca invente» (`modelos_extracao.py --prompt central`).

| modelo / prompt | c/obra | acerta núcleo | recall núcleo | confirm | controlados |
|---|---|---|---|---|---|
| 2.5-flash-lite / padrão | 4,26 | 0,99* | 0,86* | 1,00* | 190 |
| 2.5-flash-lite / central | 3,72 | 0,98 | 0,65 | 0,86 | 167 |
| 3.5-flash / padrão | 2,95 | 0,99* | 0,60* | 1,00* | 119 |
| 3.5-flash / central | 3,24 | 0,94 | 0,52 | 0,80 | 123 |
| 3.1-flash-lite / padrão | 1,72 | 0,45 | 0,17 | 0,54 | 43 |
| 3.1-flash-lite / central | 2,38 | **0,73** | 0,29 | 0,62 | **74** |
| 3.5-flash-lite / padrão | 1,86 | 0,65 | 0,26 | 0,69 | 65 |
| 3.5-flash-lite / central | 2,29 | **0,86** | 0,39 | 0,79 | **109** |

\* célula que faz parte do próprio gabarito (favorecida); comparar com o outro prompt
do mesmo modelo só com cautela.

Leitura:
1. **Extrair menos ≠ extrair pior quando o modelo é forte**: o 3.5-flash extrai
   metade do 2.5-flash (2,95 × 5,85 por obra) e acerta o núcleo em 99% das obras — fala
   pouco e acerta o principal. Para a busca, que pergunta «quem trabalha com X», o
   núcleo é o que importa.
2. **Nos lite 3.x, menos era sim pior — mas por causa do prompt**: com o padrão
   erravam o núcleo em 35–55% das obras; com o prompt `central`, 3.5-flash-lite
   acerta 86% e o 3.1-flash-lite 73%, com +68–72% de conceitos controlados. A frase
   «extraia POUCO» era lida ao pé da letra (obras devolvidas vazias).
3. **O prompt certo depende do modelo**: o `central` não ajuda os fortes (2.5-flash-lite
   −12% controlados; 3.5-flash igual). Prompt por modelo, não um prompt único.
4. Mesmo com o prompt novo, 3.5-flash-lite (0,86) ainda fica abaixo dos fortes
   (≥0,94) no núcleo — encosta, mas não substitui na extração.

## Exemplos para o artigo — casos bons e ruins

Os casos completos estão em `koa-modelos-fracos/EXEMPLOS.md`. Cada um foi escolhido por
regra fixa sobre os dados, não à mão. Aqui fica a leitura de cada um. Os conceitos são os
que o modelo devolveu; as palavras-chave do autor vêm do Lattes e o modelo não as vê.

1. **Todos acertam quando o texto é explícito.** «Modelo Neuro-Fuzzy Hierárquico Politree
   com aprendizado por reforço». O autor dá: neuro-fuzzy, reinforcement learning,
   hierárquico, controle. Os 5 modelos trazem *neuro fuzzy models* e *intelligent agents*;
   4 trazem *reinforcement learning*. É a obra de **menor** divergência da amostra. Mesmo
   assim, o **3.5-flash acrescenta *rlhf*** (reinforcement learning from human feedback),
   que o trabalho não menciona e que nem existia na época. O modelo forte também inventa:
   «forte» não é sinônimo de «certo».
2. **Onde divergem, cada um erra de um jeito.** «Optimization of Reservoir Development
   Plan Using the System OCTOPUS». O autor dá: optimization, well placement, genetic
   algorithm.
   - 2.5-flash: *oil well placement*, *reservoir optimization* — o mais próximo do autor;
   - 2.5-flash-lite: *optimization* e o nome do sistema;
   - 3.5-flash: *decision support systems* — defensável, mas não é o que o autor diz;
   - 3.1-flash-lite: só ***intelligent computing***, que não é o tema da obra e sim a
     **área do professor**, copiada do cabeçalho do prompt.
3. **O prompt «central» conserta o vazio, às vezes com o genérico.** «A Simulation Model
   for Electromagnetic Wave Propagation Within Production Pipes of Oil Wells».
   - 3.1-flash-lite, padrão: **vazio**;
   - 3.1-flash-lite, central: *intelligent computing*, *production wells*;
   - 2.5-flash-lite: *electromagnetic wave propagation*, *production pipes*.

   O «central» obriga a responder, e o lite fraco às vezes preenche com a área do
   professor. É mais uma razão para medir contra o autor, e não só a cobertura: obra
   «coberta» com um conceito genérico não ajuda a busca.
4. **Copiar da lista em vez de ler o texto.** «Busc@NIMA: um Sistema de Recuperação de
   Informações com Semântica de Meio Ambiente».
   - Com 30 candidatos: *environmental science*, *information retrieval*, *rdf*.
   - Com a ontologia controlada inteira, 18 conceitos, entre eles *image indexing*,
     *learning activities*, *nosql*, *relational databases* e *domain ontologies*.
     Nenhuma palavra deles aparece no título ou no resumo.

   O mesmo acontece em 22 das 125 obras da amostra. É o mecanismo por trás da queda de
   precisão de 0,45 para 0,27 (passo 8/F2): o modelo passa a escolher rótulos da lista.
5. **Falar mais não é acertar mais.** «Otimização de alternativas para o desenvolvimento
   de campos de petróleo». O autor dá: algoritmos genéticos, algoritmos culturais,
   otimização.
   - O 2.5-flash dá 7 conceitos, inclusive *cultural algorithm*, *coevolution* e *parallel
     computing*, mas não *genetic algorithms*.
   - O 3.5-flash dá 5, com *genetic algorithms*.
   - O 3.5-flash-lite dá 3, também com *genetic algorithms*.
6. **Documento longo: um modelo resume, outro se perde nos detalhes, outro some.** A tese
   de Seabra (2026), de 1k caracteres ao texto inteiro (643k), com `emb30`:
   - **3.5-flash** devolve sempre o mesmo núcleo: *decision support systems*,
     *knowledge construction*, *knowledge representation*, *neurosymbolic ai*. São de 2 a
     5 conceitos em qualquer tamanho; é o comportamento que se quer.
   - **2.5-flash-lite** cresce de 5 para 31 conceitos e passa a listar os **estudos de
     caso** da tese como se fossem o tema: *cybersecurity criticality assessment*, *it
     service contracts*, *bndes*.
   - **3.5-flash-lite** acompanha bem até 64k e devolve **vazio** a partir de 256k
     caracteres. Com a ontologia inteira no prompt, o vazio já começa em 64k.
7. **Erro de sentido.** Uma proposta de tese sobre **tuning de banco de dados**
   (OnDBTuning). Já no trecho de 1.000 caracteres, o 2.5-flash-lite devolve *parameter
   efficient tuning*. No texto inteiro, também *fine tuning learning* e *intelligent
   tutoring systems*. Ele confundiu ajuste de banco com ajuste fino de modelo de
   linguagem. O 3.5-flash acerta: *database tuning*, *on dbtuning*, *outer tuning*. O
   3.5-flash-lite fica no genérico, mas sem erro: *tuning method*, *ontology based data
   access*.

8. **Copiar o identificador errado.** Na afinação, o 2.5-flash-lite devolveu o conceito
   certo (*reconfigurable computing*) para a obra `0fcc81e9dd5153bc`, mas com o uid
   escrito `0fcc8189…` numa rodada e `0fcc81a9…` em outra: trocou um caractere ao copiar
   o identificador de 16 dígitos. O fato vai para uma obra inexistente. Foram 2 casos em
   14 células de ~114 obras, raro.
   - Na produção, o fato é **descartado** (a KB de produção tem 0 fatos com uid
     inexistente, em 26.754 fatos de papel): a obra só perde aquele conceito.
   - Conserto barato possível: validar o uid contra o lote e corrigir pelo mais próximo
     (distância de 1 caractere).
   - Nas métricas, a cobertura passou a contar só uids ENVIADOS (antes, um uid inventado
     podia levar a cobertura a 1,01) e o uid inventado é registrado em `uids_inventados`.

**Para o texto do artigo:** os agregados dizem quanto cada modelo erra; os casos dizem
**como**. Cada modelo tem um modo de errar típico, e é esse modo que a instrução precisa
compensar (`PERFIS.md`):
- o 2.5-flash-lite incha e copia a lista;
- o 3.5-flash-lite some com texto longo e lote grande;
- o 3.1-flash-lite cai no genérico (a área do professor);
- o 3.5-flash é estável, mas também inventa.

## Estado da arte — o que já existe e onde o artigo entra

Levantamento de 24/10/2026 (resumos e páginas oficiais; os números citados são os
dos resumos — conferir no texto completo antes de citar no artigo).

**1. Cortar custo usando modelo mais barato (cascata / roteamento).** FrugalGPT
(Chen, Zaharia e Zou, 2023) chama modelos do mais barato ao mais caro e para quando a
resposta é aceita — até 98% menos custo igualando o GPT-4. RouteLLM (Ong et al.,
ICLR 2025) treina um roteador forte×fraco com dados de preferência (>2× menos custo).
Belcak et al. (NVIDIA, 2025) defendem modelos pequenos como padrão em sistemas de
agentes, que repetem poucas tarefas especializadas, chamando o grande só quando precisa.
→ *Nosso diferencial*: eles roteiam por **pergunta**; nós medimos por **etapa do
pipeline** (Q5) e mostramos que a divisão simbólica do KOA (Medeiros, 2026) diz de
antemão onde o modelo fraco basta — sem roteador treinado.

**2. LLM traduz, solver simbólico raciocina.** Logic-LM (Pan et al., Findings EMNLP
2023): o LLM só formaliza o problema, um solver deterministico responde (+39% sobre
prompt comum). → É a mesma tese da arquitetura do Antony; o artigo acrescenta a
consequência de **custo**: se o raciocínio é simbólico, a parte do LLM fica pequena e
um modelo barato dá conta (Q5: só «resolver o tema» sente o modelo).

**3. Contexto longo degrada antes do limite anunciado.** «Lost in the Middle» (Liu et
al., TACL 2024): acurácia cai com entrada maior e informação no meio. NoLiMa
(Modarressi et al., ICML 2025): 11 de 13 modelos com ≥128k caem abaixo de metade do
desempenho curto já em 32k tokens. «Context Rot» (Chroma, 2025, relatório técnico de
empresa): 18 modelos ficam menos confiáveis com entrada maior mesmo em tarefa simples.
→ *Concorda* com o nosso Q2 (3.5-flash-lite desaba a ~15k tokens, cem vezes abaixo de
1M) e *acrescenta* o que esses benchmarks não medem: o limite útil **varia por
modelo** numa tarefa de extração real (2.5-flash-lite aguenta 15k sem perda).

**4. Lista longa de rótulos no prompt.** LongICLBench (2024): com 174
classes, os modelos quase zeram; preferem rótulos do fim da lista. «From Haystack to
Needle» (Vandemoortele et al., 2025): lista plana de classes piora com o tamanho;
propõem reduzir o espaço de rótulos antes (+3 a +7 macro-F1). → É exatamente a
hipótese do Q3 (embedding reduz a ontologia). Nosso resultado é **mais matizado**: o
recorte por embedding não melhorou a qualidade nos 2.5 e piorou os lite 3.x; a
ontologia controlada inteira (cenário em andamento) testa isso de frente.

**5. Recuperar candidatos e o LLM escolher (ontologias).** SPIRES/OntoGPT (Caufield et
al., Bioinformatics 2024): extração zero-shot ancorada em ontologia. Anotação de
fenótipos com RAG (PMC11879556, 2025): recuperar termos e o LLM escolher foi o mais
próximo dos curadores. GenOM (2025) e LLM4OM: top-k por embedding antes do LLM.
Na SemEval-2025 Task 5 (LLMs4Subjects, D'Souza et al.), indexação por assunto com
vocabulário controlado (GND): o sistema do DNB faz o **inverso** — o LLM gera
palavras-chave livres e um embedding pequeno as mapeia ao vocabulário; o resumo da
tarefa diz que sistemas menores bem montados rivalizaram com LLMs grandes.
→ *Lacuna que o artigo preenche*: as duas ordens (recortar antes × mapear depois)
nunca foram comparadas por **tamanho de modelo**; o KOA já tem as duas (candidatos
por embedding no prompt + `resolve_or_grow` depois).

**6. Extração de palavras-chave/temas por tamanho de modelo.** Kang e Shin (COLING
2025): Llama-3 8B zero-shot supera métodos não supervisionados; Ben Mansour et al.
(AISD 2025): 9 LLMs, desempenho × custo em corpora científicos. CSO Classifier
(Salatino et al., 2019) é a referência não-LLM para o próprio CSO — não achamos
trabalho que use LLM sobre o CSO. → Comparar com o CSO Classifier é um baseline
barato e natural para o artigo.

**7. Sensibilidade ao prompt e não determinismo.** Sclar et al. (ICLR 2024): só a
formatação do prompt muda até 76 pontos, e o melhor formato não se transfere entre
modelos. «Non-Determinism of "Deterministic" LLM Settings» (2024): até 15%
de variação de acurácia com temperatura 0. → *Concordam* com dois achados nossos: o
prompt `central` ajuda os lite e atrapalha o 2.5-flash-lite (Q6, prompt por
modelo), e o piso de ruído de ~0,68 de concordância consigo mesmo.

**Posição do artigo.** Os trabalhos medem (a) roteamento por pergunta, (b) contexto
longo em tarefas sintéticas de agulha-no-palheiro, (c) espaço de rótulos em
classificação. Nenhum mede, num pipeline neuro-simbólico real com ontologia
controlada: qual etapa precisa de modelo forte, onde cada modelo quebra por tamanho
de lista/texto, e se o recorte por embedding compensa — contra um piso de ruído medido.

### Referências (a conferir)
- Medeiros, A. S. de. *Constructing and Exploring Knowledge for Decision Support*. Tese (Doutorado em Informática), PUC-Rio, 2026.
- Chen, L.; Zaharia, M.; Zou, J. FrugalGPT. arXiv:2305.05176, 2023.
- Ong, I. et al. RouteLLM: Learning to Route LLMs from Preference Data. ICLR 2025. arXiv:2406.18665.
- Belcak, P. et al. Small Language Models are the Future of Agentic AI. arXiv:2506.02153, 2025.
- Pan, L. et al. Logic-LM. Findings of EMNLP 2023. doi:10.18653/v1/2023.findings-emnlp.248.
- Liu, N. F. et al. Lost in the Middle. TACL 12:157–173, 2024. doi:10.1162/tacl_a_00638.
- Modarressi, A. et al. NoLiMa. ICML 2025 (PMLR 267). arXiv:2502.05167.
- Chroma. Context Rot: How Increasing Input Tokens Impacts LLM Performance. Relatório técnico, 2025 (conferir autores).
- Long-context LLMs Struggle with Long In-context Learning. arXiv:2404.02060, 2024.
- Vandemoortele, N. et al. From Haystack to Needle: Label Space Reduction for Zero-shot Classification. arXiv:2502.08436, 2025.
- Caufield, J. H. et al. SPIRES. Bioinformatics 40(3):btae104, 2024.
- D'Souza, J. et al. SemEval-2025 Task 5: LLMs4Subjects. arXiv:2504.07199, 2025.
- DNB-AI-Project at SemEval-2025 Task 5: An LLM-Ensemble Approach for Automated Subject Indexing. arXiv:2504.21589, 2025 (conferir autores).
- Kang e Shin. Empirical Study of Zero-shot Keyphrase Extraction with LLMs. COLING 2025.
- Salatino, A. et al. The CSO Classifier. TPDL 2019.
- Sclar, M. et al. Quantifying LMs' Sensitivity to Spurious Features in Prompt Design. ICLR 2024. arXiv:2310.11324.
- Non-Determinism of "Deterministic" LLM Settings. arXiv:2408.04667, 2024 (conferir autores).

## Tabela final — o que cada modelo faz (segunda rodada, configuração calibrada)

Cada modelo com a **sua** configuração, escolhida pelo critério fixado (passo 17) e
validada em amostra independente. Autor = `acerta` contra as palavras-chave do autor
(limiar 0,75). Q3 = afinação (98 obras); Q4 = validação (autor n = 32 / núcleo n = 125);
Psicologia = outra área (57). Ruído = faixa das repetições r1–r3 no padrão. Custo e tempo
por mil obras, medidos (tokens reais; Q3 / Q4). Os locais rodam numa GTX 980 Ti de 6 GB,
só na GPU.

| modelo | configuração calibrada | Q3 autor | Q4 autor / núcleo | Psicologia | padrão (Q3 / Psic.) | ruído | US$ / 1k obras | s / 1k obras |
|---|---|---|---|---|---|---|---|---|
| **2.5-flash-lite** (produção) | separado + idcurto + lote5 (ou top3) | 0,68 (0,67) | **0,88 / 0,96** (0,81 / 0,95) | **0,70** (0,61) | 0,63 / 0,37 | ±1pp | **0,07–0,11** (top3: 0,05–0,08) | 1.700–2.600 |
| 2.5-flash | padrão + lote5 (ou central) | 0,67 | 0,88 / 0,93 | 0,67 | 0,39–0,59 / 0,63 | ±10pp | 2,0–2,9 | 4.300–6.900 |
| 3.5-flash | padrão + lote5 | 0,66 | 0,88 / 0,94 | **0,70** | 0,56–0,58 / 0,68 | ±1pp | 3,7–4,5 (padrão: 1,9–2,9) | 2.800–3.400 |
| 3.1-flash-lite | central, **sem lista** | **0,70** | 0,81 / 0,84 | 0,63 | 0,34 / **0,05** | ±0pp | 0,14–0,22 | 1.000–1.200 |
| 3.5-flash-lite | literal (ou central), sem lista | 0,63 | 0,84 / 0,68 (cob 0,74) | 0,60–0,67 | 0,42–0,61 / 0,21 | **±10pp** | 0,27–0,33 | 1.000–1.300 |
| gemma-4-26b (API, aberto) | separado + idcurto + lote5, raciocínio mínimo | 0,67 | 0,88 / 0,91 | 0,67 | 0,57–0,59 / 0,63 | ±1pp | não verificado | 3.700–4.800 |
| gemma-4-31b (API, aberto) | padrão, raciocínio **normal** | 0,64 | **0,91 / 0,91** | 0,65 | 0,58–0,60 (mín.) | ±1pp | não verificado | 6.200–8.300 |
| **gemma4:e4b** (local) | padrão + idcurto, sem raciocínio | 0,65 | **0,88 / 0,95** | 0,61 | 0,61–0,62 / 0,30 | ±1pp | **0** (GPU própria) | 1.700 |
| **gemma3:4b** (local) | separado + idcurto + lote5 | **0,68** | 0,88 / 0,86 | **0,67** | 0,26–0,36 / 0,35 | ±5pp | **0** | 4.100 |
| llama3.2:3b (local) | padrão + lote5 | 0,60 | 0,81 / 0,68 | 0,54 | 0,31–0,47 / 0,05 | ±8pp | **0** | 4.400 |
| qwen2.5:3b (local) | literal | 0,35 | 0,38 / 0,06 | 0,18 | 0,27–0,29 / 0,00 | ±1pp | 0 | 2.000 |
| qwen2.5:0.5b (local) | — (nenhuma elegível) | 0,07 | — | — | 0,00 | — | 0 | — |

**Busca (passo 11, fim a fim):** concordância com a busca na KB de produção, em conceitos
ancorados / top-3. Reconstruir com o modelo de produção (piso): 0,70 / 0,80. 2.5-flash-lite
+ top3: **0,80 / 0,86**. 3.1-flash-lite calibrado: **0,75 / 0,76**, dentro do piso, com
cobertura 0,99. gemma4:e4b local (GPU de 6 GB, custo zero): **0,77 / 0,79**, também dentro do
piso, com cobertura 0,81.

## Respostas (segunda rodada)

- **Q1 — a partir de que modelo a qualidade cai?** Com o prompt padrão, nos lite 3.x e no
  2.5-flash (cobertura). **Calibrado, quase não cai**: na validação, todos os modelos da API
  ficam em 0,81–0,91 contra o autor e 0,91–0,96 no núcleo, e dois modelos abertos de 4B,
  locais numa GPU de 6 GB (gemma4:e4b, gemma3:4b), chegam a 0,88. A queda real só aparece
  abaixo de um piso de capacidade: qwen2.5:3b (0,35) e 0.5b (0,07), que nenhuma calibração
  salva.
- **Q2 — o tamanho do contexto influencia?** Sim, e o limite útil é do modelo, não da janela.
  Lotes menores ajudam até o modelo mais forte (3.5-flash +8pp com `lote5`) e salvam os
  locais (gemma3:4b de 0,34 para 0,91–1,00 de cobertura). Um bloco único longo derruba o
  3.5-flash-lite (tese inteira: 0 conceitos), mas o mesmo texto em pedaços não.
- **Q3 — reduzir a ontologia por embedding ajuda?** Para os fortes, pouco importa. Para os
  lite 3.x, a lista no prompt atrapalha: sem lista eles vão a 0,63–0,70. «Só termos fixos da
  ontologia» é o pior caso em todos os modelos (em CC −9 a −35pp mesmo com 300 candidatos;
  em Psicologia, 0,00), mas dá a maior precisão (0,60). Extrair livre e mapear depois é a
  melhor regra.
- **Q4 — texto grande extrai pior?** Texto por obra (resumo) ajuda. O que derruba é muita
  obra numa chamada e o bloco único longo. Documento longo em pedaços mais a contagem de
  frequência entre os pedaços dá o núcleo da tese com qualquer modelo (F5).
- **Q5 — que etapas precisam de modelo melhor?** Na busca, só «resolver o tema» (primeira
  rodada). Na extração, com calibração, nenhuma: no fim a fim, a KB inteira extraída pelo
  modelo mais fraco calibrado (3.1-flash-lite) deixa a busca tão perto da produção quanto
  reconstruir a KB com o próprio modelo de produção (0,75 / 0,76 contra 0,70 / 0,80), e o
  2.5-flash-lite com top3 fica ainda mais perto (0,80 / 0,86). Até o gemma4:e4b local, numa
  GPU de 6 GB, fica no piso (0,77 / 0,79), com cobertura menor (0,81).
- **Q6 — extrair menos é extrair pior?** Não necessariamente: o fraco preso à lista é
  preciso e acha pouco (precisão 0,60, recall 0,11). Mas, para a busca, que precisa achar a
  obra, cobertura e recall importam, e aí calibrar (e juntar rodadas) resolve.
- **Q7 — o prompt certo depende do modelo?** Sim, e a configuração certa vai além do texto
  da instrução:
  - **lista** (com / sem);
  - **formato** (lote, ids curtos, «separado»);
  - **raciocínio**: o mínimo não custa nada ao Gemma 26b e custa 14–22pp ao Gemma 31b e 19pp
    ao 3.5-flash;
  - **ruído próprio**: de ±0 a ±10pp.

  A mesma configuração pode ajudar um modelo e prejudicar outro.
- **Q8 — vale fora de CC?** Sim, e o efeito da calibração é maior. Na Psicologia, com o
  padrão, os fracos caem a 0,05–0,37, porque a lista de CC os confunde. Calibrados, todos
  vão a 0,54–0,70. Os fortes ignoram a lista inadequada; os fracos não: para eles, o que
  não deve influenciar não entra no prompt.

**Para o artigo:** a metodologia KOA (Seabra, 2026) separa a linguagem (LLM) do raciocínio
(simbólico), e isso permite trocar o modelo por um mais barato ou local, **desde que a
configuração seja calibrada por modelo**. Calibração barata (≈120 obras, centavos de
dólar) com critério fixado antes e validação em amostra independente. Feita a
calibração, a escolha do modelo passa a ser de **custo e infraestrutura**:
- o 2.5-flash-lite (US$ 0,05–0,11 por mil obras) e dois modelos abertos de 4B locais
  (custo zero de API) entregam o mesmo que modelos 30–60× mais caros;
- três rodadas de um modelo barato, unidas, superam uma do forte (passo 15).

O maior ganho não vem de trocar de modelo, e sim de **calibrar a configuração** (até +58pp)
e de **completar os resumos** que faltam em 93% das obras.

**Limitações.**
- Uma família principal de modelos (Gemini; Gemma/Qwen/Llama nos abertos).
- Duas áreas.
- Gabarito do autor pequeno onde há resumo (32 obras na Q4).
- Precisão contra o autor é limite inferior.
- Concordância na busca não é acerto.
- Preços do 3.5-flash e do Gemma via API não verificados.
- Fim a fim com Gemma via API inviável pela latência (55 min por célula com raciocínio).

### Primeira rodada (histórico, antes da calibração por modelo)

#### Tabela da primeira rodada

Extração = KB (130 obras com resumo, 4 professores; lote útil vem da etapa de contexto).
Busca = concordância de conceitos com a referência na bateria de 34 perguntas.

| modelo | extração: conceitos controlados (título+resumo) | entrada útil por chamada | precisa de embedding? | resumo ajuda? | busca (conceitos) | velocidade | uso recomendado |
|---|---|---|---|---|---|---|---|
| **2.5-flash-lite** (produção) | 190 | **até 300 obras / ~15k tokens** sem perda | **não** — ontologia grande (2.000) foi melhor | **sim, +64%** | 0,82 | base | **extração e busca**; melhor custo-benefício |
| 2.5-flash | **246** (o mais rico) | lote 80 ok (≥300 não testado) | não | sim, +86% | 0,82 | ~2× mais lento | teto de qualidade da extração, se houver orçamento |
| 3.5-flash | 119 | ≤100 obras (com 300 cobre tudo mas −38% de profundidade) | indiferente | sim, +34% | ref. | mais rápido na extração, mais lento na busca | referência; sem vantagem que pague o custo |
| 3.5-flash-lite | 65 | **≤25 obras** (com 300: cobertura 0,55) | precisa de MAIS vocabulário, não menos — emb30 é a pior condição | só conserta cobertura | 0,82 | ~6× mais rápido | **busca sim** (menos resolver o tema); extração não |
| 3.1-flash-lite | 43 | não testado no lote grande; emb30 derruba cobertura para 0,73 | idem | só conserta cobertura | 0,84 | ~6× mais rápido | **busca sim** (menos resolver o tema); extração não |

Não testados por ora: modelos locais (Ollama `qwen2.5:3b` e `:0.5b` prontos), 2.5-pro e
3.1-pro. Gerações 2.0 e 1.5 foram aposentadas pelo Google; `gemini-4-argon` sem cota.

#### Respostas da primeira rodada

- **Q1 — onde a qualidade cai?** Na EXTRAÇÃO, nos *lite* da geração 3.x: extraem 3 a 4×
  menos conceitos controlados e concordam 0,06–0,19 com o modelo de produção (teto de ruído
  ~0,68). Na BUSCA, não cai: todos os modelos ficam a mesma distância da referência. E dentro
  da família 2.5, subir de flash-lite para flash rende 30% mais na extração pelo dobro do tempo —
  o modelo de produção, o mais barato que existe, já está na fronteira eficiente.
- **Q2 — o limite de contexto influencia?** Sim, e muito antes do limite anunciado. Com prompt
  de ~15k tokens (1,5% de 1M) o 3.5-flash-lite responde metade das obras e o 3.5-flash extrai
  38% menos; o 2.5-flash-lite não perde nada. O limite útil é do MODELO, não da janela.
- **Q3 — reduzir a ontologia por embedding ajuda?** Não para a qualidade. Na família 2.5, mandar
  2.000 conceitos rendeu mais conceitos controlados e mais cobertura do que os 30 recuperados
  por embedding; nos *lite* novos, a lista curta foi a pior condição. O embedding se justifica
  por CUSTO de tokens. (O vocabulário inteiro, ~36 mil conceitos ≈ 91k tokens, não foi testado.)
- **Q4 — texto muito grande extrai pior?** Depende de qual texto. Mais texto POR OBRA ajuda: o
  resumo quase dobra a extração da família 2.5. Mais obras POR CHAMADA atrapalha os modelos
  fracos. O inimigo é a lista longa, não o texto longo.
- **Q5 — quais etapas precisam de modelo melhor?** A construção da KB (extração) precisa da
  família 2.5. Na busca, só **resolver o tema** (ancorar a pergunta no vocabulário) — todas as
  outras etapas, inclusive gerar a consulta Prolog, rodam com o modelo mais fraco dentro do ruído.

**Para o artigo:** a metodologia KOA (Seabra, 2026) permite usar o tier mais barato onde o
simbólico carrega o raciocínio. Uma configuração mista — 2.5-flash-lite na extração e no
«resolver o tema», 3.x-lite no resto da busca — fica dentro do ruído da referência e roda a
busca de 3 a 4× mais rápido. O maior ganho de qualidade disponível não é trocar de modelo: é
**completar os resumos** que faltam em 93% das obras.

**Limitações.** Uma área (CC), amostras pequenas (120–600 obras), métricas de ancoragem e de
concordância — não de acerto. Faltam: precisão julgada/gabarito humano por modelo, modelos
locais, e repetir a escada com mais professores.
