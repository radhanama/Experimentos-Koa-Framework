# Small Models, Explicit Knowledge — reproduction material

Artifacts of the paper *Small Models, Explicit Knowledge: Per-Model Prompt Calibration for
Ontology-Grounded Extraction* (Mesiano, Seabra, Schwabe, Lifschitz). The paper is in
`latex-edbt/` (PDF: `artigo-slm-koa-edbt.pdf`). The rest of this README and the notes are in
Portuguese; the table at the end maps the Portuguese identifiers to the English names used in
the paper.

| path | content |
|---|---|
| `prompts/` | the literal prompt of every configuration, as sent to the model |
| `dados/` | stored output of every run (one record per work and concept) and the answers of the 34 search questions over each knowledge base |
| `dados/por_obra/` | author-keyword reference and per-work scores behind the tables |
| `analise_ic.py`, `ICS.md` | recomputes every confidence interval in the paper from the stored files, without any model call |
| `codigo/` | experiment scripts and the extractor as it was when the experiments ran |
| `bndes/` | BNDES instance: protocol, prompts, evaluation code and per-contract scores (no contracts, model outputs or reference outputs, which reproduce BNDES documents) |
| `RESULTADOS.md`, `METODOLOGIA.md` | every run with its conditions and metrics; the method in detail |

---

# Modelos menores na extração guiada por ontologia — material de reprodução

Material do artigo sobre o uso de LLMs mais baratos na metodologia KOA (Seabra, 2026)
aplicada ao QuemPUC: onde a qualidade cai, por quê, e como a instrução precisa mudar
de um modelo para outro.

> A. Seabra, *Constructing and Exploring Knowledge for Decision Support*,
> tese de doutorado, PUC-Rio, 2026. Orientador: Sérgio Lifschitz; coorientador: Daniel Schwabe.

## O que tem aqui

| caminho | conteúdo |
|---|---|
| `METODOLOGIA.md` | **A metodologia em detalhe**: sistema medido, modelos, fatores, amostras, métricas, ruído, protocolo afinar → validar → escalar, ameaças à validade |
| `RESULTADOS.md` | **Tabela única de resultados**: cada rodada de cada experimento, com as condições e todas as métricas (cobertura, conceitos, tokens, US$, acerto contra o autor, núcleo) |
| `EXEMPLOS.md` | **Casos concretos**, bons e ruins, escolhidos por regra fixa: a mesma obra nos 5 modelos, obra vazia, cópia da lista, excesso, documento longo, erro de sentido |
| `ANEXOS.md` | **Anexos do artigo**, gerados dos arquivos: parâmetros fixos, cada prompt e cada variante, que prompt cada modelo recebeu em cada experimento, o perfil medido de cada modelo e os preços |
| `PERFIS.md` | Perfil de comportamento de cada modelo e a instrução que compensa o desvio de cada um |
| `COMANDOS.md` | O comando exato de cada experimento |
| `prompts/` | Os prompts **inteiros** como vão para a API, em cada variante e modo de vocabulário, com professor e obras reais |
| `dados/` | O resultado bruto de cada experimento (JSON), inclusive os pares (obra, conceito) de cada célula |
| `codigo/experimentos/` | Os scripts dos experimentos |
| `codigo/quempuc/` | O extrator do QuemPUC que os scripts instrumentam, e o commit de onde veio (`COMMIT`) |
| `codigo/vm/` | Os scripts que encadearam as rodadas na VM, com todas as células |
| `latex-edbt/` | **O artigo no formato da EDBT** (acmart sigconf, A4), a versão corrente; `latex-en-v2/` é a anterior, no modelo da PUC |
| `ICS.md`, `analise_ic.py` | Intervalos de confiança e comparações pareadas de todas as tabelas, e o script que os gera |
| `bndes/` | **Caso BNDES** (contratos): prompts, protocolo, código, avaliação e resultados — sem os contratos, que são documentos do BNDES (ver `bndes/README.md`) |
| `notas/artigo-modelos.md` | O caderno do experimento: método, resultados, leitura de cada passo, estado da arte |

## Intervalos de confiança (sem chamada de geração)

