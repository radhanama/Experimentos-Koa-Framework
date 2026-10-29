# Fase 2 — protocolo pré-registrado (KOA/BNDES: modelos menores no onboarding)

_Fixado em 25/10/2026, ANTES de qualquer execução de afinação ou validação. A única execução anterior é
um piloto de tempo/encaixe (§8) num contrato fora dos dois conjuntos, sem uso na seleção. Mudanças posteriores
ficam registradas em §10 com data e motivo._

Código: `~/projects/koa-bndes/framework` (`koa/notebook_port/`, orquestrador `fase2.py`); execução em
máquina local; resultados em `resultados/fase2/<run>/`. Mesmo protocolo do estudo QuemPUC: afinação por modelo,
ruído por modelo, critério fixado antes, inércia do padrão, validação num conjunto disjunto.

## 1. Etapas

* **nb3 — onboarding texto → ABox** (principal). Prompt verbatim do notebook 3 do Antony, com a TBox
  congelada, o exemplo (substituto: SEM_UFO 048) e o contrato.
* **nb5 — unpacking** (secundária), sobre o único objetivo de decisão (`KOA_user_information_needs_gseg.txt`).
* **nb6 — semantic ground**: só como checagem de estrutura (passa/não passa), sobre os requisitos do Antony.
* nb4/nb4r ficam **fora** (o notebook gerador das saídas COM_UFO não está no material); citado como limitação.

## 2. Amostras (fixas)

Elegíveis: contratos com `.txt` e SEM_UFO de referência **sintaticamente válido** (sem erro nem rabo não
terminado), excluindo o 048 (exemplo do prompt), as colisões de id (027/2024 ×2, 159/2021 ×2) e o
134/2023 (id errado) → **46 contratos**. Ordenados por `sha1("koa-fase2|" + nome)`: os 10 primeiros são a
**afinação**, os 10 seguintes a **validação** (`cli.CONTRACT_SETS["tuning10"|"validation10"]`).

* Afinação: 023/2024 Soluti; 028/2022 Telsinc; 050/2021 IBM; 051/2024 Certisign; 112/2021 Oi; 113/2021 Algar;
  118/2022 Algar 0800; 120/2020 Art Stars; 150/2020 BRQ; 225/2024 Logicallis.
* Validação: 011/2022 Zoom; 011/2023 Multiplus; 012/2022 VS Data; 026/2024 Soluti; 046/2024 Sensedia;
  065/2021 Softon; 190/2020 DB3; 200/2020 ESEC; 218/2023 Lotus; 259/2020 Mundivox.
* nb5/nb6: a "amostra" são repetições (nb5: 3 por modelo; nb6: 1 por modelo).

## 3. Métricas (sem juiz LLM; `koa/notebook_port/evaluate.py`)

**nb3, por contrato, contra a SEM_UFO do Antony:**
* **Primária: F1 dos fatos específicos do contrato** (`clause_facts_value_specific.f1`): fatos de cláusula
  pareados 1-para-1 dentro da mesma cláusula (ordinal) por Jaccard de tokens ≥ 0,5, excluídos os valores de
  boilerplate (valor normalizado presente em ≥ 3 das 66 SEM_UFO). Piso entre contratos: 0,10.
* **Cobertura**: contrato com execução ok **e** `valid_ratio` ≥ 0,90 **e** ≥ 1 `contract_clause`. Contrato
  não coberto entra com **F1 = 0** nas médias.
* Taxa de predicados da TBox (`tbox_predicates_share.hyp`; 1 − taxa de predicados inventados); F1 de
  metadados; F1 de metadados específicos; tokens de entrada/saída/raciocínio; latência (s de LLM por
  contrato); custo em US$ (tabela de preços do estudo QuemPUC: 2.5-flash-lite 0,10/0,40; 2.5-flash 0,30/2,50;
  3.1-flash-lite 0,25/1,50; 3.5-flash-lite 0,30/2,50; 3.5-flash 1,50/9,00 US$/M; Gemma via API e locais = 0).
