# Fase 2 — modelos menores no onboarding do KOA (caso BNDES): resultados

_29/10/2026 (atualizado com a métrica v2 e o exploratório `excompact`). Protocolo pré-registrado e todas as mudanças
datadas: `PROTOCOLO_fase2.md` (§10). Dados brutos: `resultados/fase2/` (200 execuções; `analise_fase2.json`,
`tabelas_fase2.md`, `selecao_v1_v2_final.txt`). Código: `framework/koa/notebook_port/`._

## Leitura em 5 linhas (métrica v2)

1. **Corrigida a granularidade, os locais bons chegam à linha de base *sem calibrar*, mas não à calibrada.** O
   gemma4:e4b calibrado (`think`) faz 0,13 na validação, igual ao 2.5-flash-lite no padrão (0,12) e acima do piso
   (0,03); mas o próprio 2.5-flash-lite calibrado (`chunk12k+temp02`) sobe a 0,19. qwen2.5:3b (`indep`) chega a 0,10;
   gemma3:4b, llama3.2:3b e qwen2.5:0.5b continuam inúteis (copiam 36–58% dos itens do contrato-exemplo).
2. **O que a v1 escondia: a linha de base no padrão inventa.** Só 75% dos itens específicos do 2.5-flash-lite padrão
   estão no texto do contrato (anexos, foro… inventados na 2ª parte, a continuação sem TBox); os locais bons ficam em
   0,98–0,99, como a referência do Antony (0,996). Cortar o contrato em pedaços (`chunk12k`) leva a linha de base a 0,97.
3. **API: a calibração funciona e os "mais fracos" vencem a linha de base.** 3.5-flash-lite `chunk12k+temp02` 0,37 na
   validação (US$ 0,06/contrato), 3.1-flash-lite no padrão 0,33 (US$ 0,013), 2.5-flash / 3.5-flash / 3.6-flash
   calibrados 0,30–0,31; os Gemma via API ficam em 0,12–0,17 (a 31b só completou os contratos depois de várias reexecuções, por erro de
   servidor; ver §6).
4. **Exemplo compacto (exploratório)** — mostrar o esquema inteiro em ~14 mil caracteres ajuda quem tem contexto: Gemma
   26b na API 0,12 → 0,16–0,18 na validação, gemma4:e4b 0,10 → 0,12 (sem passar o `think`, 0,13); atrapalha o qwen2.5:3b
   (0,04, 2× mais lento) e, no 2.5-flash-lite, fica abaixo do `chunk12k+temp02`.
5. nb5/nb6 inalterados (gemma4:e4b é o melhor equilíbrio no unpacking; estrutura do nb6 passa em 6/8 API + gemma4:e4b).
   Gasto: **US$ 42,29** com preço conhecido + 3.6-flash e Gemma sem preço verificado; 72,8 h de GPU local.

## 0. Correção de métrica (pós-hoc, 28/10) — v1 × v2

A primária pré-registrada (**v1**) casa fatos inteiros por Jaccard ≥ 0,5 e penaliza a granularidade: o Antony põe
listas num fato (`[a, b, c]`), o gemma4:e4b escreve um fato por item, e nada casa. **v2**: listas explodidas em itens
nos dois lados; boilerplate filtrado por item (item presente em ≥ 3 das 66 referências); casamento na mesma cláusula
por Jaccard ≥ 0,5 **ou** contenção ≥ 0,8 (itens ≥ 2 tokens), um-para-um. Colunas novas: **ancoragem** (itens
específicos ≥ 3 tokens com ≥ 80% dos tokens no .txt do contrato) e **cópia do exemplo** (≥ 80% no contrato-exemplo 048
e não no contrato). Pisos entre contratos (20 contratos de avaliação): **v1 0,052, v2 0,033**; ancoragem da referência
do Antony: **0,996**. Todas as execuções reavaliadas offline; mesma regra de seleção.

