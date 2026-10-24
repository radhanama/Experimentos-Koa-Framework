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

Família Gemini, nos tiers disponíveis em outubro de 2026:

| modelo | papel no estudo |
|---|---|
| `gemini-2.5-flash-lite` | **produção** — o mais barato da família |
| `gemini-2.5-flash` | teto de qualidade da família 2.5 |
| `gemini-3.5-flash` | referência da busca; o mais forte testado |
| `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite` | os «mais fracos» da geração nova |

As gerações 1.5 e 2.0 foram aposentadas pelo Google. Modelos locais via Ollama
(`qwen2.5:3b` e `0.5b`) ficam para o fim. Os preços estão no Anexo E.

## 4. Fatores manipulados

| fator | níveis | pergunta |
|---|---|---|
| modelo | os 5 acima | Q1 |
| obras por chamada (lote) | 25, 80, 100, 300; 1 e 8 nos pedaços de documento | Q2 |
| vocabulário no prompt | `nenhum`, `emb10/30/100/300`, `grande:2000`, `controlada` (15 mil), `tudo` (36 mil) | Q3 |
| texto por obra | só título; resumo cortado em 300 ou 1.200; resumo inteiro; documento de 1k a 643k caracteres | Q4 |
| LLM por etapa da busca | cada uma das 7 etapas com o modelo fraco, ou todas | Q5 |
| instrução | `padrao`, `central`, `top3`, `literal`, `conter` | Q6, Q7 |
| 2ª passagem | sem / com complemento dirigido (`+completar`) | Q7 |
| repetição | r1–r3 (ruído, votação) | — |

## 5. Amostras

Toda amostra é **determinística**:
- professores da área com ≥ N obras, ordenados por número de obras e depois por nome;
- obras de cada professor ordenadas por uid.

Todo modelo e toda condição veem **as mesmas obras**. Por isso, as comparações são
pareadas. Obra em coautoria entre dois professores da amostra é enviada duas vezes, mas
conta uma só nas métricas.

| amostra | definição | envios / obras distintas | com gabarito do autor | usada em |
|---|---|---|---|---|
| ruído | 6 professores × 40 obras, CC | 240 / 229 | 153 | piso de ruído |
| Q3 (afinação) | 3 × 40, CC | 120 / 114 | 98 | Q3, cascata, **afinação do prompt** |
| Q4 (validação) | 4 × 40, CC, só obras com resumo | 130 / 125 | 32 | Q4, Q6, F2, **validação do prompt** |
| contexto | os 2 mais prolíficos × 300, CC | 600 / 527 | — | Q2, posição no lote |
| texto longo | 10 × 12, todas as áreas, resumo ≥ 2.000 caracteres | 120 | — | F1 |
| documento | a tese de Seabra (2026), 643 mil caracteres; uma proposta de tese | 1 | — | F3, F4, F5 |
| CC inteira | 58 professores, todas as obras | 8.160 / 7.276 | — | fim a fim |
| Psicologia | 5 × 40, Psicologia | — | — | outra área (passo 18) |

## 6. Métricas

**Nenhuma métrica usa LLM-juiz.** Na nossa própria bateria, trocar o modelo-juiz muda o
resultado mais do que trocar o sistema (±7pp, com o pódio invertido). Todas as métricas
são objetivas e reproduzíveis.

### 6.1 Estruturais (por célula)

- **cobertura**: obras distintas com ≥ 1 fato ÷ obras distintas enviadas. O prompt exige
  todas.
- **c/obra**: pares (obra, conceito) ÷ obras.
- **controlados**: conceitos distintos que são do vocabulário controlado (CSO/VIVO, não
  crescidos), em número absoluto. Usamos o número absoluto porque a fração engana quando
  o total cai.
- **papel_fora**: papéis fora dos 6, descartados.
- **tokens e custo**: tokens reais cobrados (`usageMetadata`) de entrada, saída e
  raciocínio, × preço por milhão (Anexo E). Raciocínio é cobrado como saída.

### 6.2 Concordância

**Jaccard** dos pares (obra, conceito) contra a referência. Lê-se contra o **teto de
ruído** (~0,68, o mesmo modelo contra si mesmo), não contra 1,0.

### 6.3 Núcleo dos modelos fortes (Q6)