* **Secundária: concordância com o núcleo dos fortes** (`cli core`): fatos específicos presentes (mesmo
  pareamento) em ≥ 2 de 3 execuções fortes do mesmo contrato — **gemini-2.5-flash, gemini-3.5-flash e
  gemma-4-31b-it; padrão r1 dos dois Gemini e base r1 do Gemma (§8)** — e F1 do modelo contra esse núcleo. Motivo: a
  referência do Antony veio de um modelo 2.0 aposentado.

**nb5** (contra `KOA_semantic_requirements_extracted.json`): recall de conceitos, question frames e
taxonomias (Jaccard ≥ 0,5 / 0,6 / 0,5); nº de conceitos (verbosidade); validade (execução ok = JSON válido
no esquema após a correção do notebook); fração de evidências literais no texto.

**nb6**: passa se `valid_ratio` ≥ 0,95, cada question frame em exatamente 1 critério, todo critério com
assinatura, todas as assinaturas ancoradas e (se houver níveis) ≥ 1 `level_rule` por nível (= o que o prompt exige).

## 4. Modelos

API (chave paga, chave paga no ambiente): **gemini-2.5-flash-lite** (substituto do 2.0-flash-lite do
Antony = linha de base de "produção"), gemini-2.5-flash, gemini-3.1-flash-lite, gemini-3.5-flash-lite,
gemini-3.5-flash, gemma-4-26b-a4b-it, gemma-4-31b-it (ids conferidos na API em 25/10; nenhuma substituição).
Locais (Ollama em máquina local, GTX 980 Ti 6 GB, **só GPU**: 100% em VRAM + ≥ 8 tok/s; num_ctx 16k→12k→8k;
modelo que não cabe é pulado): gemma4:e4b, gemma3:4b, llama3.2:3b, qwen2.5:3b-instruct-q8_0, qwen2.5:0.5b.

## 5. Configurações (nb3)

**API — padrão = notebook verbatim**: exemplo inteiro, 2 partes (continuação), saída ≤ 8192 tokens,
raciocínio mínimo (como os modelos 2.0; Gemma 4 via API: `thinkingLevel minimal` = sem raciocínio),
temperatura padrão da API. Variações, uma de cada vez em relação ao padrão:

| nome | mudança |
|---|---|
| `chunk12k` | contrato em pedaços de ≤ 12 000 car. (por parágrafo), 1 prompt por pedaço, 1 parte por pedaço |
| `extrim15k` | exemplo cortado nos primeiros 15 000 car. (em fato completo) |
| `indep` | frase "cada cláusula é um item independente" nas regras |
| `think` | raciocínio `low` (Gemma 4 via API: raciocínio padrão do modelo, ligado) |
| `temp02` | temperatura 0,2 |

`short_ids` não se aplica ao nb3 (os ids são gerados pelo modelo, não dados no prompt).

**Locais e Gemma 4 via API — o padrão verbatim não cabe** (o prompt do nb3 tem ~40 mil tokens; 16k é o maior contexto que cabe
na GPU; a API de Gemma 4 limita a 16k tokens de entrada por minuto): registrado como cobertura 0 sem executar. A **base local** é a menor mudança que cabe:
`chunk_chars=8000, example=trim:6000, max_parts=1`, saída ≤ 6144 tokens, sem raciocínio. Variações sobre a
base: `chunk6k` (pedaços de 6000), `exdrop` (sem exemplo), `indep`, `temp02`, `think` (só gemma4:e4b, que pensa).
A calibração dos locais **inclui** a base (é o que os faz caber) e é relatada assim.

## 6. Procedimento por modelo

1. **Ruído**: padrão (API Gemini) ou base (locais e Gemma via API) 3 vezes na afinação (r1, r2, r3). Faixa de ruído = [mín, máx] da
   média da métrica primária entre as 3 repetições.
2. **Triagem**: cada variação 1 vez na afinação.
3. **Refino**: se ≥ 2 variações tiverem média acima da média do padrão, roda 1 vez a combinação das 2 melhores
   (ex.: `chunk12k+indep`).
4. **Critério de seleção (pré-registrado)**: entre as configurações com cobertura ≥ 0,90, maximizar a métrica
   primária; empates (diferença dentro da faixa de ruído do próprio modelo) desempatados pela taxa de
   predicados da TBox e depois pelos tokens de saída. **Inércia**: o padrão fica, salvo se o vencedor superar o
   **máximo** da faixa de ruído do padrão. Vice = 2ª colocada pelo mesmo critério.