| modelo | padrão afinação v1 | padrão afinação v2 | ancoragem do padrão | cópia do exemplo | escolhida v1 | escolhida v2 |
|---|---|---|---|---|---|---|
| 2.5-flash-lite (linha de base) | 0,16 | 0,13 | 0,75 | 0,04 | padrão (inércia)¹ | `chunk12k+temp02` |
| 2.5-flash | 0,16 | 0,12 | 0,76 | 0,03 | `chunk12k+temp02` | `chunk12k+temp02` |
| 3.1-flash-lite | 0,35 | 0,31 | 0,93 | 0,01 | padrão (inércia) | padrão (inércia) |
| 3.5-flash-lite | 0,30 | 0,25 | 0,88 | 0,01 | `chunk12k+temp02` | `chunk12k+temp02` |
| 3.5-flash | 0,24 | 0,21 | 0,81 | 0,03 | `chunk12k` | `chunk12k` |
| 3.6-flash | 0,25 | 0,23 | 0,82 | 0,02 | `chunk12k` | `chunk12k` (vice muda: `think` → `chunk12k+think`) |
| gemma-4-31b (API) | 0,13 | 0,17 | 0,99 | 0,00 | `think`⁵ | base (inércia) |
| gemma-4-26b-a4b (API) | 0,12 | 0,15 | 1,00 | 0,00 | base | base |
| gemma4:e4b (local) | 0,07 | 0,10 | 0,99 | 0,00 | `think` | `think` |
| qwen2.5:3b (local) | 0,06 | 0,08 | 0,81 | 0,15 | base | **`indep`** |
| llama3.2:3b (local) | 0,01 | 0,05 | 0,65 | 0,34 | nenhuma | nenhuma |
| gemma3:4b (local) | 0,00 | 0,00 | 0,13 | 0,87 | nenhuma | nenhuma |
| qwen2.5:0.5b (local) | 0,00 | 0,00 | 0,58 | 0,42 | nenhuma | nenhuma |

¹ Na seleção v1 original. A v2 pediu o combo de refino `chunk12k+temp02`, que não tinha sido executado; com ele no
registro, a v1 também o escolheria (0,23 > máximo do ruído 0,19). Na v2 a escolha passou por `temp02` e terminou em
`chunk12k+temp02` depois do refino (`fase2 finish --metric primary_v2`).

**O que muda na seleção**: 2.5-flash-lite (padrão → `chunk12k+temp02`), qwen2.5:3b (base → `indep`), vice do 3.6-flash.
**O que muda na leitura**: os locais bons sobem ~40–90% (0,07 → 0,10; com `think` 0,13) e passam o piso; os Gemini no
padrão caem um pouco (perdem os casamentos "por sorte" de fatos longos) e aparecem com 7–25% de itens inventados.

## 0b. De onde vêm os itens inventados: a continuação do nb3 (verificação de 29/10)

No notebook 3, `generate_prolog_model` faz **sempre** uma 2ª chamada (`max_parts=2`), mesmo quando a 1ª não foi
truncada, e o prompt de continuação leva só o Prolog já gerado: **nem o texto do contrato nem a TBox**. Ancoragem dos
itens específicos por parte (validação, configuração padrão, respostas brutas em `raw/`):

| modelo (padrão) | itens da parte 1 | ancorados | itens da parte 2 | ancorados |
|---|---|---|---|---|
| 2.5-flash-lite | 104 | 0,98 | 477 | 0,69 |
| 3.5-flash | 115 | 1,00 | 245 | 0,67 |
| 3.6-flash | 186 | 0,99 | 182 | 0,69 |
| 3.1-flash-lite | 38 | 1,00 | 18 | 0,61 |

A parte 1 é fiel ao contrato; a parte 2, gerada sem o contrato, inventa cerca de um terço do que produz e, no
2.5-flash-lite, responde por 82% dos itens. Configurações com `max_parts=1` (todas as `chunk*` e a base dos locais)
não têm essa chamada — é por isso que cortar o contrato em pedaços leva a ancoragem a 0,97–1,00. A referência do
Antony está 99,6% ancorada: ou o modelo dele devolveu menos de 20 caracteres na continuação (o notebook então para),
ou a referência veio de uma versão do notebook sem essa chamada — não dá para saber pelo material.

## 1. nb3 — padrão × calibrado (métrica v2; seleção refeita)

