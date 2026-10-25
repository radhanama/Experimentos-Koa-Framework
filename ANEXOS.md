# Anexos — modelos mais fracos no KOA

_Gerado por `gerar_anexos.py` a partir de `prompts/` e `dados/`. Não editar à mão._

## Anexo A — Parâmetros fixos em todos os experimentos

| parâmetro | valor | onde |
|---|---|---|
| temperatura | 0,2 | `koa.features.answer_enhancer.service` (produção) |
| formato da resposta | `responseMimeType: application/json` | idem |
| obras por chamada (lote) | 80, salvo quando o lote é o fator medido | `KOA_ENRICH_BATCH` |
| resumo por obra | cortado em 1.200 caracteres, salvo `resumo:N`/`integral` | `academic_role_extractor.py` |
| candidatos do vocabulário | 30 por embedding (`emb30`) sobre nome + área + títulos (≤ 6.000 car.), com limiar de similaridade — por isso `emb30` rende ~20 | `ontologies.growth.embedding_candidates` |
| mapeamento ao vocabulário | depois da extração, por embedding; o que não casa vira conceito «crescido» | `resolve_or_grow_concepts` |
| papéis aceitos | só os 6 declarados na ontologia; o resto é descartado e contado em `papel_fora` | `semantic_roles.py` |
| tokens | os reais cobrados (`usageMetadata`), inclusive raciocínio, a partir de 24/10/2026 | `modelos_extracao.py` |

## Anexo B — Prompts de extração

O prompt é um JSON com três chaves: `instrucao` (o texto abaixo), `conceitos_da_ontologia` (a lista de candidatos, conforme o modo de vocabulário) e `trabalhos` (uid, título e resumo de cada obra do lote). Exemplo real: professor **Marco Aurelio Cavalcanti Pacheco**, 3 obras. Os prompts inteiros, como foram para a API, estão em `prompts/`.

### B.1 Instrução padrão (a de produção)

```text
O professor 'Marco Aurelio Cavalcanti Pacheco' atua em: Arquitetura de Sistemas de Computação, Hardware, Sistemas de Informação, Inteligência Computacional, Ciência da Computação, Física. Há 3 trabalhos. Para CADA UM, liste os conceitos/métodos/domínios relevantes e o PAPEL de cada um (verbo curto em snake_case, no máximo 3 palavras). Mesmo passados juntos, cada trabalho é INDEPENDENTE — extraia as informações de cada artigo separadamente, pelo seu próprio título/resumo. USE SOMENTE estes papéis semânticos (não invente outros): has_subject_area, propoe, aplica_em, avalia, estende, usa_metodo
Papéis (nome [dimensão de competência CoReO] — significado):
  has_subject_area [knowledge] — Generic mode (VIVO «has subject area»): the production is about the concept — treats it as an object of study — and no finer mode applies. Evidences Knowledge of the concept in the authors. KB: has_subject_area(ProdId, Concept).
  propoe [knowledge] — The production proposes or contributes a new concept, theory or model — creating knowledge. No VIVO, CoReO or CiTO property states this of a work and a concept; the nearest, coreo:wasGeneratedIn, relates a task output to its task.
  aplica_em [skill] — The production applies the concept in a domain, sector or sub-area: the concept is the field (coreo:Field) the authors' skill was exercised in. No VIVO, CoReO or CiTO counterpart.
  avalia [skill] — The production evaluates or critically analyses the concept. CiTO's reviews has the same intent between two works.
  estende [skill] — The production extends or improves an existing concept. CiTO's extends has the same intent between two works.
  usa_metodo [skill] — The production uses the concept as a method, algorithm or technique. CiTO's usesMethodIn has the same intent between two works; in CoReO the concept is the TaskInput used (coreo:wasUsedIn) in the task that generated the production. REGRA CRÍTICA: os conceitos devem ser COERENTES com a área de atuação do professor informada acima — rejeite conceitos de domínios não relacionados a ela, a menos que o título seja explicitamente sobre isso. Use os 'conceitos_da_ontologia' quando forem pertinentes; pode adicionar conceitos canônicos extraídos do título. Para títulos vagos ou genéricos, extraia POUCO mas correto — nunca invente para preencher. O campo 'papel' é apenas o nome do predicado. O JSON de saída DEVE conter uma chave para CADA um dos 3 uids listados em 'trabalhos', sem omitir nenhum; se um trabalho não tiver conceitos extraíveis, inclua o uid com lista vazia []. Retorne SOMENTE JSON (sem texto antes/depois, sem markdown) no formato: {"trabalhos": {"<uid>": [{"conceito":"...","papel":"..."}]}}
```

### B.2 Variantes — o que cada uma troca

Cada variante substitui trechos EXATOS da instrução padrão (se o trecho não for achado, o experimento para com erro, para não rodar um prompt diferente do declarado).

#### `aberto`

- sai: «Use os 'conceitos_da_ontologia' quando forem pertinentes; pode adicionar conceitos canônicos extraídos do título.»
- entra: «Ignore qualquer lista: crie os conceitos com os termos técnicos do próprio trabalho (em inglês); eles serão mapeados ao vocabulário depois.»

<details><summary>instrução completa «aberto»</summary>

```text
O professor 'Marco Aurelio Cavalcanti Pacheco' atua em: Arquitetura de Sistemas de Computação, Hardware, Sistemas de Informação, Inteligência Computacional, Ciência da Computação, Física. Há 3 trabalhos. Para CADA UM, liste os conceitos/métodos/domínios relevantes e o PAPEL de cada um (verbo curto em snake_case, no máximo 3 palavras). Mesmo passados juntos, cada trabalho é INDEPENDENTE — extraia as informações de cada artigo separadamente, pelo seu próprio título/resumo. USE SOMENTE estes papéis semânticos (não invente outros): has_subject_area, propoe, aplica_em, avalia, estende, usa_metodo
Papéis (nome [dimensão de competência CoReO] — significado):
  has_subject_area [knowledge] — Generic mode (VIVO «has subject area»): the production is about the concept — treats it as an object of study — and no finer mode applies. Evidences Knowledge of the concept in the authors. KB: has_subject_area(ProdId, Concept).
  propoe [knowledge] — The production proposes or contributes a new concept, theory or model — creating knowledge. No VIVO, CoReO or CiTO property states this of a work and a concept; the nearest, coreo:wasGeneratedIn, relates a task output to its task.
  aplica_em [skill] — The production applies the concept in a domain, sector or sub-area: the concept is the field (coreo:Field) the authors' skill was exercised in. No VIVO, CoReO or CiTO counterpart.
  avalia [skill] — The production evaluates or critically analyses the concept. CiTO's reviews has the same intent between two works.
  estende [skill] — The production extends or improves an existing concept. CiTO's extends has the same intent between two works.
  usa_metodo [skill] — The production uses the concept as a method, algorithm or technique. CiTO's usesMethodIn has the same intent between two works; in CoReO the concept is the TaskInput used (coreo:wasUsedIn) in the task that generated the production. REGRA CRÍTICA: os conceitos devem ser COERENTES com a área de atuação do professor informada acima — rejeite conceitos de domínios não relacionados a ela, a menos que o título seja explicitamente sobre isso. Ignore qualquer lista: crie os conceitos com os termos técnicos do próprio trabalho (em inglês); eles serão mapeados ao vocabulário depois. Para títulos vagos ou genéricos, extraia POUCO mas correto — nunca invente para preencher. O campo 'papel' é apenas o nome do predicado. O JSON de saída DEVE conter uma chave para CADA um dos 3 uids listados em 'trabalhos', sem omitir nenhum; se um trabalho não tiver conceitos extraíveis, inclua o uid com lista vazia []. Retorne SOMENTE JSON (sem texto antes/depois, sem markdown) no formato: {"trabalhos": {"<uid>": [{"conceito":"...","papel":"..."}]}}
```

