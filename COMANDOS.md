# Comandos de cada experimento

Os comandos rodam dentro do contêiner do QuemPUC (`docker exec quempuc-app-1 python3
/app/scripts/experimentos/...`). Aqui aparecem sem esse prefixo. Rodam um de cada vez:
duas cargas de API ao mesmo tempo disputam cota e contaminam a medida de tempo.

`M=gemini-2.5-flash-lite,gemini-3.1-flash-lite,gemini-3.5-flash-lite,gemini-2.5-flash,gemini-3.5-flash`

## Primeira rodada (Q1–Q6)

```bash
# Piso de ruído: o modelo de produção 3× sobre as mesmas obras
modelos_extracao.py --modelos gemini-2.5-flash-lite,gemini-2.5-flash-lite,gemini-2.5-flash-lite \
    --amostra 6 --max-obras 40 --saida /tmp/ruido_extracao.json

# Q3 — vocabulário no contexto (emb30 × nenhum × grande:2000)
grade_modelos.py --modelos $M --etapa B --amostra 3 --max-obras 40 --saida /tmp/grade_vocab.json

# Q2/Q4 — obras por chamada
grade_modelos.py --modelos gemini-2.5-flash-lite,gemini-3.5-flash-lite,gemini-3.5-flash \
    --etapa A --lotes 25,100,300 --amostra 2 --max-obras 300 --saida /tmp/grade_contexto.json

# Q4 — só título × título+resumo (só obras com resumo)
modelos_extracao.py --modelos $M --amostra 4 --max-obras 40 --so-com-resumo --texto titulo \
    --saida /tmp/q4_titulo.json
modelos_extracao.py --modelos $M --amostra 4 --max-obras 40 --so-com-resumo --texto titulo+resumo \
    --saida /tmp/q4_resumo.json

# Q5 — cada etapa da busca com o modelo fraco (bateria de 34 perguntas)
E=etapa:busca_extrair_entidades,etapa:busca_pessoa_ou_tema,etapa:busca_resolver_topico,etapa:busca_gerar_consulta,etapa:busca_executar_consulta,etapa:busca_evidencia_combinada,etapa:busca_explicar_evidencia
busca_por_etapa.py --forte gemini-3.5-flash --fraco gemini-3.1-flash-lite \
    --plano ref,ref,todas:gemini-2.5-flash-lite,todas:gemini-3.1-flash-lite,todas:gemini-3.5-flash-lite,todas:gemini-2.5-flash,$E \
    --saida /tmp/q5_busca.json

# Q6 — prompt «central»
modelos_extracao.py --amostra 4 --max-obras 40 --so-com-resumo --prompt central \
    --modelos gemini-3.1-flash-lite,gemini-3.5-flash-lite,gemini-2.5-flash-lite,gemini-3.5-flash \
    --saida /tmp/q6_central.json
```

## Segunda rodada (passos 8–18)

As listas de células completas estão nos scripts de `codigo/vm/`:

| passo | script | saída |
|---|---|---|
| 8 / F1–F4 — texto, ontologia, tese, proposta | `codigo/vm/cenarios.sh` | `cen_texto`, `cen_ontologia`, `cen_tese`, `cen_proposta` |
| 11 — fim a fim (KB reextraída + bateria) | `codigo/vm/fim_a_fim.sh` | `kb_*.pl.json`, `e2e_*.json` |
| 15/17 — prompt por modelo e votação | `codigo/vm/rodada3.sh` | `cen_prompts` |
| 18 — Psicologia | `codigo/vm/rodada3.sh` | `cen_psicologia` |
| 8 / F5 — tese em pedaços | `codigo/vm/rodada4.sh` | `cen_tese_pedacos_l{1,8}` |

Análises sem chamada de geração (rodam fora do contêiner, sobre `dados/`, exceto o
gabarito, que precisa dos zips do Lattes e do embedder):

```bash
# Q6 — núcleo dos modelos fortes
centralidade.py dados/q4_resumo.json dados/q6_prompt_central.json \
    --gabarito gemini-2.5-flash-lite,gemini-2.5-flash,gemini-3.5-flash

# Passo 9 — posição no lote
posicao_lote.py dados/grade_contexto.json --ordem dados/ordem_contexto.json

# Passo 10 — gabarito dos autores (contêiner)
gabarito_autores.py construir --saida /tmp/gabarito_autores.json
gabarito_autores.py construir --area Psicologia --saida /tmp/gabarito_psicologia.json
for L in 0.75 0.70 0.80; do
  gabarito_autores.py avaliar dados/ruido_extracao.json --limiar $L --uids /tmp/uids_ruido.json
  gabarito_autores.py avaliar dados/grade_vocab.json --limiar $L --uids dados/uids_vocab.json
  gabarito_autores.py avaliar dados/q4_resumo.json dados/q6_prompt_central.json dados/q4_titulo.json \
      --limiar $L --uids dados/uids_q4.json
done

# Passo 12 — cascata (offline, sobre as células já rodadas)
for F in gemini-2.5-flash gemini-3.5-flash; do
  cascata.py dados/grade_vocab.json --base gemini-2.5-flash-lite --forte $F \
      --uids dados/uids_vocab.json --saida dados/cascata_vocab_${F#gemini-}.json
done
cascata.py dados/grade_vocab.json --base gemini-3.5-flash-lite --forte gemini-2.5-flash-lite \
    --uids dados/uids_vocab.json --saida dados/cascata_vocab_35lite.json

# Passo 14 — CSO Classifier (sem LLM; venv com cso-classifier 4.0.1 + en_core_web_sm)
baseline_cso.py

# Prompts do Anexo B (contêiner; só embeddings)
exportar_prompts.py --dir prompts
```