| modelo | config. escolhida (v2) | afinação: padrão v2 (ruído) | afinação: escolhida | validação: padrão | validação: escolhida (P / R) | validação: vice | ancoragem (val., escolhida) | cópia do exemplo | cobertura | US$/contrato |
|---|---|---|---|---|---|---|---|---|---|---|
| **2.5-flash-lite (linha de base)** | `chunk12k+temp02` | 0,13 (0,11–0,15) | 0,22 | 0,12 | **0,19** (0,15 / 0,39) | `temp02` 0,13 | 0,97 | 0,03 | 0,90 | 0,020 |
| 2.5-flash | `chunk12k+temp02` | 0,12 (0,12–0,13) | 0,32 | 0,13 | 0,30 (0,25 / 0,53) | `chunk12k` 0,33 | 1,00 | 0,00 | 0,90 | 0,082 |
| 3.1-flash-lite | padrão (inércia) | 0,31 (0,29–0,35) | 0,31 | 0,33 | 0,33 (0,57 / 0,26) | `temp02` 0,32 | 0,90 | 0,00 | 1,00 | 0,013 |
| 3.5-flash-lite | `chunk12k+temp02` | 0,25 (0,24–0,26) | 0,38 | 0,25 | **0,37** (0,33 / 0,47) | `chunk12k` 0,36 | 0,99 | 0,00 | 1,00 | 0,062 |
| 3.5-flash | `chunk12k` | 0,21 (0,18–0,24) | 0,33 | 0,21 | 0,30 (0,22 / 0,54) | `chunk12k+think` 0,32 | 0,98 | 0,00 | 1,00 | 0,306 |
| 3.6-flash | `chunk12k` | 0,23 (0,21–0,25) | 0,31 | 0,23 | 0,31 (0,22 / 0,57) | `chunk12k+think` 0,30 | 0,98 | 0,00 | 1,00 | n/v |
| gemma-4-31b (API) | base (inércia) | 0,17 (0,15–0,18) | 0,17 | 0,17 | 0,17 (0,11 / 0,43) | `temp02` 0,16² | 0,99 | 0,00 | 1,00² | 0 |
| gemma-4-26b-a4b (API) | base | 0,15 (0,15–0,15) | 0,15 | 0,12 | 0,12 (0,09 / 0,38) | `temp02` 0,12 | 0,99 | 0,00 | 0,80 | 0 |
| gemma4:e4b (local) | `think` | 0,10 (0,09–0,11) | 0,13 | 0,10 | **0,13** (0,09 / 0,32) | `chunk6k+think` 0,11 | 0,98 | 0,00 | 1,00 | 0 (GPU) |
| qwen2.5:3b (local) | `indep` | 0,08 (0,06–0,09) | 0,13 | 0,08 | 0,10 (0,12 / 0,14) | `chunk6k` 0,05 | 0,84 | 0,10 | 0,90³ | 0 (GPU) |
| llama3.2:3b (local) | nenhuma (cob. < 0,90) | 0,05 (0,02–0,08) | — | 0,05 | — | — | 0,60 | 0,36 | 0,70 | 0 (GPU) |
| gemma3:4b (local) | nenhuma (cob. < 0,90) | 0,00 | — | 0,00 | — | — | 0,41 | 0,58 | 0,60 | 0 (GPU) |
| qwen2.5:0.5b (local) | nenhuma (cob. < 0,90) | 0,00 (0,00–0,01) | — | 0,00 | — | — | 0,39 | 0,50 | 0,80 | 0 (GPU) |

Piso v2 = 0,033. "Padrão" dos locais e Gemma = base (pedaços de 8000 car. + exemplo cortado em 6000; o verbatim não
cabe). ² Cobertura 1,00 só depois de reexecuções: na rodada do protocolo, 26 de 91 itens tinham falhado por HTTP 500/503 do
servidor gratuito. O vice (`temp02`) e a combinação `temp02+think` só terminaram em 31/10, depois de mais 6 passadas de
reexecução: a combinação fez 0,19 na afinação (10/10), acima do teto do ruído, mas empata dentro da largura do
ruído com `temp02` (0,17) e perde no desempate por tokens de saída (30 mil contra 14 mil); a escolha continua base,
por inércia. O vice `temp02` fez 0,16 na validação (9/10 contratos; o que faltou conta 0). ³ Dois contratos do qwen2.5:3b terminaram com HTTP 500
"token repeat limit" (laço do modelo): não cobertos.

