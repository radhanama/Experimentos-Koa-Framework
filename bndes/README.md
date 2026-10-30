# Caso BNDES — modelos mais fracos no onboarding de contratos

Segunda instância do artigo: a metodologia KOA aplicada a contratos de serviços de TI do BNDES,
com os notebooks da tese (Seabra, 2026). Testa o **Semantic Onboarding** (nb3: texto do contrato →
ABox Prolog) e o **Ontological Unpacking** (nb5: necessidades de informação → conceitos e
perguntas; nb6: semantic ground) com os mesmos modelos do estudo QuemPUC e o mesmo protocolo
(calibração por modelo na afinação, validação em contratos independentes, ruído medido por modelo).

## O que tem aqui

| caminho | conteúdo |
|---|---|
| `PROTOCOLO.md` | Protocolo pré-registrado: contratos de afinação e validação, modelos, variações, critério de escolha (com inércia), e o registro datado de cada mudança feita durante a execução (§10) |
| `RESULTADOS.md` | Resultados: correção da métrica (v1 × v2), origem dos itens inventados, nb3 padrão × calibrado, exemplo compacto (exploratório), nb5, nb6, como os modelos falham, gasto |
| `RESULTADOS_fase3.md` | Fase 3 (exploratória): ajuste iterativo do prompt por modelo a partir dos erros — guias v1–v5 (`prompt_guides.py`), continuação com o contrato; nenhum ganho além do ruído; placar em `dados/placar_fase3.txt` |
| `VALIDACAO_REFERENCIA.md` | Validação manual da referência do autor da tese contra o texto dos contratos (precisão e recall em três níveis) |
| `prompts/` | Os prompts do nb3 **como são enviados** em cada configuração escolhida, montados sobre um contrato, com o texto do contrato e o exemplo trocados por marcadores |
| `dados/` | Métricas agregadas por execução e por contrato (`analise_fase2.json`; `analise_v1_antes_v2.json` = antes da correção), tabelas completas e a seleção v1/v2 |
| `codigo/notebook_port/` | Reprodução dos notebooks (prompts e funções copiados dos notebooks), os ajustes opcionais (`modifiers.py`), a avaliação determinística (`evaluate.py`), o protocolo (`fase2.py`) e o relatório; `COMMIT` = versão usada |
| `codigo/validacao/` | Roteiro da validação manual (`rotular.py`) e a lista dos 21 itens verificados por contrato (`checklist.json`) |
| `codigo/renderizar_prompts.py` | Gera `prompts/` a partir dos notebooks e das configurações |
| `sincronizar.sh` | Traz tudo isso do projeto de trabalho e confere que não há chaves nem nomes de máquina |

## O que NÃO está aqui, e por quê

**Os contratos, as saídas dos modelos e as referências do autor da tese não estão incluídos.** São documentos do BNDES,
e as saídas e referências reproduzem o conteúdo deles (cláusulas, valores, partes). Pelo mesmo motivo os prompts trazem
marcadores no lugar do texto do contrato e do exemplo (que é a saída de outro contrato), e a validação manual traz só o
resumo (o gabarito com citações literais fica fora). As métricas, o código e os prompts bastam para conferir a
análise; para rodar de novo é preciso ter acesso ao material da tese.

## Como reproduzir (com o material da tese)

1. Colocar os contratos (`.txt`), as saídas de referência (`contratos_SEM_UFO`) e os modelos (`modelos/`) na pasta
   de dados que `codigo/notebook_port/cli.py` espera.
2. Chave da API Gemini no ambiente (`GOOGLE_API_KEY`), nunca em arquivo; para os locais, Ollama com o modelo
   inteiro na GPU (o cliente recusa rodar se não couber).
3. `python -m koa.notebook_port.fase2 run --model <modelo> --configs <config> --set tuning10|validation10 --reps N`,
   depois `fase2 finish --model <modelo> --metric primary_v2` (refino + validação) e `analise_fase2.py` / `relatorio_fase2.py`.