O **núcleo** de uma obra = conceitos que ≥ 2 dos 3 modelos fortes (2.5-flash-lite,
2.5-flash, 3.5-flash; prompt padrão) extraíram. Os rótulos são normalizados em caixa,
acento, plural e separador.
- `acerta núcleo`: obras em que o modelo pegou ≥ 1 conceito do núcleo;
- `recall núcleo`: fração do núcleo extraída;
- `confirm`: fração dos conceitos do modelo que algum forte também extraiu.

As células que fazem parte do próprio núcleo saem favorecidas e são marcadas.

### 6.4 Gabarito dos autores (acerto)

O XML do Lattes traz até 6 `PALAVRAS-CHAVE` por produção, escritas **pelo próprio
autor**. A ingestão do QuemPUC não as usa, então elas servem de gabarito independente.
Para montar o gabarito, as obras são casadas com o grafo por título normalizado. Em CC,
51% das produções têm palavras-chave (4.289 de 8.478); em Psicologia, 2.102 de 4.997.

O autor escreve em português e o extrator em inglês. Por isso, uma palavra-chave «bate»
com um conceito quando a similaridade de embedding é ≥ 0,75. O limiar foi calibrado à
mão sobre pares reais (`calibrar`): «Redes Neurais» ↔ neural networks dá 0,75 e
«Interpretação Sísmica» ↔ seismic interpretation dá 0,85; abaixo de ~0,70 aparecem
vizinhos errados. Os resultados com 0,70 e 0,80 servem de sensibilidade; a ordem entre
modelos não muda.

- `rec`: palavras do autor achadas entre os conceitos;
- `prec`: conceitos que batem com alguma palavra do autor. É um limite **inferior**,
  porque o autor dá poucas palavras;
- `acerta`: obras com ≥ 1 palavra do autor achada.

O denominador é toda obra da amostra com gabarito; as obras não respondidas contam.

### 6.5 Busca

A bateria tem 34 perguntas em cinco grupos:
- tema;
- confirmação;
- pessoa;
- composta, com conjunção, negação e recorte temporal;
- robustez e recusa.

Cada rodada é comparada com a referência (3.5-flash em todas as etapas) em três medidas:
mesma **intenção**, **jaccard** dos conceitos ancorados e **jaccard do top-3** de pessoas.
Rodar a referência duas vezes dá o piso de ruído.

Concordância não é acerto. A bateria mede a estabilidade da resposta.

## 7. Ruído e decisão

- **Piso de ruído medido**, não suposto: o modelo de produção, 3 vezes nas mesmas 240
  obras, com temperatura 0,2.
  - O jaccard entre execuções fica em 0,65–0,70, e só 55% dos pares aparecem nas 3.
  - As métricas agregadas variam ~2pp: contra o autor, rec 0,27–0,28, prec 0,34–0,36,
    acerta 0,58–0,60.
- **Regra de leitura:** diferença agregada > ~4pp é sinal. Entre 2 e 4pp é tendência.
  Abaixo de 2pp é ruído.
- **Temperatura 0,2**, a de produção. Medimos o sistema como ele roda, não um sistema
  determinístico que não existe.

## 8. Protocolo: afinar → validar → escalar

1. **Afinar** o prompt de cada modelo na amostra Q3: 4 modelos × 5 instruções, mais a 2ª
   passagem e mais `nenhum` nos lite.
2. **Critério de escolha, fixado antes de ver os resultados:**
   - elegível com cobertura ≥ 0,90;
   - primário: `acerta` contra o autor;
   - desempate dentro de 2pp: F1 contra o autor e depois tokens de saída;
   - o prompt de produção só é trocado se o vencedor ganhar por mais de 2pp.
3. **Validar** o vencedor na amostra Q4, que tem outros professores e só obras com
   resumo, pelo núcleo e pelo gabarito. Se a vantagem não se repetir, fica o padrão.
4. **Escalar em degraus:**
   - amostras para explorar (votação, outra área, documento em pedaços);
   - a bateria de busca sobre KBs de CC inteira;
   - uma rodada final em CC inteira com a configuração vencedora de cada modelo.

Assim o resultado mede o modelo com o melhor prompt que ele tem, não o prompt do modelo
forte aplicado ao fraco.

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

## 11. Exemplos

Cada resultado agregado vem acompanhado de **casos concretos**, bons e ruins, tirados dos
próprios dados (`EXEMPLOS.md`):
- a mesma obra com o que cada modelo extraiu, ao lado das palavras-chave do autor;
- obra devolvida vazia;
- conceito copiado da lista sem estar no texto;
- erro de sentido;
- colapso com texto longo;
- excesso de conceitos.