## 1c. Exploratório: exemplo compacto (pós-hoc, fora da seleção)

`excompact`: exemplo gerado da SEM_UFO 048 com o esquema inteiro — metadados, as 22 cláusulas (texto encurtado) e
1 fato por tipo (51 tipos, 15 com valor em lista) — em ~13,8 mil caracteres (a base dos locais mostrava 4 cláusulas
e 9 tipos). `excompact+tboxcut`: além disso, só as listas `allowed_*` no lugar da TBox inteira (texto da instrução
inalterado). 1 execução na afinação e 1 na validação; primária v2 (P / R).

| modelo | conjunto | base (ou padrão) | escolhida v2 | `excompact` | `excompact+tboxcut` | ancoragem compacto | s/contrato base → compacto |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite (contrato inteiro) | afinação | 0,13 | 0,22 | 0,18 (0,11 / 0,66) | 0,21 (0,13 / 0,66) | 0,89–0,92 | 37 → 29 |
| 2.5-flash-lite | validação | 0,12 | 0,19 | 0,14 (0,08 / 0,48) | 0,13 (0,09 / 0,53) | 0,82–0,84 | 39 → 36–68 |
| gemma-4-26b (API) | afinação | 0,15 | (base) | 0,16 (0,10 / 0,53) | 0,16 (0,09 / 0,59) | 0,94 | 341 → 470 |
| gemma-4-26b (API) | validação | 0,12 | (base) | 0,16 (0,10 / 0,51) | **0,18** (0,11 / 0,62) | 0,93–0,96 | 378 → 470 |
| gemma4:e4b | afinação | 0,10 | 0,13 (`think`) | 0,13 (0,08 / 0,49) | 0,14 (0,08 / 0,57) | 0,94–0,97 | 446 → 450–496 |
| gemma4:e4b | validação | 0,10 | 0,13 (`think`) | 0,12 (0,08 / 0,46) | 0,12 (0,08 / 0,47) | 0,95–0,96 | 461 → 458–506 |
| qwen2.5:3b | afinação | 0,08 | 0,13 (`indep`) | 0,04 (0,02 / 0,13) | 0,04 (0,02 / 0,15) | 0,60–0,67 | 559 → 994–1257 |
| qwen2.5:3b | validação | 0,08 | 0,10 (`indep`) | 0,04 (0,03 / 0,15) | 0,05 (0,03 / 0,14) | 0,63–0,69 | 545 → 1034–1264 |

Leitura: o exemplo compacto aumenta o **recall** de todos os que o seguem (gemma4:e4b 0,41–0,45 → 0,46–0,57; Gemma 26b
0,38–0,51 → 0,51–0,62), porque mostra todos os tipos de fato; a precisão muda pouco (+0,01–0,02). Para o Gemma 26b é a melhor
configuração medida (0,18 na validação, acima da base e do ruído dele). Para o gemma4:e4b empata com o `think`. O
qwen2.5:3b não aguenta o exemplo maior: gera o dobro, mais lento, e ancora pior. Por ser pós-hoc, nada disso muda a
seleção pré-registrada; é candidato a pré-registro numa rodada futura (inclusive `excompact+think` no gemma4:e4b).

---

# Resultados com a métrica v1 (como pré-registrada; mantidos para referência)

## 1v1. nb3 — padrão × calibrado, métrica v1 (F1 dos fatos específicos inteiros; piso nos 6 contratos da fase 1: 0,10; nos 20 de avaliação: 0,052)

Afinação: 10 contratos, padrão ×3 (faixa = ruído do próprio modelo). Validação: 10 outros contratos, 1 execução.
"Núcleo" = concordância com os fatos em que ≥ 2 de 3 modelos fortes concordam (2.5-flash, 3.5-flash, gemma-4-31b;
os três ficam favorecidos nessa coluna porque a própria saída r1 entra no núcleo).

