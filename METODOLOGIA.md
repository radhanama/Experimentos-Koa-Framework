# Metodologia

Este documento descreve como os experimentos foram feitos, em detalhe suficiente para
repeti-los. Os números de cada resultado estão em `RESULTADOS.md` e `ANEXOS.md`; a
leitura, passo a passo, em `notas/artigo-modelos.md`.

## 1. Pergunta e hipótese

A metodologia KOA (Seabra, 2026) separa o que o LLM faz do que o simbólico faz. O LLM
traduz texto em fatos ancorados numa ontologia (extração) e a pergunta do usuário numa
consulta (busca). Quem raciocina são as regras e o executor Prolog.

**Hipótese:** se a ancoragem ontológica e a execução simbólica carregam o raciocínio, um
modelo de linguagem mais barato basta em boa parte do pipeline, e a escolha de modelo
vira uma questão de custo.

**Perguntas:**
- **Q1** — a partir de que modelo a qualidade cai?
- **Q2** — o tamanho do contexto por chamada influencia?
- **Q3** — reduzir a ontologia enviada, por embedding, ajuda?
- **Q4** — texto maior extrai pior?
- **Q5** — que etapas, de extração e de busca, precisam de modelo melhor?
- **Q6** — extrair menos é extrair pior?
- **Q7** — o prompt certo depende do modelo?
- **Q8** — o que vale em Computação, onde a ontologia é rica, vale numa área sem ontologia
  própria (Psicologia)?

## 2. O sistema medido

### 2.1 Corpus

Currículos Lattes dos docentes da PUC-Rio, carregados num grafo Neo4j: `Professor`,
`Producao` com título e resumo, `AreaAtuacao`. A área principal é **Ciência da
Computação**, com 58 professores e 7.276 produções distintas com título. Só ~7% das
produções têm resumo. A área de controle, fora da Computação, é a **Psicologia**: 66
professores e 4.997 produções no grafo.

### 2.2 Vocabulário

A ontologia do QuemPUC reúne:
- a **controlada**: CSO (Computer Science Ontology) e VIVO, com 15.070 rótulos distintos;
- conceitos **crescidos** das próprias produções;
- no total, 36.366 rótulos.

Os papéis que ligam uma produção a um conceito vêm da ontologia
`quempuc_contribution.ttl`. São seis: `has_subject_area` (VIVO), `usa_metodo`, `aplica_em`,
`propoe`, `avalia` e `estende`. Cada um está ancorado numa dimensão de competência da
CoReO. O texto integral está no Anexo B.4.

### 2.3 Extração (o que o LLM faz na construção da KB)

`academic_role_extractor.extract_professor_roles`, por professor:

1. **Domínio.** Lê as especialidades e as áreas do professor no grafo.
2. **Candidatos do vocabulário.** O texto ancorado junta nome, áreas e títulos de
   todas as obras, até 6.000 caracteres. Sobre ele, o embedder (`gemini-embedding-001`,
   768 dimensões) recupera até 30 rótulos acima de um limiar de similaridade. Na
   prática vêm cerca de 20.
3. **Lotes.** As obras vão em lotes de 80 por chamada (`KOA_ENRICH_BATCH`), cada uma
   com uid, título e resumo cortado em 1.200 caracteres.
4. **Prompt.** É um JSON com a instrução, os candidatos e os trabalhos (Anexo B). A
   instrução pede, para cada obra, conceitos e o papel de cada um, só com os 6 papéis.
5. **Chamada.** Vai à API Gemini com temperatura 0,2 e resposta em JSON.
6. **Pós-processamento.** O JSON é lido de forma tolerante. Papel fora dos 6 é
   descartado e contado. Cada conceito é **mapeado** ao vocabulário por embedding
   (`resolve_or_grow_concepts`): se não casa, vira conceito crescido.
7. **Saída.** Fatos Prolog `papel(uid_obra, conceito)`.

### 2.4 Busca (o que o LLM faz na consulta)

O pipeline de busca tem 7 etapas que chamam o LLM:
1. extrair entidades;
2. decidir se a pergunta é sobre uma pessoa ou um tema;
3. resolver o tema, isto é, ancorar a pergunta no vocabulário;
4. gerar a consulta;
5. executar a consulta;
6. combinar as evidências;
7. explicar as evidências.