</details>

#### `central`

- sai: «Para títulos vagos ou genéricos, extraia POUCO mas correto — nunca invente para preencher.»
- entra: «Para CADA trabalho, o PRIMEIRO item da lista é o conceito CENTRAL — o tema principal de que o trabalho trata; todo trabalho com título tem um, nunca deixe a lista vazia. Depois dele, até 4 conceitos secundários (métodos, domínios de aplicação) só se aparecerem no título/resumo; nunca invente.»

<details><summary>instrução completa «central»</summary>

```text
O professor 'Marco Aurelio Cavalcanti Pacheco' atua em: Arquitetura de Sistemas de Computação, Hardware, Sistemas de Informação, Inteligência Computacional, Ciência da Computação, Física. Há 3 trabalhos. Para CADA UM, liste os conceitos/métodos/domínios relevantes e o PAPEL de cada um (verbo curto em snake_case, no máximo 3 palavras). Mesmo passados juntos, cada trabalho é INDEPENDENTE — extraia as informações de cada artigo separadamente, pelo seu próprio título/resumo. USE SOMENTE estes papéis semânticos (não invente outros): has_subject_area, propoe, aplica_em, avalia, estende, usa_metodo
Papéis (nome [dimensão de competência CoReO] — significado):
  has_subject_area [knowledge] — Generic mode (VIVO «has subject area»): the production is about the concept — treats it as an object of study — and no finer mode applies. Evidences Knowledge of the concept in the authors. KB: has_subject_area(ProdId, Concept).
  propoe [knowledge] — The production proposes or contributes a new concept, theory or model — creating knowledge. No VIVO, CoReO or CiTO property states this of a work and a concept; the nearest, coreo:wasGeneratedIn, relates a task output to its task.
  aplica_em [skill] — The production applies the concept in a domain, sector or sub-area: the concept is the field (coreo:Field) the authors' skill was exercised in. No VIVO, CoReO or CiTO counterpart.
  avalia [skill] — The production evaluates or critically analyses the concept. CiTO's reviews has the same intent between two works.
  estende [skill] — The production extends or improves an existing concept. CiTO's extends has the same intent between two works.
  usa_metodo [skill] — The production uses the concept as a method, algorithm or technique. CiTO's usesMethodIn has the same intent between two works; in CoReO the concept is the TaskInput used (coreo:wasUsedIn) in the task that generated the production. REGRA CRÍTICA: os conceitos devem ser COERENTES com a área de atuação do professor informada acima — rejeite conceitos de domínios não relacionados a ela, a menos que o título seja explicitamente sobre isso. Use os 'conceitos_da_ontologia' quando forem pertinentes; pode adicionar conceitos canônicos extraídos do título. Para CADA trabalho, o PRIMEIRO item da lista é o conceito CENTRAL — o tema principal de que o trabalho trata; todo trabalho com título tem um, nunca deixe a lista vazia. Depois dele, até 4 conceitos secundários (métodos, domínios de aplicação) só se aparecerem no título/resumo; nunca invente. O campo 'papel' é apenas o nome do predicado. O JSON de saída DEVE conter uma chave para CADA um dos 3 uids listados em 'trabalhos', sem omitir nenhum; se um trabalho não tiver conceitos extraíveis, inclua o uid com lista vazia []. Retorne SOMENTE JSON (sem texto antes/depois, sem markdown) no formato: {"trabalhos": {"<uid>": [{"conceito":"...","papel":"..."}]}}
```

</details>

#### `conter`

- sai: «Para títulos vagos ou genéricos, extraia POUCO mas correto — nunca invente para preencher.»
- entra: «Para CADA trabalho, liste de 1 a 3 conceitos, em ORDEM de importância (o primeiro é o tema central); todo trabalho com título tem pelo menos um.»
- sai: «Use os 'conceitos_da_ontologia' quando forem pertinentes; pode adicionar conceitos canônicos extraídos do título.»
- entra: «Use um item de 'conceitos_da_ontologia' SÓ se o próprio título/resumo tratar dele; senão, use o termo técnico do texto. Não acrescente conceitos da lista que o trabalho não menciona.»

<details><summary>instrução completa «conter»</summary>

```text
O professor 'Marco Aurelio Cavalcanti Pacheco' atua em: Arquitetura de Sistemas de Computação, Hardware, Sistemas de Informação, Inteligência Computacional, Ciência da Computação, Física. Há 3 trabalhos. Para CADA UM, liste os conceitos/métodos/domínios relevantes e o PAPEL de cada um (verbo curto em snake_case, no máximo 3 palavras). Mesmo passados juntos, cada trabalho é INDEPENDENTE — extraia as informações de cada artigo separadamente, pelo seu próprio título/resumo. USE SOMENTE estes papéis semânticos (não invente outros): has_subject_area, propoe, aplica_em, avalia, estende, usa_metodo
Papéis (nome [dimensão de competência CoReO] — significado):
  has_subject_area [knowledge] — Generic mode (VIVO «has subject area»): the production is about the concept — treats it as an object of study — and no finer mode applies. Evidences Knowledge of the concept in the authors. KB: has_subject_area(ProdId, Concept).
  propoe [knowledge] — The production proposes or contributes a new concept, theory or model — creating knowledge. No VIVO, CoReO or CiTO property states this of a work and a concept; the nearest, coreo:wasGeneratedIn, relates a task output to its task.
  aplica_em [skill] — The production applies the concept in a domain, sector or sub-area: the concept is the field (coreo:Field) the authors' skill was exercised in. No VIVO, CoReO or CiTO counterpart.
  avalia [skill] — The production evaluates or critically analyses the concept. CiTO's reviews has the same intent between two works.
  estende [skill] — The production extends or improves an existing concept. CiTO's extends has the same intent between two works.
  usa_metodo [skill] — The production uses the concept as a method, algorithm or technique. CiTO's usesMethodIn has the same intent between two works; in CoReO the concept is the TaskInput used (coreo:wasUsedIn) in the task that generated the production. REGRA CRÍTICA: os conceitos devem ser COERENTES com a área de atuação do professor informada acima — rejeite conceitos de domínios não relacionados a ela, a menos que o título seja explicitamente sobre isso. Use um item de 'conceitos_da_ontologia' SÓ se o próprio título/resumo tratar dele; senão, use o termo técnico do texto. Não acrescente conceitos da lista que o trabalho não menciona. Para CADA trabalho, liste de 1 a 3 conceitos, em ORDEM de importância (o primeiro é o tema central); todo trabalho com título tem pelo menos um. O campo 'papel' é apenas o nome do predicado. O JSON de saída DEVE conter uma chave para CADA um dos 3 uids listados em 'trabalhos', sem omitir nenhum; se um trabalho não tiver conceitos extraíveis, inclua o uid com lista vazia []. Retorne SOMENTE JSON (sem texto antes/depois, sem markdown) no formato: {"trabalhos": {"<uid>": [{"conceito":"...","papel":"..."}]}}
```