5. **Validação**: vencedor, vice e padrão, 1 vez cada, no conjunto de validação. Relatar ambos os conjuntos.
6. Núcleo dos fortes: o padrão r1 dos 3 fortes na afinação e na validação (já incluídos acima).

nb5: padrão (verbatim, sem teto de saída nos API; locais com num_predict 8192) 3 vezes por modelo.
nb6: padrão 1 vez por modelo (API e locais que caibam).

## 7. Execução e custo

Jobs como unidades `systemd --user` (sobrevivem a quedas de ssh), retomáveis (`--resume`). No máximo uma
carga de API pesada + uma carga local de GPU ao mesmo tempo; um modelo local por vez. Ordem: linha de base
(2.5-flash-lite) e fortes primeiro (núcleo), depois os demais API; locais em paralelo na GPU.

## 8. Piloto (só tempo/encaixe; contrato 043/2021, fora dos conjuntos)

Resultados do piloto (não usados na seleção):
* **gemini-3.5-flash, padrão**: 2 chamadas, 42,5k tokens de entrada / 11,3k de saída, 122 s, US$ 0,17 por
  contrato; Prolog válido. → API no padrão: ~1–2 min e US$ 0,01–0,17 por contrato.
* **gemma-4-31b-it via API, padrão**: **impossível** — a API de Gemma 4 é só de nível gratuito, com limite de
  **16 000 tokens de entrada por minuto por modelo**; o prompt verbatim (~40k tokens) recebe 429 sempre.
  → os dois Gemma via API usam a **mesma tabela de configurações dos locais** (base com pedaços de 8000 car. e
  exemplo cortado em 6000; prompt ~6k tokens), com ritmo proativo abaixo de 15k tokens/min. O "padrão
  verbatim" deles é registrado como cobertura 0 sem executar, igual aos locais, e o núcleo dos fortes usa a
  **base** do gemma-4-31b (r1).
* **gemma4:e4b local, base**: 16k de contexto, 100% em VRAM, 54 tok/s; 6 pedaços de ~6k tokens de prompt,
  nenhum truncado, nenhum `MAX_TOKENS`; **~6 min por contrato** (≈1 h por execução de 10 contratos).
* Ordem dos locais na GPU (por prioridade, se o tempo apertar): gemma4:e4b, qwen2.5:3b-instruct-q8_0,
  llama3.2:3b, gemma3:4b, qwen2.5:0.5b.

## 9. O que vai para o artigo

Por modelo: padrão × calibrado na afinação e na validação (primária, núcleo, cobertura, predicados
inventados, metadados, faixa de ruído), configuração escolhida, custo e latência por contrato; tabela do nb5;
nb6 passa/não passa; 3–5 exemplos de falha com trechos; gasto total.

## 10. Registro de mudanças

* **26/10/2026 — `gemini-3.6-flash` incluído na lista de modelos API** (mesmo protocolo: padrão ×3 na
  afinação, padrão na validação, 5 variações, refino, validação do vencedor/vice, nb5 ×3, nb6 ×1), na fila
  depois dos demais Gemini, sem interromper execuções em andamento. Motivo: o modelo por trás das saídas de
  referência do Antony é incerto — os notebooks usam `gemini-2.0-flash-lite` por padrão (nunca sobrescrito no
  nb3), mas a tese (§5.5.1) diz "The current implementation employs models from the Gemini 3.6 family", e os
  arquivos de saída não registram o modelo. O relatório mostra a concordância com a referência de
  `2.5-flash-lite` e de `3.6-flash` lado a lado; `2.5-flash-lite` continua a linha de base declarada, salvo se
  `3.6-flash` ficar claramente mais perto da referência (acima da faixa de ruído do 2.5-flash-lite).
  Preço do 3.6-flash não está na tabela do estudo QuemPUC: custo relatado em tokens, US$ marcado "não verificado".