A consulta gerada é executada contra a KB pelo motor Prolog.

### 2.5 Como os experimentos interferem

Os scripts **não mudam o código de produção**. Em tempo de execução, eles trocam:
- o modelo;
- a função de candidatos, isto é, o modo de vocabulário;
- o corte do resumo, refeito sobre os trabalhos antes de montar o prompt;
- a instrução, por substituição de trechos exatos;
- o tamanho do lote.

Além disso, leem os tokens cobrados na resposta da API. Se um trecho a substituir não é
encontrado, o experimento para com erro. Assim, nenhuma rodada usa um prompt diferente
do declarado.

## 3. Modelos

| modelo | acesso | papel no estudo |
|---|---|---|
| `gemini-2.5-flash-lite` | API | **produção**: o mais barato da família |
| `gemini-2.5-flash` | API | teto de qualidade da família 2.5 |
| `gemini-3.5-flash` | API | referência da busca; o mais forte testado |
| `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite` | API | os «mais fracos» da geração nova |
| `gemma-4-26b-a4b-it`, `gemma-4-31b-it` | API | pesos **abertos**: o que a PUC poderia hospedar |
| `qwen2.5:3b` (padrão local do KOA), `gemma3:4b`, `llama3.1:8b`, `qwen2.5:0.5b` | Ollama local | modelos pequenos numa GPU de 6 GB (GTX 980 Ti) |

- As gerações Gemini 1.5 e 2.0 foram aposentadas pelo Google.
- Os modelos locais rodam **só na GPU**. Um pré-voo acha o maior contexto (16k → 4k) em
  que o modelo carrega 100% na placa, e o modelo que não cabe fica de fora. Toda chamada
  força todas as camadas na GPU (`num_gpu`) para falhar em vez de descer para a CPU.
- Os preços estão no Anexo E.

## 4. Fatores manipulados

| fator | níveis | pergunta |
|---|---|---|
| modelo | os da seção 3 | Q1 |
| obras por chamada (lote) | 25, 80, 100, 300; 1 e 8 nos pedaços de documento | Q2 |
| vocabulário no prompt | `nenhum`, `emb10/30/100/300`, `grande:2000`, `controlada` (15 mil), `tudo` (36 mil) | Q3 |
| texto por obra | só título; resumo cortado em 300 ou 1.200; resumo inteiro; documento de 1k a 643k caracteres | Q4 |
| LLM por etapa da busca | cada uma das 7 etapas com o modelo fraco, ou todas | Q5 |
| instrução | `padrao`, `central`, `top3`, `literal`, `conter`, `fechado` (só termos da lista), `aberto` (crie do texto) | Q6, Q7 |
| 2ª passagem | sem / com complemento dirigido por lacuna (`+completar`) | Q7 |
| temperatura | 0; 0,2 (produção); 0,7 | Q7 |
| raciocínio | padrão / nível baixo (`pensar:low`, família 3.x) | Q7 |
| área | Ciência da Computação (ontologia rica: CSO); Psicologia (sem ontologia própria) | Q8 |
| repetição | r1–r3 (ruído, votação) | — |

## 5. Amostras

Toda amostra é **determinística**:
- professores da área com ≥ N obras, ordenados por número de obras e depois por nome;
- obras de cada professor ordenadas por uid.

Todo modelo e toda condição veem **as mesmas obras**, e as comparações são pareadas. Obra
em coautoria entre dois professores da amostra é enviada duas vezes, mas conta uma só nas
métricas.

| amostra | definição | envios / obras distintas | com gabarito do autor | usada em |
|---|---|---|---|---|
| ruído (antigo) | 6 professores × 40 obras, CC | 240 / 229 | 153 | piso de ruído do 2.5-flash-lite |
| **Q3 (afinação)** | 3 × 40, CC | 120 / 114 | 98 | Q3, cascata, **afinação do prompt**, ruído por modelo, votação |
| **Q4 (validação)** | 4 × 40, CC, só obras com resumo | 130 / 125 | 32 | Q4, Q6, F2, **validação do prompt** |
| contexto | os 2 mais prolíficos × 300, CC | 600 / 527 | — | Q2, posição no lote |
| texto longo | 10 × 12, todas as áreas, resumo ≥ 2.000 caracteres | 120 | — | F1 |
| documento | a tese de Seabra (2026), 643 mil caracteres; uma proposta de tese | 1 | — | F3, F4, F5 |
| **Psicologia** | 5 × 40, Psicologia | 200 | 57 | outra área |
| CC inteira | 58 professores, todas as obras | 8.160 / 7.276 | — | fim a fim |