</details>

#### `fechado`

- sai: «Use os 'conceitos_da_ontologia' quando forem pertinentes; pode adicionar conceitos canônicos extraídos do título.»
- entra: «Use SOMENTE conceitos da lista 'conceitos_da_ontologia', com a grafia dela; não crie conceito fora da lista. Se nenhum item servir, devolva o uid com lista vazia [].»

<details><summary>instrução completa «fechado»</summary>

```text
O professor 'Marco Aurelio Cavalcanti Pacheco' atua em: Arquitetura de Sistemas de Computação, Hardware, Sistemas de Informação, Inteligência Computacional, Ciência da Computação, Física. Há 3 trabalhos. Para CADA UM, liste os conceitos/métodos/domínios relevantes e o PAPEL de cada um (verbo curto em snake_case, no máximo 3 palavras). Mesmo passados juntos, cada trabalho é INDEPENDENTE — extraia as informações de cada artigo separadamente, pelo seu próprio título/resumo. USE SOMENTE estes papéis semânticos (não invente outros): has_subject_area, propoe, aplica_em, avalia, estende, usa_metodo
Papéis (nome [dimensão de competência CoReO] — significado):
  has_subject_area [knowledge] — Generic mode (VIVO «has subject area»): the production is about the concept — treats it as an object of study — and no finer mode applies. Evidences Knowledge of the concept in the authors. KB: has_subject_area(ProdId, Concept).
  propoe [knowledge] — The production proposes or contributes a new concept, theory or model — creating knowledge. No VIVO, CoReO or CiTO property states this of a work and a concept; the nearest, coreo:wasGeneratedIn, relates a task output to its task.
  aplica_em [skill] — The production applies the concept in a domain, sector or sub-area: the concept is the field (coreo:Field) the authors' skill was exercised in. No VIVO, CoReO or CiTO counterpart.
  avalia [skill] — The production evaluates or critically analyses the concept. CiTO's reviews has the same intent between two works.
  estende [skill] — The production extends or improves an existing concept. CiTO's extends has the same intent between two works.
  usa_metodo [skill] — The production uses the concept as a method, algorithm or technique. CiTO's usesMethodIn has the same intent between two works; in CoReO the concept is the TaskInput used (coreo:wasUsedIn) in the task that generated the production. REGRA CRÍTICA: os conceitos devem ser COERENTES com a área de atuação do professor informada acima — rejeite conceitos de domínios não relacionados a ela, a menos que o título seja explicitamente sobre isso. Use SOMENTE conceitos da lista 'conceitos_da_ontologia', com a grafia dela; não crie conceito fora da lista. Se nenhum item servir, devolva o uid com lista vazia []. Para títulos vagos ou genéricos, extraia POUCO mas correto — nunca invente para preencher. O campo 'papel' é apenas o nome do predicado. O JSON de saída DEVE conter uma chave para CADA um dos 3 uids listados em 'trabalhos', sem omitir nenhum; se um trabalho não tiver conceitos extraíveis, inclua o uid com lista vazia []. Retorne SOMENTE JSON (sem texto antes/depois, sem markdown) no formato: {"trabalhos": {"<uid>": [{"conceito":"...","papel":"..."}]}}
```

</details>

#### `literal`

- sai: «Para títulos vagos ou genéricos, extraia POUCO mas correto — nunca invente para preencher.»
- entra: «Para CADA trabalho, o PRIMEIRO item da lista é o conceito CENTRAL — o tema principal de que o trabalho trata; todo trabalho com título tem um, nunca deixe a lista vazia. Depois dele, até 4 conceitos secundários (métodos, domínios de aplicação) só se aparecerem no título/resumo; nunca invente.»
- sai: «Use os 'conceitos_da_ontologia' quando forem pertinentes; pode adicionar conceitos canônicos extraídos do título.»
- entra: «Use termos técnicos como aparecem no próprio título/resumo (em inglês), sem trocar por sinônimos de lista.»

<details><summary>instrução completa «literal»</summary>

```text
O professor 'Marco Aurelio Cavalcanti Pacheco' atua em: Arquitetura de Sistemas de Computação, Hardware, Sistemas de Informação, Inteligência Computacional, Ciência da Computação, Física. Há 3 trabalhos. Para CADA UM, liste os conceitos/métodos/domínios relevantes e o PAPEL de cada um (verbo curto em snake_case, no máximo 3 palavras). Mesmo passados juntos, cada trabalho é INDEPENDENTE — extraia as informações de cada artigo separadamente, pelo seu próprio título/resumo. USE SOMENTE estes papéis semânticos (não invente outros): has_subject_area, propoe, aplica_em, avalia, estende, usa_metodo
Papéis (nome [dimensão de competência CoReO] — significado):
  has_subject_area [knowledge] — Generic mode (VIVO «has subject area»): the production is about the concept — treats it as an object of study — and no finer mode applies. Evidences Knowledge of the concept in the authors. KB: has_subject_area(ProdId, Concept).
  propoe [knowledge] — The production proposes or contributes a new concept, theory or model — creating knowledge. No VIVO, CoReO or CiTO property states this of a work and a concept; the nearest, coreo:wasGeneratedIn, relates a task output to its task.
  aplica_em [skill] — The production applies the concept in a domain, sector or sub-area: the concept is the field (coreo:Field) the authors' skill was exercised in. No VIVO, CoReO or CiTO counterpart.
  avalia [skill] — The production evaluates or critically analyses the concept. CiTO's reviews has the same intent between two works.
  estende [skill] — The production extends or improves an existing concept. CiTO's extends has the same intent between two works.
  usa_metodo [skill] — The production uses the concept as a method, algorithm or technique. CiTO's usesMethodIn has the same intent between two works; in CoReO the concept is the TaskInput used (coreo:wasUsedIn) in the task that generated the production. REGRA CRÍTICA: os conceitos devem ser COERENTES com a área de atuação do professor informada acima — rejeite conceitos de domínios não relacionados a ela, a menos que o título seja explicitamente sobre isso. Use termos técnicos como aparecem no próprio título/resumo (em inglês), sem trocar por sinônimos de lista. Para CADA trabalho, o PRIMEIRO item da lista é o conceito CENTRAL — o tema principal de que o trabalho trata; todo trabalho com título tem um, nunca deixe a lista vazia. Depois dele, até 4 conceitos secundários (métodos, domínios de aplicação) só se aparecerem no título/resumo; nunca invente. O campo 'papel' é apenas o nome do predicado. O JSON de saída DEVE conter uma chave para CADA um dos 3 uids listados em 'trabalhos', sem omitir nenhum; se um trabalho não tiver conceitos extraíveis, inclua o uid com lista vazia []. Retorne SOMENTE JSON (sem texto antes/depois, sem markdown) no formato: {"trabalhos": {"<uid>": [{"conceito":"...","papel":"..."}]}}
```

