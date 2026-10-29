# Referência do Antony (SEM_UFO) — precisão e recall contra o gabarito manual

_26/10/2026 · anotador: agente Claude (Opus), sem LLM externo · gabarito (Parte A) fechado antes de abrir a referência._

## Como foi medido

- **Precisão**: fatos `contract_clause_fact` *específicos do contrato* (valor normalizado fora do boilerplate = presente em ≥ 3 das 66 SEM_UFO; `evaluate.boilerplate_values` via `cli.boilerplate()`), até 15 por contrato, sorteados com `random.Random("validacao|"+contrato).sample(range(n), min(15, n))` sobre a lista na ordem do arquivo (`rotular.amostra_contrato`). Cada fato foi conferido no texto do contrato (cláusula + citação literal ≤ 30 palavras, verificada por script).
- Rótulos: `correct` (o contrato diz isso), `partial` (tema certo, detalhe errado/incompleto **ou tipo de fato trocado**), `unsupported` (não está no contrato), `wrong` (contradiz).
- **Recall**: para cada contrato × item do gabarito (21 tipos), se algum fato da referência (qualquer `contract_metadata` ou `contract_clause_fact`, não só os sorteados; `contract_clause` é cópia do texto e não conta) traz o conteúdo: `captured` (todos os registros do gabarito), `partial` (alguns), `missed` (nenhum). Julga conteúdo; tipo errado só pesa na precisão.

## Precisão (amostra de fatos específicos)

| contrato | específicos | amostra | correct | partial | unsup. | wrong | P(correct) | P(c+p) |
|---|---|---|---|---|---|---|---|---|
| 011_2022 - Zoom (Storage Huawei) | 7 | 7 | 7 | 0 | 0 | 0 | 1.00 | 1.00 |
| 011_2023 - Multiplus (BIG-IP) | 9 | 9 | 8 | 1 | 0 | 0 | 0.89 | 1.00 |
| 012_2022 - VS Data Storages de backup | 9 | 9 | 9 | 0 | 0 | 0 | 1.00 | 1.00 |
| 026_2024 - Certificados INFOCONV, eSocial e e-CNPJ (Soluti) | 7 | 7 | 7 | 0 | 0 | 0 | 1.00 | 1.00 |
| 046_2024 - SENSEDIA S | 12 | 12 | 10 | 2 | 0 | 0 | 0.83 | 1.00 |
| 065_2021 - SOFTON | 13 | 13 | 11 | 2 | 0 | 0 | 0.85 | 1.00 |
| 190_2020 - DB3 (links Internet) | 21 | 15 | 11 | 4 | 0 | 0 | 0.73 | 1.00 |
| 200_2020 - ESEC | 19 | 15 | 14 | 1 | 0 | 0 | 0.93 | 1.00 |
| 218_2023 - Lotus ICT | 36 | 15 | 13 | 2 | 0 | 0 | 0.87 | 1.00 |
| 259_2020 - Mundivox (links Internet) | 14 | 14 | 11 | 3 | 0 | 0 | 0.79 | 1.00 |
| **total** | 147 | 116 | 101 | 15 | 0 | 0 | **0.871** (IC95% Wilson 0.80–0.92) | **1.00** |

Nenhum fato sorteado é inventado ou contraditório: os 15 `partial` são tipo de fato trocado (7) ou detalhe incompleto/deslocado (8).

## Recall contra o gabarito — nível (b): fatos estruturados do nb3

_Números originais, mantidos. São o recall dos `contract_metadata`/`contract_clause_fact` da SEM_UFO; não descrevem o pipeline inteiro — ver a seção de três níveis abaixo._

### Por tipo de item (n = contratos em que o item existe)