**Isolamento entre rodadas.** A extração grava no grafo os conceitos que não casam com a
ontologia (conceitos «crescidos»), e eles passariam a influenciar as rodadas seguintes.
Por isso:
- antes da afinação, o grafo foi reduzido a uma **base fixa**: os 15.070 conceitos
  controlados mais os 11.286 crescidos que a KB de produção usa (backup do resto);
- cada rodada marca o que cresce com uma etiqueta própria, só enxerga a base mais o seu
  próprio crescimento, e **apaga o que criou ao terminar**;
- o cache de mapeamento é zerado a cada rodada.

Um teste de deriva (as mesmas condições rodadas antes e depois da limpeza) não mostrou
diferença além do ruído de nenhum modelo.

## 6. Como avaliamos: métricas

**Nenhuma métrica usa LLM-juiz.** Na nossa própria bateria, trocar o modelo-juiz mudou o
resultado mais do que trocar o sistema (±7pp, com o pódio invertido). Toda métrica aqui
é calculada por regra, de forma reproduzível, sobre arquivos guardados.

### 6.1 O que é uma «célula» e o que ela produz

Uma célula é uma condição (modelo × prompt × vocabulário × texto × lote × repetição)
rodada sobre uma amostra. Ela produz:
- **pares (obra, conceito)**: os fatos `papel(obra, conceito)` antes do mapeamento ao
  vocabulário, guardados por inteiro em `dados/`;
- **tokens reais** cobrados pela API, inclusive os de raciocínio;
- **o prompt literal** da primeira chamada (Anexo C).

Todas as métricas abaixo saem desses pares.

### 6.2 Estruturais

- **cobertura** = obras com ≥ 1 conceito ÷ obras distintas enviadas. Conta só obras
  realmente enviadas: o modelo às vezes devolve um identificador de obra copiado errado
  (troca um caractere de 16), e esse fato é registrado à parte, não conta.
- **c/obra** = pares ÷ obras distintas.
- **controlados** = conceitos distintos do vocabulário controlado (CSO/VIVO), em número
  absoluto, porque a fração engana quando o total cai.
- **custo** = tokens de entrada × preço + (saída + raciocínio) × preço de saída.

### 6.3 Acerto contra o autor (a métrica principal)

**Fonte.** O currículo Lattes traz, para cada produção, até 6 **palavras-chave escritas
pelo próprio autor**. O QuemPUC não as usa na extração, então são um gabarito
independente. As obras são casadas com o grafo por título normalizado:
- em CC, 4.289 de 8.478 produções (51%) têm palavras-chave;
- em Psicologia, 2.102 de 4.997.

**Casamento.** O autor escreve em português e o extrator em inglês, então comparar texto
não serve. Cada palavra-chave e cada conceito viram vetores (`gemini-embedding-001`), e
um par conta como **acerto quando a similaridade de cosseno é ≥ 0,75**.

**Calibração do limiar.** O limiar foi fixado à mão sobre pares reais, antes das
comparações entre modelos:
- «Redes Neurais» ↔ *neural networks* dá 0,75;
- «Interpretação Sísmica» ↔ *seismic interpretation* dá 0,85;
- abaixo de ~0,70 aparecem vizinhos errados.

Os resultados com 0,70 e 0,80 servem de sensibilidade, e a ordem entre modelos não muda.

**Três números por célula:**
- **acerta** = fração das obras com gabarito em que o modelo achou **≥ 1** palavra-chave
  do autor. É a métrica primária: para a busca «quem trabalha com X», importa que o tema
  principal da obra esteja lá;
- **rec** = palavras-chave do autor achadas ÷ todas as palavras-chave;
- **prec** = conceitos do modelo que batem com alguma palavra-chave ÷ conceitos do
  modelo. É um **limite inferior**: o autor dá poucas palavras, e um conceito correto que
  ele não listou conta como erro.