</details>

#### `separado`

- sai: «Para títulos vagos ou genéricos, extraia POUCO mas correto — nunca invente para preencher.»
- entra: «Cada trabalho é DIFERENTE: dê a CADA um os conceitos do SEU PRÓPRIO título/resumo; o primeiro item é o tema central DAQUELE trabalho. Nunca ponha num trabalho conceitos de outro, nunca repita a mesma lista em trabalhos diferentes.»

<details><summary>instrução completa «separado»</summary>

```text
O professor 'Marco Aurelio Cavalcanti Pacheco' atua em: Arquitetura de Sistemas de Computação, Hardware, Sistemas de Informação, Inteligência Computacional, Ciência da Computação, Física. Há 3 trabalhos. Para CADA UM, liste os conceitos/métodos/domínios relevantes e o PAPEL de cada um (verbo curto em snake_case, no máximo 3 palavras). Mesmo passados juntos, cada trabalho é INDEPENDENTE — extraia as informações de cada artigo separadamente, pelo seu próprio título/resumo. USE SOMENTE estes papéis semânticos (não invente outros): has_subject_area, propoe, aplica_em, avalia, estende, usa_metodo
Papéis (nome [dimensão de competência CoReO] — significado):
  has_subject_area [knowledge] — Generic mode (VIVO «has subject area»): the production is about the concept — treats it as an object of study — and no finer mode applies. Evidences Knowledge of the concept in the authors. KB: has_subject_area(ProdId, Concept).
  propoe [knowledge] — The production proposes or contributes a new concept, theory or model — creating knowledge. No VIVO, CoReO or CiTO property states this of a work and a concept; the nearest, coreo:wasGeneratedIn, relates a task output to its task.
  aplica_em [skill] — The production applies the concept in a domain, sector or sub-area: the concept is the field (coreo:Field) the authors' skill was exercised in. No VIVO, CoReO or CiTO counterpart.
  avalia [skill] — The production evaluates or critically analyses the concept. CiTO's reviews has the same intent between two works.
  estende [skill] — The production extends or improves an existing concept. CiTO's extends has the same intent between two works.
  usa_metodo [skill] — The production uses the concept as a method, algorithm or technique. CiTO's usesMethodIn has the same intent between two works; in CoReO the concept is the TaskInput used (coreo:wasUsedIn) in the task that generated the production. REGRA CRÍTICA: os conceitos devem ser COERENTES com a área de atuação do professor informada acima — rejeite conceitos de domínios não relacionados a ela, a menos que o título seja explicitamente sobre isso. Use os 'conceitos_da_ontologia' quando forem pertinentes; pode adicionar conceitos canônicos extraídos do título. Cada trabalho é DIFERENTE: dê a CADA um os conceitos do SEU PRÓPRIO título/resumo; o primeiro item é o tema central DAQUELE trabalho. Nunca ponha num trabalho conceitos de outro, nunca repita a mesma lista em trabalhos diferentes. O campo 'papel' é apenas o nome do predicado. O JSON de saída DEVE conter uma chave para CADA um dos 3 uids listados em 'trabalhos', sem omitir nenhum; se um trabalho não tiver conceitos extraíveis, inclua o uid com lista vazia []. Retorne SOMENTE JSON (sem texto antes/depois, sem markdown) no formato: {"trabalhos": {"<uid>": [{"conceito":"...","papel":"..."}]}}
```

</details>

#### `top3`

- sai: «Para títulos vagos ou genéricos, extraia POUCO mas correto — nunca invente para preencher.»
- entra: «Para CADA trabalho, liste de 1 a 3 conceitos, em ORDEM de importância (o primeiro é o tema central); todo trabalho com título tem pelo menos um.»

<details><summary>instrução completa «top3»</summary>

```text
O professor 'Marco Aurelio Cavalcanti Pacheco' atua em: Arquitetura de Sistemas de Computação, Hardware, Sistemas de Informação, Inteligência Computacional, Ciência da Computação, Física. Há 3 trabalhos. Para CADA UM, liste os conceitos/métodos/domínios relevantes e o PAPEL de cada um (verbo curto em snake_case, no máximo 3 palavras). Mesmo passados juntos, cada trabalho é INDEPENDENTE — extraia as informações de cada artigo separadamente, pelo seu próprio título/resumo. USE SOMENTE estes papéis semânticos (não invente outros): has_subject_area, propoe, aplica_em, avalia, estende, usa_metodo
Papéis (nome [dimensão de competência CoReO] — significado):
  has_subject_area [knowledge] — Generic mode (VIVO «has subject area»): the production is about the concept — treats it as an object of study — and no finer mode applies. Evidences Knowledge of the concept in the authors. KB: has_subject_area(ProdId, Concept).
  propoe [knowledge] — The production proposes or contributes a new concept, theory or model — creating knowledge. No VIVO, CoReO or CiTO property states this of a work and a concept; the nearest, coreo:wasGeneratedIn, relates a task output to its task.
  aplica_em [skill] — The production applies the concept in a domain, sector or sub-area: the concept is the field (coreo:Field) the authors' skill was exercised in. No VIVO, CoReO or CiTO counterpart.
  avalia [skill] — The production evaluates or critically analyses the concept. CiTO's reviews has the same intent between two works.
  estende [skill] — The production extends or improves an existing concept. CiTO's extends has the same intent between two works.
  usa_metodo [skill] — The production uses the concept as a method, algorithm or technique. CiTO's usesMethodIn has the same intent between two works; in CoReO the concept is the TaskInput used (coreo:wasUsedIn) in the task that generated the production. REGRA CRÍTICA: os conceitos devem ser COERENTES com a área de atuação do professor informada acima — rejeite conceitos de domínios não relacionados a ela, a menos que o título seja explicitamente sobre isso. Use os 'conceitos_da_ontologia' quando forem pertinentes; pode adicionar conceitos canônicos extraídos do título. Para CADA trabalho, liste de 1 a 3 conceitos, em ORDEM de importância (o primeiro é o tema central); todo trabalho com título tem pelo menos um. O campo 'papel' é apenas o nome do predicado. O JSON de saída DEVE conter uma chave para CADA um dos 3 uids listados em 'trabalhos', sem omitir nenhum; se um trabalho não tiver conceitos extraíveis, inclua o uid com lista vazia []. Retorne SOMENTE JSON (sem texto antes/depois, sem markdown) no formato: {"trabalhos": {"<uid>": [{"conceito":"...","papel":"..."}]}}
```