| modelo | config. escolhida | afinação: padrão (ruído) | afinação: escolhida | validação: padrão | validação: escolhida | validação: vice | núcleo (val.) padrão → escolhida | cobertura (val., escolhida) | predicados da TBox (val.) | metadados F1 (val.) | US$/contrato | s de LLM/contrato |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **2.5-flash-lite (linha de base)** | padrão (inércia) | 0,16 (0,13–0,19) | 0,16 | **0,15** | 0,15 | `temp02+think` 0,18 | 0,34 → 0,34 | 1,00 | 0,86 | 0,81 | 0,010 | 39 |
| 2.5-flash | `chunk12k+temp02` | 0,16 (0,14–0,18) | 0,33 | 0,16 | 0,33 | `chunk12k` 0,37 | 0,43 → 0,46 | 0,90 | 0,98 | 0,75 | 0,082 | 172 |
| 3.1-flash-lite | padrão (inércia) | 0,35 (0,31–0,40) | 0,35 | 0,32 | 0,32 | `temp02` 0,28 | 0,35 → 0,35 | 1,00 | 0,84 | 0,84 | 0,013 | 16 |
| 3.5-flash-lite | `chunk12k+temp02` | 0,30 (0,29–0,31) | 0,36 | 0,31 | **0,39** | `chunk12k` 0,39 | 0,75 → 0,62 | 1,00 | 0,98 | 0,86 | 0,062 | 30 |
| 3.5-flash | `chunk12k` | 0,24 (0,22–0,26) | 0,33 | 0,25 | 0,36 | `chunk12k+think` 0,39 | 0,59 → 0,57 | 1,00 | 0,98 | 0,83 | 0,306 | 61 |
| 3.6-flash | `chunk12k` | 0,25 (0,24–0,26) | 0,33 | 0,30 | 0,34 | `think` 0,32 | 0,59 → 0,58 | 1,00 | 0,98 | 0,80 | n/v¹ | 67 |
| gemma-4-31b (API) | `think`⁵ | 0,13 (0,13–0,13) | 0,13 | 0,14 | — | — | 0,27 | 1,00³ | 1,00 | 0,80 | 0 | 1317 |
| gemma-4-26b-a4b (API) | base² | 0,12 (0,11–0,13) | 0,12 | 0,09 | 0,09 | `temp02` 0,08 | 0,15 | 0,80 | 1,00 | 0,63 | 0 | 378 |
| gemma4:e4b (local) | `think` | 0,07 (0,06–0,07) | 0,08 | 0,04 | 0,06 | `chunk6k+think` 0,08 | 0,08 → 0,09 | 1,00 | 0,90 | 0,73 | 0 | 637 |
| qwen2.5:3b (local) | base² | 0,06 (0,04–0,09) | 0,06 | 0,05 | 0,05 | `chunk6k` 0,04 | 0,08 | 1,00 | 0,97 | 0,39 | 0 | 545 |
| llama3.2:3b (local) | nenhuma⁴ | 0,01 (0,00–0,02) | — | 0,03 | — | — | 0,03 | 0,70 | 0,33 | 0,24 | 0 | 897 |
| gemma3:4b (local) | nenhuma⁴ | 0,00 (0,00–0,00) | — | 0,00 | — | — | 0,00 | 0,60 | 0,26 | 0,16 | 0 | 358 |
| qwen2.5:0.5b (local) | nenhuma⁴ | 0,00 (0,00–0,01) | — | 0,00 | — | — | 0,00 | 0,80 | 0,68 | 0,24 | 0 | 369 |

¹ Preço do 3.6-flash não está na tabela do estudo QuemPUC (não verificado). ² Locais e Gemma via API não comportam o
prompt verbatim (~40k tokens; GPU de 6 GB → 16k de contexto; API de Gemma 4 = nível gratuito, 16k tokens de entrada
por minuto): o "padrão" deles é a **base** = contrato em pedaços de 8000 car. + exemplo cortado em 6000 car. + 1 parte
(cobertura do verbatim = 0, não executado). ³ Na rodada do protocolo, 26 de 91 itens do gemma-4-31b falharam com HTTP 500/503 do
servidor gratuito; a cobertura 1,00 veio de reexecuções posteriores (5 passadas). ⁴ Nenhuma configuração atingiu cobertura ≥ 0,90 na afinação (critério pré-registrado);
linha = base. Para o qwen2.5:0.5b, a configuração escolhida do gemma4:e4b (`think`) não existe (o modelo não pensa;
HTTP 400), então ele ficou só com a base. ⁵ Com a 31b completa, a v1 escolheria `think` (0,13 contra ruído
0,13–0,13); a validação de `think` não foi executada porque a seleção que vale é a da v2.