| item | n | captured | partial | missed | recall estrito | recall (parcial = 0,5) |
|---|---|---|---|---|---|---|
| dados_pessoais_lgpd | 6 | 0 | 3 | 3 | 0.00 | 0.25 |
| rescisao | 10 | 0 | 8 | 2 | 0.00 | 0.40 |
| subcontratacao | 10 | 3 | 0 | 7 | 0.30 | 0.30 |
| auditoria_fiscalizacao | 10 | 3 | 7 | 0 | 0.30 | 0.65 |
| desligamento_dados | 10 | 6 | 4 | 0 | 0.60 | 0.80 |
| penalidades | 10 | 6 | 4 | 0 | 0.60 | 0.80 |
| seguranca_info | 10 | 6 | 4 | 0 | 0.60 | 0.80 |
| sigilo | 10 | 6 | 4 | 0 | 0.60 | 0.80 |
| acesso_fisico | 8 | 5 | 3 | 0 | 0.62 | 0.81 |
| garantia_contratual | 7 | 6 | 1 | 0 | 0.86 | 0.93 |
| acesso_logico | 10 | 9 | 1 | 0 | 0.90 | 0.95 |
| foro_lei | 10 | 9 | 1 | 0 | 0.90 | 0.95 |
| valor | 10 | 9 | 1 | 0 | 0.90 | 0.95 |
| niveis_servico | 10 | 10 | 0 | 0 | 1.00 | 1.00 |
| numero | 10 | 10 | 0 | 0 | 1.00 | 1.00 |
| objeto | 10 | 10 | 0 | 0 | 1.00 | 1.00 |
| pagamento | 10 | 10 | 0 | 0 | 1.00 | 1.00 |
| partes | 10 | 10 | 0 | 0 | 1.00 | 1.00 |
| reajuste | 10 | 10 | 0 | 0 | 1.00 | 1.00 |
| vigencia | 10 | 10 | 0 | 0 | 1.00 | 1.00 |
| **geral** | 191 | 138 | 41 | 12 | **0.723** | **0.830** |

`seguro` (apólice de responsabilidade civil) não existe em nenhum dos 10 contratos (só seguro-garantia como modalidade de garantia) e fica fora do recall.

### Por contrato

| contrato | itens | recall estrito | recall (parcial = 0,5) |
|---|---|---|---|
| 011_2022 - Zoom (Storage Huawei) | 20 | 0.70 | 0.80 |
| 011_2023 - Multiplus (BIG-IP) | 19 | 0.74 | 0.84 |
| 012_2022 - VS Data Storages de backup | 20 | 0.60 | 0.75 |
| 026_2024 - Certificados INFOCONV, eSocial e e-CNPJ (Soluti) | 18 | 0.78 | 0.83 |
| 046_2024 - SENSEDIA S | 19 | 0.74 | 0.84 |
| 065_2021 - SOFTON | 19 | 0.63 | 0.82 |
| 190_2020 - DB3 (links Internet) | 19 | 0.79 | 0.87 |
| 200_2020 - ESEC | 18 | 0.78 | 0.89 |
| 218_2023 - Lotus ICT | 20 | 0.70 | 0.82 |
| 259_2020 - Mundivox (links Internet) | 19 | 0.79 | 0.84 |

**Leitura (nível b)**: a referência é forte no que é cabeçalho e cláusula financeira (partes, número, objeto, valor, vigência, pagamento, reajuste, níveis de serviço: 10/10) e fraca justamente nos itens que a decisão de criticidade de SI pergunta: **dados pessoais/LGPD (0/6 completos; 3 contratos sem nenhum fato da cláusula LGPD)**, **subcontratação (3/10)**, **auditoria/fiscalização (3/10)**, **rescisão (0/10 completos)**, desligamento/eliminação de dados e notificação de incidente (6/10).


## Recall em três níveis (correção de 26/10: o nb3 não termina nos fatos estruturados)

- **(a) cláusula** — o trecho do gabarito está no texto de algum `contract_clause` da SEM_UFO (comparação automática, normalizada). Preâmbulo/cabeçalho não é cláusula: esses registros herdam a marca de (b).
- **(b) fato nb3** — `contract_metadata`/`contract_clause_fact` (a tabela anterior).
- **(c) COM_UFO** — o conteúdo aparece em alguma `legal_relation_instance` do COM_UFO (arquivo conferido pelo `source_file` do trace) ou no `contract_metadata` que o COM_UFO copia. Relação no tema certo mas sem o valor do gabarito (montante, prazo, índice, nome do gestor) = `partial`. Julgamento manual, uma passada por contrato.
- **(b∪c)** — melhor marca entre b e c: o que a base do pipeline inteiro (SEM_UFO + COM_UFO) carrega.

Células: recall estrito / recall com parcial = 0,5.