* **26/10/2026 — correção do leitor Prolog (avaliação; nenhuma execução refeita).** Achado na validação manual:
  8 das 66 SEM_UFO de referência (011/2022, 028/2022, 046/2021, 136/2020, 159/2021 AVP, 218/2023, 225/2024,
  321/2023) têm fatos terminados em `');` em vez de `').`; o leitor juntava esse fato e o seguinte num termo
  `;/2` válido (erros = 0) e os dois sumiam calados — na referência e, potencialmente, nas saídas dos modelos.
  Atinge a afinação (028/2022, 225/2024) e a validação (011/2022, 218/2023). Correção (commit 1610cd5): `);` no
  fim da linha, fora de regra, encerra o fato e conta como erro de sintaxe **reparado** (`repaired_semicolon`),
  igual para referência e modelos; teste novo. Todas as execuções já concluídas foram reavaliadas offline
  (`analise_ANTES/DEPOIS_fix_ponto_virgula.json`): médias mudam ≤ 0,001 e **nenhuma decisão de seleção mudou**
  (vencedores, vices, combos de refino e faixas de ruído iguais). Os conjuntos continuam os fixados em §2
  (esses arquivos já tinham erros = 0 antes, logo a elegibilidade não muda).
* **26/10/2026 — erros de infraestrutura.** Itens que falham com HTTP 5xx depois de todas as retentativas do
  cliente (visto só no gemma-4-31b-it via API: "Internal error", 5 itens até agora) são reexecutados **uma vez**
  (`--resume`) ao fim da fila do modelo, antes da seleção; se falharem de novo, contam como não cobertos.
  Falhas de saída do modelo (ex.: JSON inválido após a correção do nb5) não são reexecutadas. Vale para todos os modelos.
* **26/10/2026 — grade reduzida para os locais ainda não iniciados.** Motivo: tempo de GPU; decidido antes de
  esses modelos começarem (aprovado pela autora). gemma4:e4b: inalterado (termina como planejado).
  gemma3:4b: grade completa (empatou com o gemma4:e4b no estudo QuemPUC). llama3.2:3b e
  qwen2.5:3b-instruct-q8_0: base ×3 + só as 2–3 variações que mais ajudaram o gemma4:e4b na afinação pela métrica
  primária (as acima da média da base, da melhor para a pior, até 3; se menos de 2 ajudaram, as 2 melhores; `think`
  excluído), escolhidas automaticamente ao fim do gemma4:e4b (`fase2 vars-from`; a lista efetiva fica no log
  `q_local3.log`, linha `VARS_FROM_E4B=`) + combo/seleção + validação do vencedor e do vice. qwen2.5:0.5b: base ×3 +
  a configuração escolhida do gemma4:e4b, 1 vez cada na afinação; valida só a melhor das duas (piso de capacidade).
  nb5/nb6 dos locais fracos (llama3.2:3b, qwen2.5:3b, qwen2.5:0.5b): 1 repetição. Troca feita numa fronteira:
  nenhuma execução em andamento foi interrompida (a fila antiga foi congelada e encerrada depois do fim do processo
  do gemma4:e4b).
* **26/10/2026 (tarde) — indisponibilidade do gemini-3.6-flash.** A API devolveu 503 "high demand" em série
  (a partir de ~11:53, execução `chunk12k` da afinação, contrato 225/2024). Mudança só de infraestrutura (não
  altera o que o modelo recebe): cada chamada desiste depois de 15 min de 5xx/429 (antes: 8 tentativas por
  chamada, sem teto de tempo por contrato) e cada chamada passa a registrar a hora de início (`ts`) para
  localizar janelas de indisponibilidade (commit 325e331; vale para processos iniciados depois). Pela regra de
  erros de infraestrutura acima, os itens do 3.6-flash que falharem por 5xx são reexecutados uma vez antes da
  seleção; como a fila do 3.6 já roda `finish` logo após a triagem, depois dela rodo `--resume` nas execuções
  do 3.6 e `finish` de novo (refaz a seleção e valida o vencedor se ele mudar). O relatório informa a janela de
  indisponibilidade e quantos itens do 3.6 dependeram de reexecução.