**Grade completa na afinação** (primária, cobertura, predicados da TBox, tokens de saída por contrato) para os 13
modelos: `resultados/fase2/tabelas_fase2.md`, seção "todas as configurações". Padrões que se repetem:
* `chunk12k` é a modificação que mais ajuda os Gemini fortes (sobe precisão **e** recall sem gerar mais fatos: 2.5-flash
  P 0,09 → 0,24, R 0,44 → 0,67, 74 → 66 fatos). No 2.5-flash-lite ela só reduz predicados inventados (0,80 → 0,95) e
  derruba a cobertura (0,80).
* `extrim15k` (exemplo cortado) piora todos os modelos de API: o exemplo é o que ensina o formato.
* `exdrop` (sem exemplo) é a pior para os locais e para o Gemma: o gemma4:e4b cai a 0,32 de predicados da TBox.
* `think` só ajuda modelos que já sabem a tarefa (3.6-flash, 3.5-flash, gemma4:e4b); no gemma-4-26b ele estoura a saída
  (47k tokens por contrato) e perde cobertura.

## 2. A referência se parece mais com qual modelo? (2.5-flash-lite × 3.6-flash, adendo de 26/10)

| modelo (padrão) | conjunto | F1 específicos vs Antony | metadados F1 | predicados da TBox | fatos/contrato (ref. 54) | `_raw`/contrato (ref. 1,4) | id `contract/1` idêntico ao do Antony |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | afinação (3 rep.) | 0,16 (0,13–0,19) | 0,74 | 0,80 | 71 | 0,8 | 0,73 |
| 2.5-flash-lite | validação | 0,15 | 0,81 | 0,86 | 78 | — | — |
| 3.6-flash | afinação (3 rep.) | 0,25 (0,24–0,26) | 0,90 | 0,97 | 59 | 1,4 | 0,30 |
| 3.6-flash | validação | 0,30 | 0,87 | 1,00 | 55 | — | — |
| (3.1-flash-lite) | afinação | 0,35 | — | 0,80 | 14 | 0,0 | 0,90 |
| (3.5-flash-lite) | afinação | 0,30 | — | 0,98 | 41 | 1,8 | 0,90 |

O 3.6-flash fica mais perto da referência no conteúdo, no volume e no uso de `_raw`; mas a concordância de conteúdo
também mede qualidade (o 3.1-flash-lite e o 3.5-flash-lite ficam ainda mais perto) e a "assinatura" de estilo mais
específica — o id do contrato, que nas referências tem formas peculiares como `contrato_ocs_0048_2022` — bate com a
família 2.5/lite (0,73–0,90) e não com o 3.6 (0,30). **Inconclusivo**: pelo critério do adendo o 2.5-flash-lite
continua a linha de base declarada; ambos estão nas tabelas.

## 3. nb5 — unpacking (3 execuções por modelo; locais fracos 1)