| item | n | (a) cláusula | (b) fato nb3 | (c) COM_UFO | (b∪c) |
|---|---|---|---|---|---|
| dados_pessoais_lgpd | 6 | 1.00 / 1.00 | 0.00 / 0.25 | 0.00 / 0.50 | 0.00 / 0.50 |
| rescisao | 10 | 1.00 / 1.00 | 0.00 / 0.40 | 0.00 / 0.50 | 0.00 / 0.50 |
| auditoria_fiscalizacao | 10 | 0.90 / 0.95 | 0.30 / 0.65 | 0.00 / 0.50 | 0.30 / 0.65 |
| desligamento_dados | 10 | 0.90 / 0.95 | 0.60 / 0.80 | 0.30 / 0.65 | 0.60 / 0.80 |
| penalidades | 10 | 1.00 / 1.00 | 0.60 / 0.80 | 0.00 / 0.50 | 0.60 / 0.80 |
| acesso_fisico | 8 | 0.88 / 0.88 | 0.62 / 0.81 | 0.12 / 0.12 | 0.62 / 0.81 |
| sigilo | 10 | 0.90 / 0.95 | 0.60 / 0.80 | 0.60 / 0.80 | 0.70 / 0.85 |
| subcontratacao | 10 | 1.00 / 1.00 | 0.30 / 0.30 | 0.80 / 0.90 | 0.80 / 0.90 |
| seguranca_info | 10 | 0.90 / 0.95 | 0.60 / 0.80 | 0.80 / 0.90 | 0.80 / 0.90 |
| garantia_contratual | 7 | 1.00 / 1.00 | 0.86 / 0.93 | 0.00 / 0.50 | 0.86 / 0.93 |
| acesso_logico | 10 | 0.90 / 0.90 | 0.90 / 0.95 | 0.40 / 0.65 | 0.90 / 0.95 |
| valor | 10 | 1.00 / 1.00 | 0.90 / 0.95 | 0.00 / 0.50 | 0.90 / 0.95 |
| foro_lei | 10 | 1.00 / 1.00 | 0.90 / 0.95 | 0.60 / 0.80 | 1.00 / 1.00 |
| niveis_servico | 10 | 0.90 / 0.95 | 1.00 / 1.00 | 0.90 / 0.95 | 1.00 / 1.00 |
| numero | 10 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| objeto | 10 | 1.00 / 1.00 | 1.00 / 1.00 | 0.40 / 0.70 | 1.00 / 1.00 |
| pagamento | 10 | 0.90 / 0.90 | 1.00 / 1.00 | 0.00 / 0.50 | 1.00 / 1.00 |
| partes | 10 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| reajuste | 10 | 1.00 / 1.00 | 1.00 / 1.00 | 0.00 / 0.50 | 1.00 / 1.00 |
| vigencia | 10 | 1.00 / 1.00 | 1.00 / 1.00 | 0.10 / 0.55 | 1.00 / 1.00 |
| **geral** | 191 | **0.96 / 0.97** | **0.72 / 0.83** | **0.37 / 0.66** | **0.77 / 0.88** |

**Leitura**:
- **(a) ≈ 0,96**: a segmentação em cláusulas do nb3 guarda quase todo o texto relevante. As falhas vêm de um defeito de sintaxe na saída do Antony: em 011/2022 (Cl. 7ª) e 218/2023 (Cl. 11ª) o `contract_clause` termina com `');` em vez de `').`, e o fato seguinte é lido como `;/2`. O Prolog real faz o mesmo, então a cláusula some da base. 8 das 66 SEM_UFO têm declarações fundidas por `;` (011/22, 028/22, 046/21, 136/20, 159/21 AVP, 218/23, 225/24, 321/23); o `prolog_facts.read_statements` lê isso como um fato `;/2` válido, então o `evaluate` perde a cláusula e o fato seguinte sem acusar erro (`errors=0`). Outros 10 arquivos têm menos `contract_clause` lidos do que linhas brutas por outro motivo, que não investiguei.
- **(c) é muito menor que (b) no estrito (0,37)**: as relações legais nomeiam ações (`pay_contracted_party`, `provide_contractual_guarantee`, `set_contract_duration`) sem valores, e listas longas de obrigações foram projetadas só até ~10 itens (Cl. 11ª/10ª param no inciso X em quase todos os contratos — por isso acesso físico, revogação de acessos, BACEN e descarte de dados caem em (c)).
- **Onde (c) acrescenta**: subcontratação 0,30 → 0,80 (o COM_UFO tem `no_right_to_subcontract`/`subcontract_migration_training` onde o nb3 não tinha fato) e segurança da informação 0,60 → 0,80 (notificação de incidente de dados). Em **LGPD** os 3 contratos sem nenhum fato nb3 (011/22, 012/22, 046/24) passam a ter 9–10 relações da cláusula; mesmo assim o estrito continua 0, porque nenhum nível registra os **papéis controlador/operador** (nem a transferência internacional ou a controladoria independente), que estão no gabarito.
- **Rescisão** continua sem nenhum 'captured' em todos os níveis estruturados: falta sempre a mora > 90 dias (e, onde existe, o aviso de 30 dias).
- Conclusão para o artigo: "LGPD recall 0" vale para os fatos estruturados do nb3, não para o pipeline; no pipeline (b∪c) o conteúdo de LGPD está parcialmente presente em 6/6 contratos (0,50 com parcial = 0,5), e o texto está 100 % presente no nível de cláusula.