</details>

### B.3 Modos de vocabulário (`conceitos_da_ontologia`)

| modo | o que vai no prompt | candidatos no exemplo | prompt inteiro (car.) |
|---|---|---|---|
| `nenhum` | lista vazia (o modelo extrai livre; mapeia-se depois) | 0 | 6.773 |
| `emb10` | 10 vizinhos por embedding | 7 | 6.964 |
| `emb30` | 30 vizinhos (produção) | 20 | 7.291 |
| `emb100` | 100 vizinhos | 81 | 9.145 |
| `emb300` | 300 vizinhos | 300 | 15.162 |
| `controlada` | a ontologia controlada inteira (CSO + VIVO), uma grafia por rótulo | 15070 | 344.191 |
| `tudo` | o vocabulário inteiro, inclusive conceitos crescidos | 25984 | 624.720 |

As listas completas de `controlada` e `tudo` estão em `prompts/vocab_*.txt`.

### B.4 Papéis semânticos (lidos da ontologia, entram em toda instrução)

```text
USE SOMENTE estes papéis semânticos (não invente outros): has_subject_area, propoe, aplica_em, avalia, estende, usa_metodo
Papéis (nome [dimensão de competência CoReO] — significado):
  has_subject_area [knowledge] — Generic mode (VIVO «has subject area»): the production is about the concept — treats it as an object of study — and no finer mode applies. Evidences Knowledge of the concept in the authors. KB: has_subject_area(ProdId, Concept).
  propoe [knowledge] — The production proposes or contributes a new concept, theory or model — creating knowledge. No VIVO, CoReO or CiTO property states this of a work and a concept; the nearest, coreo:wasGeneratedIn, relates a task output to its task.
  aplica_em [skill] — The production applies the concept in a domain, sector or sub-area: the concept is the field (coreo:Field) the authors' skill was exercised in. No VIVO, CoReO or CiTO counterpart.
  avalia [skill] — The production evaluates or critically analyses the concept. CiTO's reviews has the same intent between two works.
  estende [skill] — The production extends or improves an existing concept. CiTO's extends has the same intent between two works.
  usa_metodo [skill] — The production uses the concept as a method, algorithm or technique. CiTO's usesMethodIn has the same intent between two works; in CoReO the concept is the TaskInput used (coreo:wasUsedIn) in the task that generated the production.
```

### B.5 Complemento dirigido (sufixo `+completar`)

Depois da 1ª passagem, uma regra sem LLM acha o que falta em cada obra; só essas obras voltam ao MESMO modelo, cada uma com `ja_extraido` e `falta`, e o texto abaixo vem antes da instrução da variante.

| regra | quando | `falta` |
|---|---|---|
| 1 | obra devolvida sem conceito | o conceito CENTRAL (o tema principal do trabalho) |
| 2 | resumo ≥ 300 car. e 1 conceito só | conceitos secundários: o método/técnica usado e o domínio de aplicação |
| 3 | resumo ≥ 300 car., ≥ 2 conceitos, nenhum `usa_metodo` | o método, algoritmo ou técnica usado (papel usa_metodo) |

```text
SEGUNDA PASSAGEM: cada trabalho traz 'ja_extraido' (o que você já devolveu) e 'falta' (o que ficou faltando). Devolva SOMENTE o que está em 'falta', e só se o próprio título/resumo disser; não repita nada de 'ja_extraido'; se o texto não tiver, devolva o uid com lista vazia [].
```

### B.6 Modificadores de formato e de execução

Combinam-se com qualquer variante pelo nome da célula (`variante+mod+mod`).

| modificador | o que muda | por quê |
|---|---|---|
| `+idcurto` | as obras viram `t1, t2…` no prompt; a resposta é traduzida de volta para o uid real | uid de 16 caracteres é difícil de copiar |
| `+loteN` | N obras por chamada (só nesta célula) | lote de 80 sobrecarrega/corta a resposta |
| `+tX` | temperatura X (produção: 0,2) | sensibilidade à amostragem |
| `+pensar:minimal` | Gemini/Gemma via API: `thinkingLevel=minimal`; Ollama: `think=false` | custo e respostas vazias de modelo que raciocina |
| `+pensar:low` | `thinkingLevel=low` (família 3.x) | custo |
| `+completar` | 2ª passagem dirigida por lacuna (B.5) | obras vazias ou incompletas |

## Anexo C — Que prompt cada modelo recebeu, em cada experimento

Uma linha por célula. `vocab`/`texto` seguem os modos do Anexo B; `rep` é a repetição (votação e ruído). As células rodadas a partir de 24/10/2026 guardam no próprio JSON a instrução literal (`instrucao`) e o primeiro prompt inteiro enviado (`_prompt_exemplo`).

### Piso de ruído (mesmo modelo 3×)

`dados/ruido_extracao.json` — amostra: professores=6, obras=240, area=Ciência da Computação, max_obras=40

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 240 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 240 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 240 | reconstruído (Anexo B) |

### Q3 — vocabulário no contexto

`dados/grade_vocab.json` — amostra: professores=3, obras=120, area=Ciência da Computação, max_obras=40

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | nenhum | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | grande:2000 | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |
| 3.1-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |
| 3.1-flash-lite | padrao | nenhum | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |
| 3.1-flash-lite | padrao | grande:2000 | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | nenhum | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | grande:2000 | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |
| 2.5-flash | padrao | emb30 | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |
| 2.5-flash | padrao | nenhum | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |
| 2.5-flash | padrao | grande:2000 | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |
| 3.5-flash | padrao | nenhum | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |
| 3.5-flash | padrao | grande:2000 | titulo+resumo | 80 | r1 | 120 | reconstruído (Anexo B) |

### Q2/Q4 — obras por chamada (lote)

`dados/grade_contexto.json` — amostra: professores=2, obras=600, area=Ciência da Computação, max_obras=300

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | padrao | emb30 | titulo+resumo | 25 | r1 | 600 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | titulo+resumo | 100 | r1 | 600 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | titulo+resumo | 300 | r1 | 600 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | titulo+resumo | 25 | r1 | 600 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | titulo+resumo | 100 | r1 | 600 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | titulo+resumo | 300 | r1 | 600 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | titulo+resumo | 25 | r1 | 600 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | titulo+resumo | 100 | r1 | 600 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | titulo+resumo | 300 | r1 | 600 | reconstruído (Anexo B) |

### Q4 — só título

`dados/q4_titulo.json` — amostra: professores=4, obras=130, area=Ciência da Computação, max_obras=40

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | padrao | emb30 | titulo | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.1-flash-lite | padrao | emb30 | titulo | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | titulo | 80 | r1 | 130 | reconstruído (Anexo B) |
| 2.5-flash | padrao | emb30 | titulo | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | titulo | 80 | r1 | 130 | reconstruído (Anexo B) |

### Q4 — título + resumo