| modelo | válidas | recall conceitos | recall question frames | recall taxonomias | recall níveis | nº conceitos (ref. 8) | evidência literal no texto | US$/execução |
|---|---|---|---|---|---|---|---|---|
| 2.5-flash-lite (base) | 3/3 | 0,88 | 0,97 | 0,44 | 0,68 | 50 | 0,99 | 0,019 |
| 2.5-flash | 2/3 | 0,50 | 1,00 | 0,50 | 0,55 | 6 | 1,00 | 0,059 |
| 3.1-flash-lite | 3/3 | 0,38 | 0,06 | 0,56 | 0,20 | 3 | 1,00 | 0,005 |
| 3.5-flash-lite | 3/3 | 0,42 | 1,00 | 0,44 | 0,16 | 3 | 0,94 | 0,013 |
| 3.5-flash | 3/3 | 0,50 | 1,00 | 0,33 | 0,67 | 7 | 0,97 | 0,089 |
| 3.6-flash | 3/3 | 0,50 | 1,00 | 0,33 | 0,67 | 6 | 0,97 | n/v |
| gemma-4-31b (API) | 3/3 | 0,50 | 0,27 | 0,33 | 0,13 | 4 | 0,88 | 0 |
| gemma-4-26b-a4b (API) | 3/3 | 0,50 | 0,00 | 0,56 | 0,23 | 5 | 1,00 | 0 |
| gemma4:e4b (local) | 3/3 | 0,71 | 0,76 | 0,56 | 0,67 | 10 | 0,99 | 0 |
| gemma3:4b (local) | 3/3 | 0,92 | 0,12 | 0,00 | 0,13 | 14 | 0,92 | 0 |
| qwen2.5:3b (local) | 1/1 | 0,25 | 0,82 | 0,00 | 0,13 | 4 | 0,35 | 0 |
| llama3.2:3b (local) | 0/1 | — | — | — | — | — | — | 0 |
| qwen2.5:0.5b (local) | 0/1 | — | — | — | — | — | — | 0 |

Inválida = JSON fora do esquema mesmo após a correção do próprio notebook (falha do modelo, não reexecutada).
O 2.5-flash-lite recupera quase tudo porque extrai muito (50 conceitos); os fortes são econômicos (3–7) e perdem
conceitos; o gemma4:e4b é o melhor equilíbrio; o qwen2.5:3b inventa evidências (só 35% literais).

## 4. nb6 — estrutura do semantic ground (1 execução por modelo, sobre os requisitos do Antony)

| modelo | estrutura exigida pelo prompt | falhou em |
|---|---|---|
| 2.5-flash-lite, 2.5-flash, 3.5-flash-lite, 3.6-flash, gemma-4-31b, gemma-4-26b | passa (11 critérios, 11 QFs) | — |
| gemma4:e4b (local) | passa (5 critérios cobrindo os 11 QFs) | — |
| 3.1-flash-lite | não passa | assinaturas sem âncora; níveis sem `level_rule` |
| 3.5-flash | não passa | critério sem assinatura |
| qwen2.5:3b (local) | não passa | 26 critérios, nenhum QF copiado |
| llama3.2:3b (local) | não passa | Prolog < 95% válido; QFs não copiados |
| gemma3:4b (local) | não passa | 0 critérios |
| qwen2.5:0.5b (local) | não passa | regras com ids de contrato/cláusula (checagem de sanidade do notebook) |

## 5. Como os modelos falham nos contratos (trechos)

1. **Linha de base inventa predicados na continuação.** O prompt da 2ª parte do nb3 não reenvia a TBox; o
   2.5-flash-lite sai do vocabulário congelado. Nas 3 repetições do padrão na afinação: `entity_type(` ×85,
   `matriz_riscos_item(` ×43, `document_content(` ×34, `contract_amendment_metadata(` ×27, `contract_annex(` ×22 —
   predicados que não existem na TBox (por isso 0,80 de predicados da TBox contra 0,95 do Antony).
2. **llama3.2:3b copia o exemplo como se fosse o contrato.** Para o contrato 120/2020 (Art Stars, SAP 4400004258):
   `contract_metadata(contrato_ocs_0048_2022, numero_sap, '4400004974').` — o número e o id são do contrato-exemplo
   (048/2022 TGV) que está no prompt. Referência: `contract_metadata(contrato_ocs_120_2020, numero_sap, '4400004258').`
   Também devolve a TBox (`allowed_fact_type(` ×62) e cria `contract_clausula_fact(`.
3. **Sem exemplo, o gemma4:e4b inventa o formato.** Configuração `exdrop`:
   `contract_clause_fact(c1, cl1, 'direito_equilibrio', 'CONTRATADO', c1).` — ids sintéticos, o valor virou o nome da
   parte e o 5º argumento repete o contrato; 0,32 de predicados da TBox e F1 0,01.
4. **gemma3:4b ecoa o esquema.** Saída típica: `contract('$OCS_0048_2022').` e
   `contract_clause('$CLÁUSULA PRIMEIRA – OBJETO').` (aridade 1 em vez de 4, id do exemplo), seguidos da TBox inteira
   (`:- module(koa_tbox, …)`, `allowed_fact_type(` ×62). Nenhum fato de cláusula utilizável.