**Denominador.** Toda obra da amostra com gabarito, inclusive as que o modelo devolveu
vazias, que contam como erro.

**Exemplo trabalhado** (amostra Q3, «An Intelligent Forecasting System for Power
Electric Companies»). Palavras-chave do autor: *Load Forecasting*, *neural networks*.

| modelo / prompt | conceitos devolvidos | melhor par para «Load Forecasting» | melhor par para «neural networks» | conta? |
|---|---|---|---|---|
| 2.5-flash-lite / padrão | forecasting system, power companies | forecasting system **0,74** | forecasting system 0,57 | **não** (0,74 < 0,75) |
| 3.1-flash-lite / padrão | (vazio) | — | — | **não** |
| 3.1-flash-lite / central, sem lista | electric industry, ensemble forecasting, intelligent systems | ensemble forecasting **0,75** | intelligent systems 0,65 | **sim** |

O exemplo mostra três coisas que o leitor precisa saber para interpretar os números:
1. **o limiar é uma fronteira dura**: 0,74 não conta e 0,75 conta. Por isso relatamos
   também 0,70 e 0,80;
2. **o autor lista coisas que não estão no texto enviado**: *neural networks* não aparece
   no título, e nenhum modelo poderia acertá-la. Por isso o recall absoluto é baixo
   (~0,3) e só faz sentido comparar modelos entre si, nas mesmas obras;
3. **obra vazia conta como erro**: é o que derruba o 3.1-flash-lite com o prompt padrão.

### 6.4 Núcleo dos modelos fortes (segunda métrica)

O gabarito do autor tem poucas obras onde há resumo (32 na Q4). Como segunda medida,
cobrindo todas as obras, usamos o **núcleo**: os conceitos de uma obra que ≥ 2 dos 3
modelos fortes (2.5-flash-lite, 2.5-flash, 3.5-flash; prompt padrão) extraíram. Os
rótulos são normalizados em caixa, acento, plural e separador.
- **acerta núcleo**: obras em que o modelo pegou ≥ 1 conceito do núcleo;
- **recall núcleo**: fração do núcleo extraída.

É uma medida de **concordância com os fortes**, não de verdade. Células que compõem o
próprio núcleo saem favorecidas e são marcadas. Usamos o núcleo para confirmar a direção
dada pelo autor, nunca sozinho.

### 6.5 Busca

A bateria tem 34 perguntas em cinco grupos: tema; confirmação; pessoa; composta, com
conjunção, negação e recorte temporal; robustez e recusa. Cada rodada é comparada à
referência (3.5-flash em todas as etapas) em três medidas:
- mesma **intenção**;
- **jaccard** dos conceitos ancorados;
- **jaccard do top-3** de pessoas.

Rodar a referência duas vezes dá o piso de ruído. Concordância não é acerto: a bateria
mede estabilidade da resposta.

## 7. Ruído e decisão

**O ruído foi medido, por modelo.** O mesmo prompt foi repetido 3 vezes nas mesmas obras,
com a temperatura de produção (0,2):

| modelo | acerta nas 3 repetições | jaccard dos pares entre repetições |
|---|---|---|
| 3.1-flash-lite | 0,34 / 0,34 / 0,34 | 0,93–0,99 (quase determinístico) |
| 3.5-flash | 0,58 / 0,57 / 0,56 | 0,45–0,51 (agregado estável, palavras mudam) |
| 2.5-flash-lite | 0,58–0,60 (amostra de ruído) | 0,65–0,70 |
| 3.5-flash-lite | **0,61 / 0,42 / 0,58** | 0,37–0,59 (instável) |

**Regra de leitura:** uma diferença é **sinal quando sai da faixa de repetição do próprio
modelo**. Para o 2.5-flash-lite e o 3.5-flash isso dá ~2–4pp; para o 3.5-flash-lite,
~20pp. Uma regra única de «4pp» erraria nos dois sentidos.

A esse ruído do modelo soma-se o da amostra: com n obras, uma proporção perto de 0,6 tem
erro-padrão ≈ √(0,24/n), ou seja ±5pp com n = 98 e ±9pp com n = 32. Por isso nenhuma
conclusão se apoia numa amostra só (seção 8).

## 8. Protocolo: afinar → validar → escalar