`dados/q4_resumo.json` — amostra: professores=4, obras=130, area=Ciência da Computação, max_obras=40

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.1-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 130 | reconstruído (Anexo B) |
| 2.5-flash | padrao | emb30 | titulo+resumo | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | titulo+resumo | 80 | r1 | 130 | reconstruído (Anexo B) |

### Q6 — prompt «central»

`dados/q6_prompt_central.json` — amostra: professores=4, obras=130, area=Ciência da Computação, max_obras=40

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 3.1-flash-lite | central | emb30 | titulo+resumo | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash-lite | central | emb30 | titulo+resumo | 80 | r1 | 130 | reconstruído (Anexo B) |
| 2.5-flash-lite | central | emb30 | titulo+resumo | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash | central | emb30 | titulo+resumo | 80 | r1 | 130 | reconstruído (Anexo B) |

### Passo 8 / F1 — tamanho do texto

`dados/cen_texto.json` — amostra: professores=10, obras=59, area=, max_obras=12, resumo_min=2000

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | padrao | emb30 | titulo | 80 | r1 | 59 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | resumo:300 | 80 | r1 | 59 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 59 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | resumo:integral | 80 | r1 | 59 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | titulo | 80 | r1 | 59 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | resumo:300 | 80 | r1 | 59 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 59 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | resumo:integral | 80 | r1 | 59 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | titulo | 80 | r1 | 59 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | resumo:300 | 80 | r1 | 59 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | resumo:1200 | 80 | r1 | 59 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | resumo:integral | 80 | r1 | 59 | reconstruído (Anexo B) |

### Passo 8 / F2 — quanto da ontologia

`dados/cen_ontologia.json` — amostra: professores=4, obras=130, area=Ciência da Computação, max_obras=40, resumo_min=0

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | padrao | nenhum | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb10 | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb100 | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb300 | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | controlada | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | tudo | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | nenhum | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb10 | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb100 | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb300 | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | controlada | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | tudo | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash | padrao | nenhum | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb10 | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb100 | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb300 | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash | padrao | controlada | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |
| 3.5-flash | padrao | tudo | resumo:1200 | 80 | r1 | 130 | reconstruído (Anexo B) |

### Passo 8 / F3 — tese inteira (Seabra, 2026)

`dados/cen_tese.json` — amostra: professores=1, obras=1, area=Ciência da Computação, max_obras=40, resumo_min=0

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | padrao | emb30 | resumo:1000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | resumo:4000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | resumo:16000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | resumo:64000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | resumo:256000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | resumo:integral | 80 | r1 | 1 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | controlada | resumo:1000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | controlada | resumo:4000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | controlada | resumo:16000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | controlada | resumo:64000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | controlada | resumo:256000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | controlada | resumo:integral | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | resumo:1000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | resumo:4000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | resumo:16000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | resumo:64000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | resumo:256000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | resumo:integral | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | controlada | resumo:1000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | controlada | resumo:4000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | controlada | resumo:16000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | controlada | resumo:64000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | controlada | resumo:256000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | controlada | resumo:integral | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | resumo:1000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | resumo:4000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | resumo:16000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | resumo:64000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | resumo:256000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | resumo:integral | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | controlada | resumo:1000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | controlada | resumo:4000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | controlada | resumo:16000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | controlada | resumo:64000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | controlada | resumo:256000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | controlada | resumo:integral | 80 | r1 | 1 | reconstruído (Anexo B) |

### Passo 8 / F4 — proposta de tese

`dados/cen_proposta.json` — amostra: professores=1, obras=1, area=Ciência da Computação, max_obras=40, resumo_min=0

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | padrao | emb30 | resumo:1000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | resumo:4000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | resumo:16000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 2.5-flash-lite | padrao | emb30 | resumo:integral | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | resumo:1000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | resumo:4000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | resumo:16000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash-lite | padrao | emb30 | resumo:integral | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | resumo:1000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | resumo:4000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | resumo:16000 | 80 | r1 | 1 | reconstruído (Anexo B) |
| 3.5-flash | padrao | emb30 | resumo:integral | 80 | r1 | 1 | reconstruído (Anexo B) |

### Passo 8 / F5 — tese em pedaços, lote 1

`dados/cen_tese_pedacos_l1.json` — amostra: professores=1, obras=38, area=Ciência da Computação, max_obras=40, resumo_min=0

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | top3 | emb30 | resumo:integral | 1 | r1 | 38 | sim |
| 3.1-flash-lite | central | nenhum | resumo:integral | 1 | r1 | 38 | sim |
| 3.5-flash-lite | literal | nenhum | resumo:integral | 1 | r1 | 38 | sim |
| 3.5-flash | padrao | emb30 | resumo:integral | 1 | r1 | 38 | sim |

### Passo 8 / F5 — tese em pedaços, lote 8

`dados/cen_tese_pedacos_l8.json` — amostra: professores=1, obras=38, area=Ciência da Computação, max_obras=40, resumo_min=0

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | top3 | emb30 | resumo:integral | 8 | r1 | 38 | sim |
| 3.1-flash-lite | central | nenhum | resumo:integral | 8 | r1 | 38 | sim |
| 3.5-flash-lite | literal | nenhum | resumo:integral | 8 | r1 | 38 | sim |
| 3.5-flash | padrao | emb30 | resumo:integral | 8 | r1 | 38 | sim |

### Passo 17 — afinação do prompt por modelo (v1, isolada)

`dados/cen_afinar.json` — amostra: professores=3, obras=120, area=Ciência da Computação, max_obras=40, resumo_min=0

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | central | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | top3 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | literal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | conter | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | fechado | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | aberto | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | padrao+t0 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | padrao+t0.7 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | padrao+completar | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | central+completar | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | central | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | top3 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | literal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | conter | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | fechado | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | aberto | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | padrao+t0 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | padrao+t0.7 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | padrao+completar | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | central+completar | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | central | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | top3 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | literal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | conter | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | fechado | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | aberto | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | padrao+t0 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | padrao+t0.7 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | padrao+completar | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | central+completar | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | padrao | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | central | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | top3 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | literal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | conter | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | fechado | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | aberto | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | padrao+t0 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | padrao+t0.7 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | padrao+completar | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | central+completar | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | central | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | literal | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | central | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | literal | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | padrao+pensar:low | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | central+pensar:low | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | padrao | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | central | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | top3 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | literal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | conter | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | fechado | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | aberto | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | padrao+t0 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | padrao+t0.7 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | padrao+completar | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | central+completar | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | central | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | literal | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-26b-a4b-it | padrao | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-26b-a4b-it | central | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-26b-a4b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-26b-a4b-it | central+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-26b-a4b-it | top3+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-26b-a4b-it | literal+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-26b-a4b-it | central+pensar:minimal | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-26b-a4b-it | literal+pensar:minimal | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-31b-it | padrao | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-31b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-31b-it | central+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-31b-it | top3+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-31b-it | literal+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-31b-it | central+pensar:minimal | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-31b-it | literal+pensar:minimal | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | fechado | emb100 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | fechado | emb300 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | fechado | emb100 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | fechado | emb300 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | fechado | emb100 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | fechado | emb300 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | fechado | emb100 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | fechado | emb300 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | separado | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash-lite | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| 2.5-flash-lite | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| 2.5-flash | separado | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 2.5-flash | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| 2.5-flash | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| 3.1-flash-lite | separado | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.1-flash-lite | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| 3.1-flash-lite | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| 3.5-flash-lite | separado | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash-lite | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| 3.5-flash-lite | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| 3.5-flash | separado | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| 3.5-flash | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| 3.5-flash | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| gemma-4-26b-a4b-it | separado+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-26b-a4b-it | padrao+idcurto+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-26b-a4b-it | padrao+lote5+pensar:minimal | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| gemma-4-26b-a4b-it | separado+idcurto+lote5+pensar:minimal | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| gemma-4-31b-it | separado+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-31b-it | padrao+idcurto+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma-4-31b-it | padrao+lote5+pensar:minimal | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| gemma-4-31b-it | separado+idcurto+lote5+pensar:minimal | emb30 | resumo:1200 | 5 | r1 | 114 | sim |