5. **O modelo terso acerta mais o que diz.** O 3.1-flash-lite gera só ~14 fatos por contrato (2,5k tokens de saída
   contra 15k da linha de base) e tem a maior F1 específica no padrão (0,32–0,35): na métrica, cobrir menos com mais
   precisão vence extrair tudo — um viés da referência a ter em mente ao ler a tabela.

## 6. Incidentes e o que eles afetam

* **Gemma 4 via API** é só de nível gratuito (16k tokens de entrada/min): o padrão verbatim é impossível; ritmo
  proativo; gemma-4-31b com 26/91 itens perdidos por HTTP 500/503 na rodada do protocolo; completados depois em 5 passadas
  de reexecução (29–30/10), sem mudar a escolha v2 (base, por inércia). Em 30/10 a API passou o dia em 503 "high
  demand"; a validação do vice `temp02` e a combinação `temp02+think` só terminaram em 31/10 (9/10 e 10/10),
  sem mudar a escolha.
* **gemini-3.6-flash**: 503 "high demand" em série em 26/10 (~11:53 → ~14:15) e depois o **limite mensal de gasto**
  do projeto (125 chamadas com 429 até a autora pôr crédito, ~17:45). Itens afetados (9 contratos em 2 execuções)
  reexecutados inteiros antes da seleção; com isso a escolha do 3.6 mudou de `think` para `chunk12k`.
* **Achado de avaliação**: o `_call_gemini` verbatim do nb3 devolve `""` após 5 tentativas em 429 — um pedaço perdido
  virava "sucesso parcial". Agora item com chamada perdida é falha de infraestrutura e é refeito inteiro; varredura de
  todas as execuções: só as duas do 3.6 tinham perdido pedaços.
* **Leitor Prolog**: `');` no fim da linha (8 das 66 referências) fazia sumir 2 fatos; corrigido e tudo reavaliado
  offline — nenhuma decisão de seleção mudou.
* GPU ociosa ~3 h (26/10, 07:48–10:45) na troca para a grade reduzida dos locais (espera num processo zumbi); nenhuma
  execução perdida. 2 contratos do gemma4:e4b excederam 900 s (geração em laço) e contam como não cobertos.
* **Métrica v2 (28/10)**: correção pós-hoc da primária (granularidade), com ancoragem e cópia do exemplo; seleção
  refeita (§0). Dois contratos do qwen2.5:3b `indep` (validação) terminaram em HTTP 500 "token repeat limit" do Ollama
  (laço do modelo): contam como não cobertos.
* Grade reduzida (aprovada antes de começarem): llama3.2:3b e qwen2.5:3b com as variações que mais ajudaram o
  gemma4:e4b (`chunk6k`, `indep`); qwen2.5:0.5b só base.

## 7. Gasto e tempo

| item | valor |
|---|---|
| Chamadas registradas | 6 557 (200 execuções) |
| Gasto com preço conhecido (Gemini 2.5/3.1/3.5) | **US$ 42,29** (US$ 40,89 até 28/10 + US$ 1,40 da v2/exploratório) |
| gemini-3.6-flash (preço não verificado) | 8,30 M tokens de entrada, 1,57 M de saída |
| Gemma 4 via API | gratuito (26b: 5,7 M de entrada / 2,3 M de saída; 31b: 3,6 M / 1,6 M) |
| GPU local (GTX 980 Ti, 100% VRAM) | 72,8 h (53,7 h na grade + 19,1 h no exploratório e na validação v2) |
| Custo por contrato, config. escolhida v2 (validação) | 3.1-flash-lite 0,013; 2.5-flash-lite 0,020; 3.5-flash-lite 0,062; 2.5-flash 0,082; 3.5-flash 0,306 US$ |

**Limitações**: nb4/nb4r fora do escopo (o notebook gerador das saídas COM_UFO não está no material); a referência
veio de um modelo 2.0 aposentado (ou de um 3.6, §2); o exemplo do nb3 é um substituto (SEM_UFO 048); a métrica primária
favorece saídas curtas e precisas (ex. 5).