* **26/10/2026 (17:45) — limite mensal de gasto do projeto pago.** 125 chamadas falharam com HTTP 429 "Your
  project has exceeded its monthly spending cap", todas do gemini-3.6-flash (`chunk12k` afinação: 90 de 115
  chamadas; `extrim15k` afinação: 35 de 46). A autora adicionou crédito; o 3.6-flash voltou a responder.
  **Achado de avaliação:** o `_call_gemini` do nb3 (verbatim) faz 5 tentativas em 429 e depois devolve `""` sem
  erro — um pedaço/parte perdido virava um contrato "ok" com sucesso parcial. Correções (commit 4e3d563):
  (1) item nb3 com qualquer chamada perdida (com erro e sem resposta posterior ao mesmo prompt dentro do item) é
  falha de infraestrutura, refeito **inteiro** no `--resume`, nunca pontuado parcialmente; (2) 429 de limite de
  gasto/cota de faturamento (sem id de cota por minuto ou por dia) vira **pausa bloqueante** do modelo, com alerta
  em `logs/ALERTA_cota_<modelo>.txt` e sonda a cada 10 min, sem gastar retentativas nem registrar falha.
  Varredura retroativa (`tools/marcar_chamadas_perdidas.py`) em todas as execuções de nb3: só as duas do 3.6-flash
  perderam chamadas (9 contratos: 113, 118, 120, 150, 225 no `chunk12k`; 023, 028, 050, 051 no `extrim15k`),
  marcadas como falha e reexecutadas antes da seleção do 3.6. Nenhuma outra execução perdeu pedaços. A
  varredura roda de novo ao fim de cada fila.
* **28/10/2026 — correção de métrica pós-hoc (nb3, primária v2), aprovada pela autora.** Motivo (auditoria):
  a primária v1 casa fatos inteiros por Jaccard ≥ 0,5 e penaliza a granularidade — o Antony põe listas num fato
  (`[a, b, c]` ou "a ; b ; c"), o gemma4:e4b escreve um fato por item e nada casa. **v2**: listas explodidas em
  itens nos dois lados, boilerplate filtrado no nível do item (item presente em ≥ 3 das 66 referências),
  casamento dentro da mesma cláusula por Jaccard ≥ 0,5 **ou** contenção ≥ 0,8 (itens com ≥ 2 tokens), um-para-um
  guloso (`evaluate.items_prf`, commit 231519e). Colunas novas: **ancoragem** (fração dos itens específicos com
  ≥ 3 tokens cujos tokens estão ≥ 80% no .txt do contrato; referência do Antony: 0,996) e **cópia do exemplo**
  (≥ 80% no contrato-exemplo 048 e não no contrato). Pisos entre contratos nos 20 contratos de avaliação: v1 0,052,
  v2 0,033. As 178 execuções foram reavaliadas offline e a seleção refeita com a **mesma regra** (cobertura ≥ 0,90,
  empates no ruído, inércia); a v1 fica nas tabelas. Mudanças de seleção com a v2: **2.5-flash-lite** padrão
  (inércia) → `temp02` (vice `think`); **qwen2.5:3b** base → `indep`; **3.6-flash** vice `think` → `chunk12k+think`;
  demais iguais. Os combos de refino e as validações que a v2 pede e não existiam (2.5-flash-lite `chunk12k+temp02`,
  3.5-flash-lite `chunk12k+think`, validações de `temp02`/`think` do 2.5-flash-lite e `indep` do qwen2.5:3b) foram
  executados com `fase2 finish --metric primary_v2`.
* **28/10/2026 — exploratório `excompact` (pós-hoc, fora da seleção pré-registrada).** Motivo: o exemplo da base dos
  locais (`trim:6000`, começo do arquivo) mostra só 4 das 22 cláusulas e 9 dos 51 tipos de fato. `example=compact`:
  gerado da SEM_UFO 048 — `contract`, metadados, as 22 `contract_clause` (texto encurtado), 1 `contract_clause_fact` por
  tipo (51), preferindo os de valor em lista (15), listas cortadas em 3 itens; ~13,8 mil caracteres (o alvo de 6–7 mil
  é inviável: só os ids repetidos em 73 linhas somam ~8 mil). `excompact+tboxcut`: além disso, a "Ontology Definition"
  passa a ter só as listas `allowed_*` (+ comentário dos fallbacks), sem as assinaturas; **o texto da instrução do
  prompt não muda**. Executado 1× na afinação e 1× na validação para gemma4:e4b, qwen2.5:3b, gemma-4-26b-a4b-it (API,
  grátis) e 2.5-flash-lite (< US$ 1).