### Passo 17 — piso de ruído por modelo (r2, r3)

`dados/cen_ruido_modelos.json` — amostra: professores=3, obras=120, area=Ciência da Computação, max_obras=40, resumo_min=0

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 3.1-flash-lite | padrao | emb30 | resumo:1200 | 80 | r2 | 114 | sim |
| 3.1-flash-lite | padrao | emb30 | resumo:1200 | 80 | r3 | 114 | sim |
| 3.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r2 | 114 | sim |
| 3.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r3 | 114 | sim |
| 3.5-flash | padrao | emb30 | resumo:1200 | 80 | r2 | 114 | sim |
| 3.5-flash | padrao | emb30 | resumo:1200 | 80 | r3 | 114 | sim |
| 2.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r2 | 114 | sim |
| 2.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r3 | 114 | sim |
| 2.5-flash | padrao | emb30 | resumo:1200 | 80 | r2 | 114 | sim |
| 2.5-flash | padrao | emb30 | resumo:1200 | 80 | r3 | 114 | sim |
| gemma-4-26b-a4b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r2 | 114 | sim |
| gemma-4-26b-a4b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r3 | 114 | sim |
| gemma-4-31b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r2 | 114 | sim |
| gemma-4-31b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r3 | 114 | sim |

### Passo 17 — validação dos vencedores (amostra Q4)

`dados/cen_validar.json` — amostra: professores=4, obras=130, area=Ciência da Computação, max_obras=40, resumo_min=0

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| 2.5-flash-lite | top3 | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| 2.5-flash-lite | padrao+completar | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| 3.1-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| 3.1-flash-lite | central | nenhum | resumo:1200 | 80 | r1 | 125 | sim |
| 3.1-flash-lite | literal | nenhum | resumo:1200 | 80 | r1 | 125 | sim |
| 3.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| 3.5-flash-lite | literal | nenhum | resumo:1200 | 80 | r1 | 125 | sim |
| 3.5-flash-lite | central | nenhum | resumo:1200 | 80 | r1 | 125 | sim |
| 3.5-flash | padrao | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| 3.5-flash | padrao+t0 | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| 3.5-flash | padrao+pensar:low | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| 2.5-flash | padrao | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| 2.5-flash | central | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| 2.5-flash | literal | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| gemma-4-26b-a4b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| gemma-4-26b-a4b-it | central+pensar:minimal | nenhum | resumo:1200 | 80 | r1 | 125 | sim |
| gemma-4-26b-a4b-it | central+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| gemma-4-31b-it | padrao | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| gemma-4-31b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| gemma-4-31b-it | central+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| 3.5-flash | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 125 | sim |
| 2.5-flash | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 125 | sim |
| gemma-4-26b-a4b-it | separado+idcurto+lote5+pensar:minimal | emb30 | resumo:1200 | 5 | r1 | 125 | sim |
| 2.5-flash-lite | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 125 | sim |

### Passo 19 — modelos LOCAIS (Ollama, só GPU): afinação e formato

`dados/cen_local.json` — amostra: professores=3, obras=120, area=Ciência da Computação, max_obras=40, resumo_min=0

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| qwen2.5:3b-instruct-q8_0 | padrao | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| qwen2.5:3b-instruct-q8_0 | central | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| qwen2.5:3b-instruct-q8_0 | top3 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| qwen2.5:3b-instruct-q8_0 | literal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| qwen2.5:3b-instruct-q8_0 | central | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| qwen2.5:3b-instruct-q8_0 | literal | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| qwen2.5:3b-instruct-q8_0 | padrao | emb30 | resumo:1200 | 80 | r2 | 114 | sim |
| qwen2.5:3b-instruct-q8_0 | padrao | emb30 | resumo:1200 | 80 | r3 | 114 | sim |
| qwen2.5:0.5b | central | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| qwen2.5:0.5b | top3 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| qwen2.5:0.5b | literal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| qwen2.5:0.5b | central | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| qwen2.5:0.5b | literal | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| qwen2.5:0.5b | padrao | emb30 | resumo:1200 | 80 | r2 | 114 | sim |
| qwen2.5:0.5b | padrao | emb30 | resumo:1200 | 80 | r3 | 114 | sim |
| qwen2.5:0.5b | padrao | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| llama3.2:3b | padrao | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| llama3.2:3b | central | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| llama3.2:3b | top3 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| llama3.2:3b | literal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| llama3.2:3b | central | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| llama3.2:3b | literal | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| llama3.2:3b | padrao | emb30 | resumo:1200 | 80 | r2 | 114 | sim |
| llama3.2:3b | padrao | emb30 | resumo:1200 | 80 | r3 | 114 | sim |
| qwen2.5:3b-instruct-q8_0 | separado | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma3:4b | padrao | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma3:4b | central | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma3:4b | top3 | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma3:4b | literal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma3:4b | central | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| gemma3:4b | literal | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| gemma3:4b | padrao | emb30 | resumo:1200 | 80 | r2 | 114 | sim |
| gemma3:4b | padrao | emb30 | resumo:1200 | 80 | r3 | 114 | sim |
| qwen2.5:3b-instruct-q8_0 | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma4:e4b | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma4:e4b | central+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma4:e4b | top3+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma4:e4b | literal+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma4:e4b | central+pensar:minimal | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| gemma4:e4b | literal+pensar:minimal | nenhum | resumo:1200 | 80 | r1 | 114 | sim |
| gemma4:e4b | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r2 | 114 | sim |
| gemma4:e4b | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r3 | 114 | sim |
| qwen2.5:3b-instruct-q8_0 | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| qwen2.5:3b-instruct-q8_0 | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| qwen2.5:0.5b | separado | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| qwen2.5:0.5b | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| qwen2.5:0.5b | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| qwen2.5:0.5b | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| gemma3:4b | separado | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma3:4b | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma3:4b | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| gemma3:4b | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| llama3.2:3b | separado | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| llama3.2:3b | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| llama3.2:3b | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| llama3.2:3b | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| gemma4:e4b | separado+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma4:e4b | padrao+idcurto+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 114 | sim |
| gemma4:e4b | padrao+lote5+pensar:minimal | emb30 | resumo:1200 | 5 | r1 | 114 | sim |
| gemma4:e4b | separado+idcurto+lote5+pensar:minimal | emb30 | resumo:1200 | 5 | r1 | 114 | sim |