## Precisão das relações legais do COM_UFO (o que a tese avalia qualitativamente)

Amostra: até 15 `legal_relation_instance/4` por contrato da seção gerada, `random.Random("validacao-ufo|"+contrato)` (`rotular.amostra_ufo`), conferidas no texto com os mesmos 4 rótulos, **julgando também o tipo de relação e o portador**. Detalhes em `referencia_ufo_rotulos.json`.

| contrato | relações no arquivo | amostra | correct | partial | unsup. | wrong | P(correct) | P(c+p) |
|---|---|---|---|---|---|---|---|---|
| 011_2022 - Zoom (Storage Huawei) | 128 | 15 | 11 | 3 | 0 | 1 | 0.73 | 0.93 |
| 011_2023 - Multiplus (BIG-IP) | 122 | 15 | 14 | 1 | 0 | 0 | 0.93 | 1.00 |
| 012_2022 - VS Data Storages de backup | 133 | 15 | 12 | 1 | 0 | 2 | 0.80 | 0.87 |
| 026_2024 - Certificados INFOCONV, eSocial e e-CNPJ (Soluti) | 119 | 15 | 13 | 2 | 0 | 0 | 0.87 | 1.00 |
| 046_2024 - SENSEDIA S | 125 | 15 | 14 | 1 | 0 | 0 | 0.93 | 1.00 |
| 065_2021 - SOFTON | 142 | 15 | 14 | 1 | 0 | 0 | 0.93 | 1.00 |
| 190_2020 - DB3 (links Internet) | 114 | 15 | 13 | 2 | 0 | 0 | 0.87 | 1.00 |
| 200_2020 - ESEC | 113 | 15 | 13 | 2 | 0 | 0 | 0.87 | 1.00 |
| 218_2023 - Lotus ICT | 132 | 15 | 13 | 0 | 1 | 1 | 0.87 | 0.87 |
| 259_2020 - Mundivox (links Internet) | 122 | 15 | 13 | 2 | 0 | 0 | 0.87 | 1.00 |
| **total** | 1250 | 150 | 130 | 15 | 1 | 4 | **0.867** (IC95% 0.80–0.91) | **0.967** |

Erros (5 de 150 contradizem ou não têm base; mais 1 fora da amostra):
- **Portador trocado na LGPD** — 012/2022 `duty_to_omit, bndes, share_data_without_authorization` e, fora da amostra, 011/2022 `duty_to_omit, bndes, not_share_data_without_authorization` (pergunta do coordenador): **portador errado**. A Cl. 14 V diz que os dados "em hipótese alguma, poderão ser compartilhados … sem a prévia autorização do BNDES": quem precisa da autorização é o contratado. O mesmo padrão está em 026/2024 → 3 dos 6 contratos com LGPD.
- **Portador trocado no reajuste** — 218/2023 `duty_to_act, bndes, request_price_readjustment_revision_before_end`: a Cl. 8ª §4 diz "O CONTRATADO deverá solicitar o reajuste".
- **Sentido invertido** — 011/2022 `no_right_to_action, bndes, demand_strict_compliance`: a Cl. 21ª §2 diz que a tolerância "não constituirá renúncia … nem impedirá as partes de exercerem os seus direitos". 012/2022 `power, bndes, terminate_for_lack_of_area_release`: a falta de liberação de área é falha do BNDES (causa de extinção para o contratado).
- **Sem base** — 218/2023 `duty_to_omit, bndes, omit_late_iss_collection`.
- `partial` (15): poder/dever inventado sobre tema certo ("BNDES tem poder de definir a duração", "contratado deve respeitar o equilíbrio"), alteração "por acordo entre as partes" dada como permissão do BNDES, foro como `power` (com portador `unknown` em 259), exceções omitidas (sucessão "vedada, salvo…"), dupla negação (`no_right_to_omission` + `refrain_from_refusing_alteration`).

**Consistência de tipos (inconsistência da tese)**: nos 10 COM_UFO, ações de sigilo aparecem 45× como `duty_to_act` (`maintain_confidentiality…`, `limit_access…`) e 16× como `duty_to_omit` (`not_access_confidential_info…`, `not_use_confidential_info…`), muitas vezes **na mesma cláusula** — a mesma oscilação que a tese registra para 195/2022 (sigilo como `duty_to_omit` vs `duty_to_act`). Aqui cada fato é localmente defensável (a formulação do inciso é positiva ou negativa), por isso não os rotulei como erro; a ressalva é que consultas por tipo de relação vão separar obrigações equivalentes. Caso mais claro de inconsistência: 190/2020 tem `duty_to_act, not_offer_undue_advantage` **e** `duty_to_omit, omit_offering_undue_advantage` para o mesmo inciso (rotulado `partial`). Há 10 relações com portador `unknown` (quase todas foro).