Cada modelo é comparado **com o melhor prompt que ele tem**, não com o prompt de outro
modelo. Para que isso não vire escolher o acaso:

1. **Afinar** (amostra Q3): cada modelo × 13 configurações (5 instruções; fechado/aberto;
   temperatura 0 e 0,7; 2ª passagem; e, sem lista, central e literal). Os locais usam as
   6 configurações que mais discriminaram.
2. **Escolher por critério fixado ANTES de ver os resultados** (`escolher_prompt.py`):
   - elegível: cobertura ≥ 0,90;
   - primário: `acerta` contra o autor;
   - desempate dentro de 2pp: F1 contra o autor, depois menos tokens de saída;
   - inércia: o prompt de produção só é trocado se o vencedor ganhar por mais de 2pp.
3. **Validar em amostra independente** (Q4: outros professores, só obras com resumo): o
   vencedor e o 2º colocado contra o padrão, pelo autor **e** pelo núcleo. Se a vantagem
   não se repete, fica o padrão.
   - Exemplo real: o raciocínio baixo do 3.5-flash empatou na Q3 e perdeu 19pp de núcleo
     na Q4, e foi descartado.
4. **Generalizar** fora da área de afinação (Psicologia), com as configurações escolhidas
   em CC, sem reajustar.
5. **Escalar**: votação, documento longo em pedaços e fim a fim (KB de CC inteira +
   bateria de busca). Cada KB variante é construída, testada e tem os crescidos apagados
   antes da próxima.

## 9. Fim a fim

`kb_variante.py` reextrai **todas** as obras de CC com um modelo e um prompt. Depois tira
da KB de produção os fatos binários dessas obras e põe os novos no lugar. Projetos,
bancas, disciplinas e TBox ficam iguais, então a diferença entre as variantes é só o
extrator. Uma reextração de controle com o modelo de produção mede quanto reextrair, por
si só, já muda. Cada KB roda a bateria em **processo próprio**, porque os caches da busca
vivem por processo.

## 10. Ameaças à validade

| ameaça | efeito | o que fizemos |
|---|---|---|
| Uma família de modelos (Gemini) | não generaliza a outros provedores | escada dentro da família; Ollama no fim |
| Uma área principal (CC), com CSO | o vocabulário controlado é rico só em CC | Psicologia como controle |
| Gabarito pequeno onde há resumo (32 obras) | Q4/Q6 indicativos | amostra Q3 (98) e ruído (153) para o principal |
| Palavra-chave do autor incompleta | precisão é limite inferior | relatar recall, precisão e «acerta» juntos |
| Casamento PT↔EN por embedding | limiar arbitrário | calibração à mão; sensibilidade 0,70/0,80 |
| Núcleo vem dos modelos fortes | favorece quem está nele | células marcadas; comparar o mesmo modelo entre prompts |
| Não determinismo (temperatura 0,2) | uma rodada pode enganar | piso de ruído medido; repetições na votação |
| Modelos mudam com o tempo | o resultado envelhece | data de cada rodada nos dados; prompts literais guardados |
| Preços mudam | o custo envelhece | tokens brutos guardados; preço é parâmetro |
| Concordância ≠ acerto na busca | estabilidade não é qualidade | relatar como estabilidade; acerto da busca fica como trabalho futuro |
| Afinar e avaliar na mesma amostra | sobreajuste do prompt | validação em amostra independente (seção 8) |
| Ruído diferente por modelo | uma regra única de «x pp» erra nos dois sentidos | ruído medido por modelo (r1–r3); sinal = fora da faixa do próprio modelo |
| Rodadas que se influenciam pelo grafo | a ordem dos experimentos mudaria o resultado | base fixa + isolamento por etiqueta + apagar ao fim; teste de deriva |
| Hardware dos modelos locais (6 GB) | só modelos pequenos cabem 100% na GPU | pré-voo por modelo; o que não cabe é relatado, não rodado na CPU |

## 11. Exemplos

Cada resultado agregado vem acompanhado de **casos concretos**, bons e ruins, tirados dos
próprios dados (`EXEMPLOS.md`):
- a mesma obra com o que cada modelo extraiu, ao lado das palavras-chave do autor;
- obra devolvida vazia;
- conceito copiado da lista sem estar no texto;
- erro de sentido;
- colapso com texto longo;
- excesso de conceitos.