`python3 analise_ic.py` recalcula, só a partir das saídas guardadas, todo intervalo que o artigo
traz: Wilson para cada taxa, bootstrap pareado para cada diferença (semente fixa), McNemar, a
comparação «uma configuração para todos × uma por modelo», a busca de ponta a ponta e o BNDES.
Escreve `ICS.md` e `dados/ics.json`. Entradas: `dados/por_obra/` (acerto obra a obra de cada
célula e o gabarito das palavras-chave dos autores, gerados no contêiner por
`gabarito_autores.py avaliar --por-obra`), `dados/e2e_*.json` e `bndes/dados/analise_fase2.json`.

## Names used in the paper (English) and identifiers in this repository (Portuguese)

| paper | repository | | paper | repository |
|---|---|---|---|---|
| `default` | `padrao` | | `uses_method` | `usa_metodo` |
| `separate` | `separado` | | `applies_to` | `aplica_em` |
| `short-ids` | `idcurto` | | `proposes` | `propoe` |
| `batch5` | `lote5` | | `evaluates` | `avalia` |
| `closed` | `fechado` | | `extends` | `estende` |
| `open` | `aberto` | | no list | vocabulário `nenhum` |
| minimal reasoning | `pensar:minimal` | | list of 30 candidates | vocabulário `emb30` |

`central`, `top3`, `literal` and `has_subject_area` are the same in both. Samples: tuning =
`cen_afinar` + `cen_local`; validation = `cen_validar` + `cen_validar_local`; Psychology =
`cen_psicologia` + `cen_psicologia_local`.

## Como reproduzir

Os experimentos instrumentam o pipeline do QuemPUC sem mudá-lo: trocam, em tempo de
execução, o modelo, a lista de candidatos do vocabulário, o corte do texto e a instrução
(`modelos_extracao.rodar`). Para rodar de novo é preciso:

1. **O QuemPUC** no commit de `codigo/quempuc/COMMIT`, com o contêiner de pé.
2. **O grafo Neo4j** com os currículos Lattes dos docentes e a ontologia (CSO + VIVO +
   conceitos crescidos). Os currículos são públicos, mas a carga é a do QuemPUC.
3. **Uma chave da API Gemini** na variável de ambiente do contêiner (nunca em arquivo).
4. Copiar `codigo/experimentos/*.py` para `/app/scripts/experimentos/` e rodar os comandos
   de `COMANDOS.md`, um de cada vez.

**Sem o grafo**, ainda dá para:
- refazer toda a análise sobre `dados/` (`centralidade.py`, `posicao_lote.py`, `cascata.py`);
- mandar os prompts de `prompts/` para qualquer modelo e comparar com os pares em `dados/`.

**Custo de referência:** reextrair as 7.276 obras de Ciência da Computação com o
2.5-flash-lite custou cerca de US$ 0,38 (556 mil tokens de entrada, 813 mil de saída).

## Decisões de método

- **Sem LLM-juiz.** Na nossa bateria, trocar o juiz muda o resultado mais do que trocar o
  sistema (±7pp). As medidas são objetivas e pareadas: mesmas obras para todo modelo,
  concordância por par (obra, conceito), núcleo dos modelos fortes, e palavras-chave
  escritas pelos próprios autores no Lattes como gabarito.
- **Piso de ruído medido.** O mesmo modelo, rodado 3 vezes, concorda ~0,68 por par; as
  métricas contra o autor variam ±2pp. Diferença menor que isso não é resultado.
- **Prompt calibrado por modelo antes da escala.** Cada modelo é afinado numa amostra
  pequena (`codigo/vm/afinar.sh`). O critério de escolha foi fixado antes de ver os
  resultados: acerto contra o autor, com cobertura ≥ 0,90. O vencedor é validado em
  outra amostra, e só então roda no corpus inteiro. O prompt de produção só é trocado
  quando o vencedor ganha acima do ruído. Detalhes em `notas/artigo-modelos.md`, passo 17.
- **Temperatura 0,2**, a de produção. Não usamos 0 para medir o sistema como ele roda.

## Atualizar

```bash
./sincronizar.sh ../quempuc    # traz código, dados e notas; regenera ANEXOS.md
```

## Dados pessoais

`dados/` e `prompts/` contêm nomes de docentes e títulos/resumos de produções, tirados
dos currículos Lattes públicos. A tese do Antony e a proposta usada nos testes de texto
longo **não** estão aqui; só os resultados.