Revisão humana: 5 relações UFO (2 wrong, 1 unsupported, 1 partial, 1 correct sorteado) acrescentadas a `revisao_referencia_autora.json/.md` (agora 29 itens).

## Erros mais frequentes nos fatos nb3 (com exemplos)

1. **Tipo de fato trocado** (7 de 15 `partial`): o texto é literal, mas a etiqueta do vocabulário congelado não corresponde.
   - 190/2020, 259/2020, 065/2021, 200/2020 — vedação de **cessão / título de crédito / subcontratação** registrada como `vedacao_aditivos` (que na TBox é a vedação de aditivos da Matriz de Riscos).
   - 046/2024 — `consequencia_recusa_prorrogacao: 'obter nova garantia no mesmo prazo'`: no §4 da Cl. 10ª quem recusa é o **garantidor** ("Recusando-se o garantidor a manter a garantia…").
   - 065/2021 — `consequencia_rescisao: 'não impede a extinção do Contrato pelo BNDES'`: é efeito da sanção (Cl. 16ª §3), não da rescisão.
2. **Valor incompleto ou com a condição cortada** (8 `partial`).
   - 190/2020 — `prazo_vigencia: '10 meses'`: é só o prazo de implantação ("até 10 (dez) meses"); o serviço contínuo vai "até 60 (sessenta) meses" (Cl. 2ª II).
   - 218/2023 — `cobertura_garantia: 'obrigações trabalhistas e previdenciárias'` sem "quando o objeto contratual demandar cessão de mão de obra com dedicação exclusiva" (Cl. 10ª §5 VI), condição que não se aplica a este contrato.
   - 259/2020 — `consequencia_descumprimento_niveis: 'aplicação das penalidades'`, sem a consequência principal ("índice de redução do preço", Cl. 4ª).
   - 011/2023 — CNPJ do tomador copiado com a nota de rodapé colada: `33.657.248/0001-892`.
3. **Omissão de cláusulas inteiras** (recall): nenhum fato da cláusula LGPD em 011/2022, 012/2022 e 046/2024; nenhum fato de extinção em 026/2024 e 259/2020; vedação/admissão de subcontratação ausente em 7 de 10 contratos.
4. **Fora da amostra (metadados e fatos boilerplate), achados ao conferir o recall** — não entram na precisão acima:
   - 026/2024 — `contract_metadata(…, objeto, 'inexistência de decisão administrativa final sancionadora')`: **errado** (vem da Cl. 15ª, equidade de gênero; o objeto é emissão de certificados).
   - 065/2021 — `foro: 'Rio de Janeiro'`: **sem suporte** — a Cl. Vigésima – Foro está cortada no .txt e não cita cidade (provável preenchimento pelo padrão dos demais contratos).
   - 200/2020 — chave de metadado inventada: o título inteiro "CLÁUSULA DÉCIMA PRIMEIRA – CONDUTA ÉTICA…" como chave.
   - 190/2020 — `prazo_validade_garantia: '10 dias úteis'` (é o prazo de anuência do garantidor) e `vedacao_aditivos: 'sucessão contratual'` (a sucessão é vedada *salvo* fusão/cisão/incorporação).

## Ressalvas

- Um só anotador (um modelo), sem segunda leitura ainda: `revisao_referencia_autora.json/.md` traz 24 rótulos (≈ 20 %, estratificado: 21 correct + 3 partial) para a autora marcar concorda/discorda; `python3 rotular.py concordancia --review revisao_referencia_autora.json` dá % e kappa.
- O critério `partial` inclui tipo trocado; quem só quiser saber se o fato é verdadeiro deve olhar P(c+p) = 1,00.
- A amostra de fatos específicos é dominada por listas longas de obrigações e por valores (preço, datas): são os fatos que fogem do boilerplate. Listas longas foram julgadas pelo conjunto (paráfrases aceitas; cada elemento conferido por script contra o texto e os não literais lidos à mão).
- Os 10 contratos são do mesmo modelo de minuta do BNDES; o gabarito marca "ausente" pelo texto do contrato (anexos/TR não estão no .txt).
- Arquivos: `referencia_rotulos.json` (116 rótulos com cláusula/citação/motivo, marcas de recall com notas, erros fora da amostra), `pool_referencia/` (amostra, chave, planilhas de recall, `metricas.json` recalculado por `rotular.py avaliar`).