### Passo 19 — modelos locais: validação (amostra Q4)

`dados/cen_validar_local.json` — amostra: professores=4, obras=130, area=Ciência da Computação, max_obras=40, resumo_min=0

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| gemma3:4b | padrao | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| gemma3:4b | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 125 | sim |
| gemma4:e4b | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| gemma4:e4b | padrao+idcurto+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| llama3.2:3b | padrao | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| llama3.2:3b | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 125 | sim |
| qwen2.5:3b-instruct-q8_0 | padrao | emb30 | resumo:1200 | 80 | r1 | 125 | sim |
| qwen2.5:3b-instruct-q8_0 | literal | emb30 | resumo:1200 | 80 | r1 | 125 | sim |

### Passo 19 — modelos locais: Psicologia

`dados/cen_psicologia_local.json` — amostra: professores=5, obras=200, area=Psicologia, max_obras=40, resumo_min=0

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| gemma3:4b | padrao | emb30 | resumo:1200 | 80 | r1 | 196 | sim |
| gemma3:4b | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 196 | sim |
| gemma4:e4b | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 196 | sim |
| gemma4:e4b | padrao+idcurto+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 196 | sim |
| llama3.2:3b | padrao | emb30 | resumo:1200 | 80 | r1 | 196 | sim |
| llama3.2:3b | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 196 | sim |
| qwen2.5:3b-instruct-q8_0 | padrao | emb30 | resumo:1200 | 80 | r1 | 196 | sim |
| qwen2.5:3b-instruct-q8_0 | literal | emb30 | resumo:1200 | 80 | r1 | 196 | sim |

### Passo 15 — votação (r2, r3 dos vencedores)

`dados/cen_votacao.json` — amostra: professores=3, obras=120, area=Ciência da Computação, max_obras=40, resumo_min=0

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 3.1-flash-lite | central | nenhum | resumo:1200 | 80 | r2 | 114 | sim |
| 3.1-flash-lite | central | nenhum | resumo:1200 | 80 | r3 | 114 | sim |
| 3.5-flash-lite | literal | nenhum | resumo:1200 | 80 | r2 | 114 | sim |
| 3.5-flash-lite | literal | nenhum | resumo:1200 | 80 | r3 | 114 | sim |
| 2.5-flash-lite | top3 | emb30 | resumo:1200 | 80 | r2 | 114 | sim |
| 2.5-flash-lite | top3 | emb30 | resumo:1200 | 80 | r3 | 114 | sim |

### Passos 15/17 — prompt por modelo e votação

_(ainda não rodou — `dados/cen_prompts.json`)_

### Passo 18 — outra área (Psicologia)

`dados/cen_psicologia.json` — amostra: professores=5, obras=200, area=Psicologia, max_obras=40, resumo_min=0

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 196 | sim |
| 2.5-flash-lite | top3 | emb30 | resumo:1200 | 80 | r1 | 196 | sim |
| 3.1-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 196 | sim |
| 3.1-flash-lite | central | nenhum | resumo:1200 | 80 | r1 | 196 | sim |
| 3.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 196 | sim |
| 3.5-flash-lite | central | nenhum | resumo:1200 | 80 | r1 | 196 | sim |
| 3.5-flash | padrao | emb30 | resumo:1200 | 80 | r1 | 196 | sim |

### Passo 11 — KB fim a fim, controle (2.5-flash-lite, padrão)

`dados/e2e_kb_25lite_padrao_v1.json`

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 7276 | sim |

### Passo 11 — KB fim a fim, 2.5-flash-lite + top3

`dados/e2e_kb_25lite_top3.json`

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | top3 | emb30 | titulo+resumo | 80 | r1 | 7276 | sim |

### Passo 11 — KB fim a fim, 3.1-flash-lite + central/nenhum

`dados/e2e_kb_31lite_central_nenhum.json`

| modelo | prompt | vocab | texto | lote | rep | obras | literal? |
|---|---|---|---|---|---|---|---|
| 3.1-flash-lite | central | nenhum | titulo+resumo | 80 | r1 | 7276 | sim |

## Anexo D — Perfil de comportamento de cada modelo (medido)

Mesmas obras para todo modelo. `c/obra` = pares (obra, conceito) por obra distinta; `vazias` = obras devolvidas sem conceito; `%ctr` = conceitos que são do vocabulário controlado. Rótulos sem normalização — a tabela do Q6 nas notas normaliza caixa, acento e plural, por isso os números lá diferem um pouco. Ver `PERFIS.md` para a leitura e a instrução que compensa cada desvio.

| modelo | c/obra padrão | c/obra central | vazias padrão | %ctr padrão | cobertura lote 300 | cobertura ontologia controlada | cobertura vocabulário inteiro |
|---|---|---|---|---|---|---|---|
| 2.5-flash-lite | 4,10 | 3,58 | 0,04 | 0,49 | 0,87 | 0,96 | 0,53 |
| 2.5-flash | 5,63 | — | 0,04 | 0,47 | — | — | — |
| 3.5-flash | 2,85 | 3,12 | 0,04 | 0,49 | 0,88 | 0,96 | 0,96 |
| 3.5-flash-lite | 1,68 | 2,20 | 0,09 | 0,64 | 0,48 | 0,52 | 0,41 |
| 3.1-flash-lite | 1,55 | 2,28 | 0,10 | 0,66 | — | — | — |
| gemma-4-26b-a4b-it | — | — | — | — | — | — | — |
| gemma-4-31b-it | — | — | — | — | — | — | — |
| gemma4:e4b | — | — | — | — | — | — | — |
| gemma3:4b | — | — | — | — | — | — | — |
| llama3.2:3b | — | — | — | — | — | — | — |
| qwen2.5:3b-instruct-q8_0 | — | — | — | — | — | — | — |
| qwen2.5:0.5b | — | — | — | — | — | — | — |

## Anexo E — Preços usados no custo (US$ por 1M tokens)

| modelo | entrada | saída (inclui raciocínio) | fonte |
|---|---|---|---|
| 2.5-flash-lite | 0,10 | 0,40 | ai.google.dev |
| 2.5-flash | 0,30 | 2,50 | ai.google.dev |
| 3.1-flash-lite | 0,25 | 1,50 | ai.google.dev |
| 3.5-flash-lite | 0,30 | 2,50 | ai.google.dev |
| 3-flash | 0,50 | 3,00 | ai.google.dev |
| 2.5-pro | 1,25 | 10,00 | ai.google.dev |
| 3.5-flash | 1,50 | 9,00 | fonte secundária — conferir |

