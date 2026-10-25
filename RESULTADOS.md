# Resultados — todas as células de todos os experimentos

_Gerado por `gerar_resultados.py` a partir de `dados/`. Não editar à mão._

Condições: `amostra` (METODOLOGIA §5), `prompt` (Anexo B; `+completar` = 2ª passagem dirigida), `vocab` (B.3), `texto` (corte do resumo), `lote` (obras por chamada), `rep` (repetição). Resultados: `cob` cobertura; `c/obra` pares por obra distinta; `ctr` conceitos controlados distintos; tokens reais (entrada / saída + raciocínio, em mil); `US$` pelo Anexo E (— = rodada anterior à captura de tokens); autor = recall / precisão / acerta contra as palavras-chave do autor, limiar 0,75, e n obras com gabarito; núcleo = acerta / recall do núcleo dos 3 fortes (\* célula que compõe o próprio núcleo). Ruído: ~2pp nas métricas do autor; agregado > ~4pp é sinal.

## Piso de ruído (mesmo modelo 3×)

`dados/ruido_extracao.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ruído | 2.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 0,91 | 2,10 | 218 | — | — | 0,27 / 0,35 / 0,59 (153) | — |
| ruído | 2.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 0,91 | 2,16 | 228 | — | — | 0,27 / 0,35 / 0,59 (153) | — |
| ruído | 2.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 0,91 | 2,19 | 226 | — | — | 0,27 / 0,35 / 0,59 (153) | — |

## Q3 — vocabulário no contexto

`dados/grade_vocab.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q3 | 2.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 0,88 | 2,17 | 101 | — | — | 0,32 / 0,38 / 0,64 (98) | 0,95\* / 0,87 |
| Q3 | 2.5-flash-lite | padrao | nenhum | titulo+resumo | 80 | r1 | 0,91 | 2,46 | 115 | — | — | 0,30 / 0,32 / 0,61 (98) | 0,92 / 0,76 |
| Q3 | 2.5-flash-lite | padrao | grande:2000 | titulo+resumo | 80 | r1 | 0,93 | 2,83 | 127 | — | — | 0,31 / 0,28 / 0,59 (98) | 0,94 / 0,79 |
| Q3 | 3.1-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 0,73 | 0,81 | 16 | — | — | 0,13 / 0,41 / 0,34 (98) | 0,24 / 0,13 |
| Q3 | 3.1-flash-lite | padrao | nenhum | titulo+resumo | 80 | r1 | 0,88 | 1,54 | 59 | — | — | 0,24 / 0,40 / 0,57 (98) | 0,50 / 0,30 |
| Q3 | 3.1-flash-lite | padrao | grande:2000 | titulo+resumo | 80 | r1 | 0,93 | 1,54 | 34 | — | — | 0,15 / 0,25 / 0,40 (98) | 0,26 / 0,14 |
| Q3 | 3.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 0,72 | 1,07 | 39 | — | — | 0,19 / 0,53 / 0,43 (98) | 0,41 / 0,28 |
| Q3 | 3.5-flash-lite | padrao | nenhum | titulo+resumo | 80 | r1 | 0,87 | 1,46 | 59 | — | — | 0,25 / 0,45 / 0,59 (98) | 0,58 / 0,36 |
| Q3 | 3.5-flash-lite | padrao | grande:2000 | titulo+resumo | 80 | r1 | 0,88 | 1,07 | 19 | — | — | 0,17 / 0,41 / 0,47 (98) | 0,26 / 0,14 |
| Q3 | 2.5-flash | padrao | emb30 | titulo+resumo | 80 | r1 | 0,88 | 2,16 | 99 | — | — | 0,29 / 0,36 / 0,62 (98) | 0,95\* / 0,89 |
| Q3 | 2.5-flash | padrao | nenhum | titulo+resumo | 80 | r1 | 0,88 | 2,59 | 112 | — | — | 0,30 / 0,31 / 0,60 (98) | 0,93 / 0,83 |
| Q3 | 2.5-flash | padrao | grande:2000 | titulo+resumo | 80 | r1 | 0,90 | 2,72 | 129 | — | — | 0,28 / 0,29 / 0,56 (98) | 0,90 / 0,76 |
| Q3 | 3.5-flash | padrao | emb30 | titulo+resumo | 80 | r1 | 0,93 | 2,09 | 89 | — | — | 0,26 / 0,33 / 0,57 (98) | 0,94\* / 0,76 |
| Q3 | 3.5-flash | padrao | nenhum | titulo+resumo | 80 | r1 | 0,93 | 2,06 | 83 | — | — | 0,27 / 0,33 / 0,53 (98) | 0,86 / 0,70 |
| Q3 | 3.5-flash | padrao | grande:2000 | titulo+resumo | 80 | r1 | 0,95 | 2,23 | 89 | — | — | 0,26 / 0,29 / 0,54 (98) | 0,77 / 0,56 |

## Q2/Q4 — obras por chamada (lote)

`dados/grade_contexto.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| contexto | 2.5-flash-lite | padrao | emb30 | titulo+resumo | 25 | r1 | 0,83 | 1,86 | 279 | — | — | 0,38 / 0,52 / 0,75 (415) | — |
| contexto | 2.5-flash-lite | padrao | emb30 | titulo+resumo | 100 | r1 | 0,87 | 2,25 | 329 | — | — | 0,40 / 0,46 / 0,77 (415) | — |
| contexto | 2.5-flash-lite | padrao | emb30 | titulo+resumo | 300 | r1 | 0,87 | 2,29 | 301 | — | — | 0,37 / 0,42 / 0,73 (415) | — |
| contexto | 3.5-flash-lite | padrao | emb30 | titulo+resumo | 25 | r1 | 0,72 | 1,04 | 123 | — | — | 0,25 / 0,60 / 0,62 (415) | — |
| contexto | 3.5-flash-lite | padrao | emb30 | titulo+resumo | 100 | r1 | 0,80 | 1,08 | 88 | — | — | 0,21 / 0,50 / 0,53 (415) | — |
| contexto | 3.5-flash-lite | padrao | emb30 | titulo+resumo | 300 | r1 | 0,48 | 0,54 | 15 | — | — | 0,16 / 0,68 / 0,45 (415) | — |
| contexto | 3.5-flash | padrao | emb30 | titulo+resumo | 25 | r1 | 0,88 | 1,96 | 268 | — | — | 0,39 / 0,52 / 0,77 (415) | — |
| contexto | 3.5-flash | padrao | emb30 | titulo+resumo | 100 | r1 | 0,88 | 1,90 | 229 | — | — | 0,39 / 0,54 / 0,77 (415) | — |
| contexto | 3.5-flash | padrao | emb30 | titulo+resumo | 300 | r1 | 0,88 | 1,51 | 165 | — | — | 0,35 / 0,54 / 0,69 (415) | — |

## Q4 — só título

`dados/q4_titulo.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q4 | 2.5-flash-lite | padrao | emb30 | titulo | 80 | r1 | 0,95 | 2,36 | 116 | — | — | 0,41 / 0,54 / 0,81 (32) | 0,86 / 0,41 |
| Q4 | 3.1-flash-lite | padrao | emb30 | titulo | 80 | r1 | 0,75 | 1,05 | 41 | — | — | 0,16 / 0,55 / 0,47 (32) | 0,33 / 0,10 |
| Q4 | 3.5-flash-lite | padrao | emb30 | titulo | 80 | r1 | 0,76 | 1,28 | 73 | — | — | 0,18 / 0,61 / 0,47 (32) | 0,54 / 0,20 |
| Q4 | 2.5-flash | padrao | emb30 | titulo | 80 | r1 | 0,92 | 2,88 | 132 | — | — | 0,41 / 0,59 / 0,81 (32) | 0,86 / 0,44 |
| Q4 | 3.5-flash | padrao | emb30 | titulo | 80 | r1 | 0,96 | 2,20 | 89 | — | — | 0,35 / 0,52 / 0,75 (32) | 0,86 / 0,37 |

## Q4 — título + resumo

`dados/q4_resumo.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q4 | 2.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 0,96 | 4,10 | 190 | — | — | 0,52 / 0,45 / 0,94 (32) | 0,99\* / 0,86 |
| Q4 | 3.1-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 0,90 | 1,55 | 43 | — | — | 0,21 / 0,34 / 0,53 (32) | 0,45 / 0,17 |
| Q4 | 3.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 0,91 | 1,68 | 65 | — | — | 0,34 / 0,59 / 0,81 (32) | 0,65 / 0,26 |
| Q4 | 2.5-flash | padrao | emb30 | titulo+resumo | 80 | r1 | 0,96 | 5,63 | 246 | — | — | 0,48 / 0,47 / 0,91 (32) | 0,98\* / 0,93 |
| Q4 | 3.5-flash | padrao | emb30 | titulo+resumo | 80 | r1 | 0,96 | 2,85 | 119 | — | — | 0,46 / 0,48 / 0,91 (32) | 0,99\* / 0,60 |

## Q6 — prompt «central»

`dados/q6_prompt_central.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q4 | 3.1-flash-lite | central | emb30 | titulo+resumo | 80 | r1 | 0,96 | 2,28 | 74 | — | — | 0,26 / 0,35 / 0,62 (32) | 0,73 / 0,29 |
| Q4 | 3.5-flash-lite | central | emb30 | titulo+resumo | 80 | r1 | 0,96 | 2,20 | 109 | — | — | 0,30 / 0,69 / 0,78 (32) | 0,86 / 0,39 |
| Q4 | 2.5-flash-lite | central | emb30 | titulo+resumo | 80 | r1 | 0,96 | 3,58 | 167 | — | — | 0,48 / 0,47 / 0,91 (32) | 0,98 / 0,65 |
| Q4 | 3.5-flash | central | emb30 | titulo+resumo | 80 | r1 | 0,96 | 3,12 | 123 | — | — | 0,46 / 0,53 / 0,88 (32) | 0,94 / 0,52 |

## Passo 8 / F1 — tamanho do texto

`dados/cen_texto.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| texto longo | 2.5-flash-lite | padrao | emb30 | titulo | 80 | r1 | 0,98 | 2,66 | 17 | — | — | — | — |
| texto longo | 2.5-flash-lite | padrao | emb30 | resumo:300 | 80 | r1 | 0,98 | 3,10 | 22 | — | — | — | — |
| texto longo | 2.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 0,98 | 5,49 | 56 | — | — | — | — |
| texto longo | 2.5-flash-lite | padrao | emb30 | resumo:integral | 80 | r1 | 0,98 | 6,19 | 51 | — | — | — | — |
| texto longo | 3.5-flash-lite | padrao | emb30 | titulo | 80 | r1 | 0,78 | 1,39 | 12 | — | — | — | — |
| texto longo | 3.5-flash-lite | padrao | emb30 | resumo:300 | 80 | r1 | 0,92 | 1,69 | 16 | — | — | — | — |
| texto longo | 3.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 0,92 | 1,93 | 20 | — | — | — | — |
| texto longo | 3.5-flash-lite | padrao | emb30 | resumo:integral | 80 | r1 | 0,97 | 2,07 | 19 | — | — | — | — |
| texto longo | 3.5-flash | padrao | emb30 | titulo | 80 | r1 | 0,98 | 2,63 | 16 | — | — | — | — |
| texto longo | 3.5-flash | padrao | emb30 | resumo:300 | 80 | r1 | 0,98 | 2,95 | 16 | — | — | — | — |
| texto longo | 3.5-flash | padrao | emb30 | resumo:1200 | 80 | r1 | 0,98 | 3,22 | 25 | — | — | — | — |
| texto longo | 3.5-flash | padrao | emb30 | resumo:integral | 80 | r1 | 0,98 | 3,19 | 26 | — | — | — | — |

## Passo 8 / F2 — quanto da ontologia

`dados/cen_ontologia.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q4 | 2.5-flash-lite | padrao | nenhum | resumo:1200 | 80 | r1 | 0,96 | 4,48 | 195 | — | — | 0,50 / 0,40 / 0,94 (32) | 1,00 / 0,78 |
| Q4 | 2.5-flash-lite | padrao | emb10 | resumo:1200 | 80 | r1 | 0,96 | 4,40 | 206 | — | — | 0,42 / 0,47 / 0,94 (32) | 0,99 / 0,81 |
| Q4 | 2.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 0,96 | 4,10 | 188 | — | — | 0,48 / 0,40 / 0,91 (32) | 0,98 / 0,80 |
| Q4 | 2.5-flash-lite | padrao | emb100 | resumo:1200 | 80 | r1 | 0,96 | 3,96 | 186 | — | — | 0,47 / 0,43 / 0,94 (32) | 0,99 / 0,66 |
| Q4 | 2.5-flash-lite | padrao | emb300 | resumo:1200 | 80 | r1 | 0,96 | 3,85 | 179 | — | — | 0,44 / 0,50 / 0,88 (32) | 0,98 / 0,68 |
| Q4 | 2.5-flash-lite | padrao | controlada | resumo:1200 | 80 | r1 | 0,96 | 7,60 | 331 | — | — | 0,56 / 0,27 / 0,91 (32) | 0,98 / 0,77 |
| Q4 | 2.5-flash-lite | padrao | tudo | resumo:1200 | 80 | r1 | 0,53 | 4,27 | 177 | — | — | 0,19 / 0,25 / 0,31 (32) | 0,53 / 0,37 |
| Q4 | 3.5-flash-lite | padrao | nenhum | resumo:1200 | 80 | r1 | 0,95 | 2,02 | 79 | — | — | 0,26 / 0,41 / 0,66 (32) | 0,72 / 0,32 |
| Q4 | 3.5-flash-lite | padrao | emb10 | resumo:1200 | 80 | r1 | 0,96 | 2,11 | 85 | — | — | 0,24 / 0,38 / 0,56 (32) | 0,74 / 0,30 |
| Q4 | 3.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 0,85 | 1,58 | 51 | — | — | 0,26 / 0,49 / 0,62 (32) | 0,49 / 0,18 |
| Q4 | 3.5-flash-lite | padrao | emb100 | resumo:1200 | 80 | r1 | 0,95 | 1,31 | 44 | — | — | 0,24 / 0,69 / 0,72 (32) | 0,38 / 0,11 |
| Q4 | 3.5-flash-lite | padrao | emb300 | resumo:1200 | 80 | r1 | 0,96 | 1,72 | 55 | — | — | 0,23 / 0,48 / 0,62 (32) | 0,45 / 0,15 |
| Q4 | 3.5-flash-lite | padrao | controlada | resumo:1200 | 80 | r1 | 0,52 | 0,98 | 59 | — | — | 0,22 / 0,48 / 0,53 (32) | 0,39 / 0,13 |
| Q4 | 3.5-flash-lite | padrao | tudo | resumo:1200 | 80 | r1 | 0,41 | 1,20 | 41 | — | — | 0,27 / 0,30 / 0,59 (32) | 0,26 / 0,14 |
| Q4 | 3.5-flash | padrao | nenhum | resumo:1200 | 80 | r1 | 0,96 | 3,06 | 127 | — | — | 0,45 / 0,51 / 0,81 (32) | 0,96 / 0,54 |
| Q4 | 3.5-flash | padrao | emb10 | resumo:1200 | 80 | r1 | 0,96 | 2,95 | 125 | — | — | 0,42 / 0,51 / 0,78 (32) | 0,97 / 0,52 |
| Q4 | 3.5-flash | padrao | emb30 | resumo:1200 | 80 | r1 | 0,96 | 2,61 | 110 | — | — | 0,47 / 0,59 / 0,91 (32) | 0,94 / 0,47 |
| Q4 | 3.5-flash | padrao | emb100 | resumo:1200 | 80 | r1 | 0,65 | 1,41 | 57 | — | — | 0,38 / 0,53 / 0,84 (32) | 0,54 / 0,23 |
| Q4 | 3.5-flash | padrao | emb300 | resumo:1200 | 80 | r1 | 0,96 | 2,40 | 109 | — | — | 0,39 / 0,48 / 0,81 (32) | 0,67 / 0,28 |
| Q4 | 3.5-flash | padrao | controlada | resumo:1200 | 80 | r1 | 0,96 | 2,44 | 130 | — | — | 0,40 / 0,49 / 0,81 (32) | 0,79 / 0,33 |
| Q4 | 3.5-flash | padrao | tudo | resumo:1200 | 80 | r1 | 0,96 | 3,36 | 147 | — | — | 0,51 / 0,45 / 0,88 (32) | 0,96 / 0,55 |

## Passo 8 / F3 — tese inteira (Seabra, 2026)

`dados/cen_tese.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tese | 2.5-flash-lite | padrao | emb30 | resumo:1000 | 80 | r1 | 1,00 | 5,00 | 5 | — | — | — | — |
| tese | 2.5-flash-lite | padrao | emb30 | resumo:4000 | 80 | r1 | 1,00 | 7,00 | 6 | — | — | — | — |
| tese | 2.5-flash-lite | padrao | emb30 | resumo:16000 | 80 | r1 | 1,00 | 14,00 | 13 | — | — | — | — |
| tese | 2.5-flash-lite | padrao | emb30 | resumo:64000 | 80 | r1 | 1,00 | 17,00 | 10 | — | — | — | — |
| tese | 2.5-flash-lite | padrao | emb30 | resumo:256000 | 80 | r1 | 1,00 | 15,00 | 13 | — | — | — | — |
| tese | 2.5-flash-lite | padrao | emb30 | resumo:integral | 80 | r1 | 1,00 | 31,00 | 27 | — | — | — | — |
| tese | 2.5-flash-lite | padrao | controlada | resumo:1000 | 80 | r1 | 1,00 | 1,00 | 1 | — | — | — | — |
| tese | 2.5-flash-lite | padrao | controlada | resumo:4000 | 80 | r1 | 1,00 | 6,00 | 5 | — | — | — | — |
| tese | 2.5-flash-lite | padrao | controlada | resumo:16000 | 80 | r1 | 1,00 | 11,00 | 8 | — | — | — | — |
| tese | 2.5-flash-lite | padrao | controlada | resumo:64000 | 80 | r1 | 1,00 | 17,00 | 9 | — | — | — | — |
| tese | 2.5-flash-lite | padrao | controlada | resumo:256000 | 80 | r1 | 1,00 | 14,00 | 8 | — | — | — | — |
| tese | 2.5-flash-lite | padrao | controlada | resumo:integral | 80 | r1 | 1,00 | 14,00 | 8 | — | — | — | — |
| tese | 3.5-flash-lite | padrao | emb30 | resumo:1000 | 80 | r1 | 1,00 | 2,00 | 2 | — | — | — | — |
| tese | 3.5-flash-lite | padrao | emb30 | resumo:4000 | 80 | r1 | 1,00 | 3,00 | 3 | — | — | — | — |
| tese | 3.5-flash-lite | padrao | emb30 | resumo:16000 | 80 | r1 | 1,00 | 4,00 | 3 | — | — | — | — |
| tese | 3.5-flash-lite | padrao | emb30 | resumo:64000 | 80 | r1 | 1,00 | 5,00 | 4 | — | — | — | — |
| tese | 3.5-flash-lite | padrao | emb30 | resumo:256000 | 80 | r1 | 0,00 | — | 0 | — | — | — | — |
| tese | 3.5-flash-lite | padrao | emb30 | resumo:integral | 80 | r1 | 0,00 | — | 0 | — | — | — | — |
| tese | 3.5-flash-lite | padrao | controlada | resumo:1000 | 80 | r1 | 1,00 | 2,00 | 2 | — | — | — | — |
| tese | 3.5-flash-lite | padrao | controlada | resumo:4000 | 80 | r1 | 1,00 | 3,00 | 3 | — | — | — | — |
| tese | 3.5-flash-lite | padrao | controlada | resumo:16000 | 80 | r1 | 1,00 | 4,00 | 4 | — | — | — | — |
| tese | 3.5-flash-lite | padrao | controlada | resumo:64000 | 80 | r1 | 0,00 | — | 0 | — | — | — | — |
| tese | 3.5-flash-lite | padrao | controlada | resumo:256000 | 80 | r1 | 0,00 | — | 0 | — | — | — | — |
| tese | 3.5-flash-lite | padrao | controlada | resumo:integral | 80 | r1 | 0,00 | — | 0 | — | — | — | — |
| tese | 3.5-flash | padrao | emb30 | resumo:1000 | 80 | r1 | 1,00 | 2,00 | 2 | — | — | — | — |
| tese | 3.5-flash | padrao | emb30 | resumo:4000 | 80 | r1 | 1,00 | 3,00 | 3 | — | — | — | — |
| tese | 3.5-flash | padrao | emb30 | resumo:16000 | 80 | r1 | 1,00 | 4,00 | 4 | — | — | — | — |
| tese | 3.5-flash | padrao | emb30 | resumo:64000 | 80 | r1 | 1,00 | 5,00 | 4 | — | — | — | — |
| tese | 3.5-flash | padrao | emb30 | resumo:256000 | 80 | r1 | 1,00 | 3,00 | 3 | — | — | — | — |
| tese | 3.5-flash | padrao | emb30 | resumo:integral | 80 | r1 | 1,00 | 5,00 | 4 | — | — | — | — |
| tese | 3.5-flash | padrao | controlada | resumo:1000 | 80 | r1 | 1,00 | 1,00 | 1 | — | — | — | — |
| tese | 3.5-flash | padrao | controlada | resumo:4000 | 80 | r1 | 1,00 | 4,00 | 4 | — | — | — | — |
| tese | 3.5-flash | padrao | controlada | resumo:16000 | 80 | r1 | 1,00 | 5,00 | 5 | — | — | — | — |
| tese | 3.5-flash | padrao | controlada | resumo:64000 | 80 | r1 | 1,00 | 5,00 | 5 | — | — | — | — |
| tese | 3.5-flash | padrao | controlada | resumo:256000 | 80 | r1 | 1,00 | 4,00 | 4 | — | — | — | — |
| tese | 3.5-flash | padrao | controlada | resumo:integral | 80 | r1 | 1,00 | 4,00 | 3 | — | — | — | — |

## Passo 8 / F4 — proposta de tese

`dados/cen_proposta.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| proposta | 2.5-flash-lite | padrao | emb30 | resumo:1000 | 80 | r1 | 1,00 | 3,00 | 2 | 1 / 0 | 0,000 | — | — |
| proposta | 2.5-flash-lite | padrao | emb30 | resumo:4000 | 80 | r1 | 1,00 | 4,00 | 2 | 2 / 0 | 0,000 | — | — |
| proposta | 2.5-flash-lite | padrao | emb30 | resumo:16000 | 80 | r1 | 1,00 | 19,00 | 12 | 6 / 1 | 0,001 | — | — |
| proposta | 2.5-flash-lite | padrao | emb30 | resumo:integral | 80 | r1 | 1,00 | 25,00 | 15 | 7 / 1 | 0,001 | — | — |
| proposta | 3.5-flash-lite | padrao | emb30 | resumo:1000 | 80 | r1 | 1,00 | 2,00 | 1 | 1 / 0 | 0,001 | — | — |
| proposta | 3.5-flash-lite | padrao | emb30 | resumo:4000 | 80 | r1 | 1,00 | 2,00 | 2 | 2 / 0 | 0,001 | — | — |
| proposta | 3.5-flash-lite | padrao | emb30 | resumo:16000 | 80 | r1 | 1,00 | 4,00 | 3 | 5 / 0 | 0,002 | — | — |
| proposta | 3.5-flash-lite | padrao | emb30 | resumo:integral | 80 | r1 | 1,00 | 4,00 | 3 | 7 / 0 | 0,002 | — | — |
| proposta | 3.5-flash | padrao | emb30 | resumo:1000 | 80 | r1 | 1,00 | 2,00 | 2 | 1 / 1 | 0,008 | — | — |
| proposta | 3.5-flash | padrao | emb30 | resumo:4000 | 80 | r1 | 1,00 | 3,00 | 2 | 2 / 2 | 0,019 | — | — |
| proposta | 3.5-flash | padrao | emb30 | resumo:16000 | 80 | r1 | 1,00 | 5,00 | 3 | 6 / 2 | 0,024 | — | — |
| proposta | 3.5-flash | padrao | emb30 | resumo:integral | 80 | r1 | 1,00 | 4,00 | 2 | 7 / 2 | 0,026 | — | — |

## Passo 8 / F5 — tese em pedaços, lote 1

`dados/cen_tese_pedacos_l1.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tese | 2.5-flash-lite | top3 | emb30 | resumo:integral | 1 | r1 | 1,00 | 3,97 | 22 | 138 / 5 | 0,016 | — | — |
| tese | 3.1-flash-lite | central | nenhum | resumo:integral | 1 | r1 | 1,00 | 4,84 | 37 | 134 / 6 | 0,043 | — | — |
| tese | 3.5-flash-lite | literal | nenhum | resumo:integral | 1 | r1 | 1,00 | 4,29 | 39 | 134 / 5 | 0,054 | — | — |
| tese | 3.5-flash | padrao | emb30 | resumo:integral | 1 | r1 | 1,00 | 4,03 | 21 | 137 / 35 | 0,524 | — | — |

## Passo 8 / F5 — tese em pedaços, lote 8

`dados/cen_tese_pedacos_l8.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tese | 2.5-flash-lite | top3 | emb30 | resumo:integral | 8 | r1 | 1,00 | 3,63 | 11 | 110 / 3 | 0,012 | — | — |
| tese | 3.1-flash-lite | central | nenhum | resumo:integral | 8 | r1 | 1,00 | 4,42 | 41 | 109 / 6 | 0,036 | — | — |
| tese | 3.5-flash-lite | literal | nenhum | resumo:integral | 8 | r1 | 1,00 | 4,24 | 44 | 109 / 5 | 0,046 | — | — |
| tese | 3.5-flash | padrao | emb30 | resumo:integral | 8 | r1 | 1,00 | 2,82 | 18 | 110 / 13 | 0,278 | — | — |

## Passo 17 — afinação do prompt por modelo (v1, isolada)

`dados/cen_afinar.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q3 | 2.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 0,92 | 2,31 | 102 | 9 / 12 | 0,006 | 0,32 / 0,38 / 0,63 (98) | 0,93 / 0,77 |
| Q3 | 2.5-flash-lite | central | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,52 | 112 | 10 / 14 | 0,007 | 0,30 / 0,32 / 0,59 (98) | 0,92 / 0,73 |
| Q3 | 2.5-flash-lite | top3 | emb30 | resumo:1200 | 80 | r1 | 0,97 | 2,29 | 105 | 10 / 12 | 0,006 | 0,33 / 0,40 / 0,67 (98) | 0,93 / 0,76 |
| Q3 | 2.5-flash-lite | literal | emb30 | resumo:1200 | 80 | r1 | 0,97 | 2,61 | 123 | 10 / 13 | 0,006 | 0,29 / 0,30 / 0,57 (98) | 0,91 / 0,73 |
| Q3 | 2.5-flash-lite | conter | emb30 | resumo:1200 | 80 | r1 | 0,96 | 2,35 | 105 | 9 / 13 | 0,006 | 0,32 / 0,36 / 0,65 (98) | 0,96 / 0,79 |
| Q3 | 2.5-flash-lite | fechado | emb30 | resumo:1200 | 80 | r1 | 0,91 | 1,32 | 44 | 9 / 7 | 0,004 | 0,21 / 0,41 / 0,48 (98) | 0,51 / 0,32 |
| Q3 | 2.5-flash-lite | aberto | emb30 | resumo:1200 | 80 | r1 | 0,94 | 2,53 | 112 | 9 / 13 | 0,006 | 0,29 / 0,31 / 0,58 (98) | 0,93 / 0,77 |
| Q3 | 2.5-flash-lite | padrao+t0 | emb30 | resumo:1200 | 80 | r1 | 0,92 | 2,29 | 98 | 9 / 12 | 0,006 | 0,32 / 0,39 / 0,64 (98) | 0,94 / 0,79 |
| Q3 | 2.5-flash-lite | padrao+t0.7 | emb30 | resumo:1200 | 80 | r1 | 0,92 | 2,11 | 95 | 9 / 11 | 0,005 | 0,31 / 0,38 / 0,65 (98) | 0,86 / 0,70 |
| Q3 | 2.5-flash-lite | padrao+completar | emb30 | resumo:1200 | 80 | r1 | 0,96 | 2,33 | 105 | 13 / 12 | 0,006 | 0,32 / 0,37 / 0,67 (98) | 0,95 / 0,73 |
| Q3 | 2.5-flash-lite | central+completar | emb30 | resumo:1200 | 80 | r1 | 1,01 | 2,86 | 116 | 13 / 16 | 0,008 | 0,30 / 0,28 / 0,61 (98) | 0,94 / 0,77 |
| Q3 | 3.1-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 0,75 | 0,83 | 15 | 8 / 5 | 0,009 | 0,13 / 0,42 / 0,34 (98) | 0,24 / 0,12 |
| Q3 | 3.1-flash-lite | central | emb30 | resumo:1200 | 80 | r1 | 0,93 | 1,32 | 35 | 9 / 5 | 0,010 | 0,21 / 0,43 / 0,55 (98) | 0,48 / 0,24 |
| Q3 | 3.1-flash-lite | top3 | emb30 | resumo:1200 | 80 | r1 | 0,86 | 0,91 | 19 | 8 / 4 | 0,009 | 0,12 / 0,36 / 0,31 (98) | 0,27 / 0,13 |
| Q3 | 3.1-flash-lite | literal | emb30 | resumo:1200 | 80 | r1 | 0,99 | 1,46 | 44 | 9 / 6 | 0,011 | 0,20 / 0,37 / 0,51 (98) | 0,60 / 0,33 |
| Q3 | 3.1-flash-lite | conter | emb30 | resumo:1200 | 80 | r1 | 0,66 | 0,69 | 12 | 8 / 4 | 0,008 | 0,09 / 0,37 / 0,23 (98) | 0,17 / 0,08 |
| Q3 | 3.1-flash-lite | fechado | emb30 | resumo:1200 | 80 | r1 | 0,54 | 0,56 | 12 | 8 / 4 | 0,008 | 0,09 / 0,41 / 0,22 (98) | 0,17 / 0,08 |
| Q3 | 3.1-flash-lite | aberto | emb30 | resumo:1200 | 80 | r1 | 0,68 | 0,74 | 14 | 8 / 4 | 0,008 | 0,11 / 0,38 / 0,26 (98) | 0,22 / 0,11 |
| Q3 | 3.1-flash-lite | padrao+t0 | emb30 | resumo:1200 | 80 | r1 | 0,75 | 0,83 | 15 | 8 / 4 | 0,009 | 0,13 / 0,42 / 0,34 (98) | 0,23 / 0,12 |
| Q3 | 3.1-flash-lite | padrao+t0.7 | emb30 | resumo:1200 | 80 | r1 | 0,75 | 0,82 | 15 | 8 / 4 | 0,008 | 0,12 / 0,40 / 0,32 (98) | 0,24 / 0,13 |
| Q3 | 3.1-flash-lite | padrao+completar | emb30 | resumo:1200 | 80 | r1 | 0,94 | 1,21 | 37 | 14 / 7 | 0,014 | 0,19 / 0,45 / 0,46 (98) | 0,39 / 0,22 |
| Q3 | 3.1-flash-lite | central+completar | emb30 | resumo:1200 | 80 | r1 | 0,97 | 1,37 | 33 | 12 / 6 | 0,012 | 0,20 / 0,41 / 0,52 (98) | 0,47 / 0,23 |
| Q3 | 3.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 0,87 | 1,28 | 47 | 9 / 7 | 0,019 | 0,25 / 0,52 / 0,61 (98) | 0,67 / 0,36 |
| Q3 | 3.5-flash-lite | central | emb30 | resumo:1200 | 80 | r1 | 0,90 | 1,46 | 46 | 9 / 7 | 0,021 | 0,25 / 0,48 / 0,57 (98) | 0,57 / 0,32 |
| Q3 | 3.5-flash-lite | top3 | emb30 | resumo:1200 | 80 | r1 | 0,90 | 1,34 | 35 | 9 / 6 | 0,017 | 0,20 / 0,42 / 0,45 (98) | 0,41 / 0,25 |
| Q3 | 3.5-flash-lite | literal | emb30 | resumo:1200 | 80 | r1 | 0,95 | 1,86 | 89 | 10 / 10 | 0,028 | 0,29 / 0,40 / 0,58 (98) | 0,83 / 0,57 |
| Q3 | 3.5-flash-lite | conter | emb30 | resumo:1200 | 80 | r1 | 0,90 | 1,02 | 20 | 9 / 6 | 0,017 | 0,14 / 0,39 / 0,39 (98) | 0,32 / 0,16 |
| Q3 | 3.5-flash-lite | fechado | emb30 | resumo:1200 | 80 | r1 | 0,35 | 0,37 | 9 | 8 / 3 | 0,011 | 0,06 / 0,42 / 0,15 (98) | 0,16 / 0,07 |
| Q3 | 3.5-flash-lite | aberto | emb30 | resumo:1200 | 80 | r1 | 0,74 | 1,32 | 55 | 9 / 6 | 0,017 | 0,20 / 0,35 / 0,44 (98) | 0,65 / 0,42 |
| Q3 | 3.5-flash-lite | padrao+t0 | emb30 | resumo:1200 | 80 | r1 | 0,90 | 1,25 | 38 | 9 / 5 | 0,016 | 0,20 / 0,47 / 0,45 (98) | 0,41 / 0,25 |
| Q3 | 3.5-flash-lite | padrao+t0.7 | emb30 | resumo:1200 | 80 | r1 | 0,90 | 0,98 | 22 | 9 / 5 | 0,014 | 0,15 / 0,43 / 0,41 (98) | 0,39 / 0,19 |
| Q3 | 3.5-flash-lite | padrao+completar | emb30 | resumo:1200 | 80 | r1 | 0,90 | 1,11 | 31 | 13 / 6 | 0,019 | 0,18 / 0,45 / 0,44 (98) | 0,41 / 0,22 |
| Q3 | 3.5-flash-lite | central+completar | emb30 | resumo:1200 | 80 | r1 | 0,90 | 1,58 | 62 | 12 / 8 | 0,023 | 0,26 / 0,47 / 0,59 (98) | 0,67 / 0,40 |
| Q3 | 3.5-flash | padrao | emb30 | resumo:1200 | 80 | r1 | 0,97 | 2,22 | 88 | 9 / 23 | 0,219 | 0,28 / 0,35 / 0,58 (98) | 0,87 / 0,64 |
| Q3 | 3.5-flash | central | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,22 | 87 | 9 / 26 | 0,244 | 0,29 / 0,35 / 0,60 (98) | 0,84 / 0,62 |
| Q3 | 3.5-flash | top3 | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,22 | 85 | 9 / 22 | 0,214 | 0,27 / 0,32 / 0,55 (98) | 0,76 / 0,49 |
| Q3 | 3.5-flash | literal | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,35 | 95 | 10 / 27 | 0,255 | 0,29 / 0,33 / 0,58 (98) | 0,90 / 0,72 |
| Q3 | 3.5-flash | conter | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,17 | 93 | 10 / 23 | 0,222 | 0,30 / 0,38 / 0,61 (98) | 0,90 / 0,66 |
| Q3 | 3.5-flash | fechado | emb30 | resumo:1200 | 80 | r1 | 0,52 | 0,52 | 9 | 8 / 14 | 0,138 | 0,07 / 0,33 / 0,18 (98) | 0,15 / 0,07 |
| Q3 | 3.5-flash | aberto | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,33 | 108 | 9 / 21 | 0,203 | 0,29 / 0,33 / 0,56 (98) | 0,91 / 0,65 |
| Q3 | 3.5-flash | padrao+t0 | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,25 | 97 | 9 / 20 | 0,198 | 0,30 / 0,36 / 0,65 (98) | 0,83 / 0,55 |
| Q3 | 3.5-flash | padrao+t0.7 | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,32 | 85 | 10 / 24 | 0,229 | 0,27 / 0,32 / 0,56 (98) | 0,84 / 0,58 |
| Q3 | 3.5-flash | padrao+completar | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,27 | 95 | 12 / 27 | 0,257 | 0,28 / 0,33 / 0,59 (98) | 0,86 / 0,61 |
| Q3 | 3.5-flash | central+completar | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,22 | 88 | 11 / 24 | 0,236 | 0,28 / 0,33 / 0,58 (98) | 0,88 / 0,62 |
| Q3 | 3.1-flash-lite | central | nenhum | resumo:1200 | 80 | r1 | 0,99 | 2,14 | 88 | 9 / 9 | 0,016 | 0,32 / 0,41 / 0,70 (98) | 0,73 / 0,46 |
| Q3 | 3.1-flash-lite | literal | nenhum | resumo:1200 | 80 | r1 | 0,99 | 2,03 | 93 | 9 / 9 | 0,015 | 0,30 / 0,41 / 0,61 (98) | 0,86 / 0,65 |
| Q3 | 3.5-flash-lite | central | nenhum | resumo:1200 | 80 | r1 | 0,99 | 2,24 | 108 | 9 / 12 | 0,033 | 0,30 / 0,36 / 0,61 (98) | 0,87 / 0,68 |
| Q3 | 3.5-flash-lite | literal | nenhum | resumo:1200 | 80 | r1 | 0,99 | 2,29 | 114 | 9 / 11 | 0,031 | 0,31 / 0,37 / 0,63 (98) | 0,87 / 0,64 |
| Q3 | 3.5-flash | padrao+pensar:low | emb30 | resumo:1200 | 80 | r1 | 0,97 | 1,87 | 73 | 9 / 8 | 0,088 | 0,25 / 0,36 / 0,56 (98) | 0,81 / 0,51 |
| Q3 | 3.5-flash | central+pensar:low | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,08 | 62 | 9 / 9 | 0,097 | 0,21 / 0,28 / 0,43 (98) | 0,65 / 0,39 |
| Q3 | 2.5-flash | padrao | emb30 | resumo:1200 | 80 | r1 | 0,73 | 1,88 | 74 | 9 / 34 | 0,088 | 0,18 / 0,25 / 0,39 (98) | 0,54 / 0,39 |
| Q3 | 2.5-flash | central | emb30 | resumo:1200 | 80 | r1 | 0,95 | 2,61 | 105 | 10 / 50 | 0,128 | 0,32 / 0,34 / 0,66 (98) | 0,92 / 0,72 |
| Q3 | 2.5-flash | top3 | emb30 | resumo:1200 | 80 | r1 | 0,91 | 2,63 | 93 | 9 / 46 | 0,118 | 0,27 / 0,30 / 0,59 (98) | 0,80 / 0,56 |
| Q3 | 2.5-flash | literal | emb30 | resumo:1200 | 80 | r1 | 0,93 | 2,45 | 104 | 10 / 49 | 0,126 | 0,30 / 0,34 / 0,61 (98) | 0,87 / 0,70 |
| Q3 | 2.5-flash | conter | emb30 | resumo:1200 | 80 | r1 | 0,91 | 2,23 | 104 | 9 / 49 | 0,125 | 0,30 / 0,37 / 0,59 (98) | 0,87 / 0,65 |
| Q3 | 2.5-flash | fechado | emb30 | resumo:1200 | 80 | r1 | 0,60 | 0,76 | 11 | 8 / 26 | 0,066 | 0,09 / 0,32 / 0,24 (98) | 0,17 / 0,08 |
| Q3 | 2.5-flash | aberto | emb30 | resumo:1200 | 80 | r1 | 0,92 | 2,46 | 116 | 9 / 41 | 0,104 | 0,30 / 0,33 / 0,58 (98) | 0,86 / 0,67 |
| Q3 | 2.5-flash | padrao+t0 | emb30 | resumo:1200 | 80 | r1 | 0,91 | 2,50 | 105 | 9 / 45 | 0,114 | 0,28 / 0,32 / 0,56 (98) | 0,76 / 0,60 |
| Q3 | 2.5-flash | padrao+t0.7 | emb30 | resumo:1200 | 80 | r1 | 0,92 | 2,61 | 115 | 10 / 50 | 0,127 | 0,30 / 0,33 / 0,61 (98) | 0,84 / 0,64 |
| Q3 | 2.5-flash | padrao+completar | emb30 | resumo:1200 | 80 | r1 | 0,93 | 2,04 | 85 | 12 / 39 | 0,102 | 0,23 / 0,31 / 0,54 (98) | 0,72 / 0,46 |
| Q3 | 2.5-flash | central+completar | emb30 | resumo:1200 | 80 | r1 | 0,96 | 2,87 | 110 | 13 / 53 | 0,136 | 0,31 / 0,31 / 0,61 (98) | 0,93 / 0,75 |
| Q3 | 2.5-flash | central | nenhum | resumo:1200 | 80 | r1 | 0,95 | 2,98 | 111 | 10 / 47 | 0,120 | 0,28 / 0,26 / 0,60 (98) | 0,93 / 0,74 |
| Q3 | 2.5-flash | literal | nenhum | resumo:1200 | 80 | r1 | 1,00 | 2,54 | 104 | 10 / 36 | 0,092 | 0,30 / 0,32 / 0,61 (98) | 0,91 / 0,72 |
| Q3 | gemma-4-26b-a4b-it | padrao | emb30 | resumo:1200 | 80 | r1 | 0,96 | 1,88 | 74 | 9 / 94 | — | 0,28 / 0,40 / 0,59 (98) | 0,91 / 0,60 |
| Q3 | gemma-4-26b-a4b-it | central | emb30 | resumo:1200 | 80 | r1 | 0,97 | 2,33 | 91 | 10 / 82 | — | 0,31 / 0,35 / 0,62 (98) | 0,93 / 0,73 |
| Q3 | gemma-4-26b-a4b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,96 | 1,82 | 82 | 9 / 7 | — | 0,25 / 0,39 / 0,58 (98) | 0,77 / 0,55 |
| Q3 | gemma-4-26b-a4b-it | central+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,99 | 2,40 | 108 | 10 / 11 | — | 0,31 / 0,35 / 0,61 (98) | 0,91 / 0,70 |
| Q3 | gemma-4-26b-a4b-it | top3+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,97 | 1,82 | 74 | 9 / 10 | — | 0,27 / 0,40 / 0,60 (98) | 0,83 / 0,52 |
| Q3 | gemma-4-26b-a4b-it | literal+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,98 | 2,25 | 101 | 10 / 12 | — | 0,30 / 0,36 / 0,60 (98) | 0,90 / 0,69 |
| Q3 | gemma-4-26b-a4b-it | central+pensar:minimal | nenhum | resumo:1200 | 80 | r1 | 1,00 | 2,39 | 100 | 9 / 13 | — | 0,31 / 0,35 / 0,63 (98) | 0,90 / 0,71 |
| Q3 | gemma-4-26b-a4b-it | literal+pensar:minimal | nenhum | resumo:1200 | 80 | r1 | 0,99 | 2,39 | 108 | 9 / 11 | — | 0,30 / 0,34 / 0,60 (98) | 0,91 / 0,71 |
| Q3 | gemma-4-31b-it | padrao | emb30 | resumo:1200 | 80 | r1 | 0,95 | 1,87 | 65 | 9 / 22 | — | 0,29 / 0,42 / 0,64 (98) | 0,86 / 0,51 |
| Q3 | gemma-4-31b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,91 | 1,82 | 67 | 9 / 10 | — | 0,27 / 0,41 / 0,60 (98) | 0,81 / 0,45 |
| Q3 | gemma-4-31b-it | central+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,97 | 2,40 | 96 | 9 / 13 | — | 0,32 / 0,36 / 0,63 (98) | 0,92 / 0,64 |
| Q3 | gemma-4-31b-it | top3+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,93 | 1,90 | 68 | 9 / 10 | — | 0,27 / 0,39 / 0,58 (98) | 0,78 / 0,46 |
| Q3 | gemma-4-31b-it | literal+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,97 | 2,19 | 102 | 10 / 12 | — | 0,32 / 0,39 / 0,62 (98) | 0,91 / 0,67 |
| Q3 | gemma-4-31b-it | central+pensar:minimal | nenhum | resumo:1200 | 80 | r1 | 0,97 | 2,31 | 104 | 9 / 13 | — | 0,31 / 0,36 / 0,62 (98) | 0,90 / 0,69 |
| Q3 | gemma-4-31b-it | literal+pensar:minimal | nenhum | resumo:1200 | 80 | r1 | 1,00 | 2,32 | 107 | 9 / 13 | — | 0,30 / 0,35 / 0,60 (98) | 0,92 / 0,68 |
| Q3 | 2.5-flash-lite | fechado | emb100 | resumo:1200 | 80 | r1 | 0,90 | 1,29 | 41 | 10 / 7 | 0,004 | 0,16 / 0,35 / 0,41 (98) | 0,41 / 0,20 |
| Q3 | 2.5-flash-lite | fechado | emb300 | resumo:1200 | 80 | r1 | 0,92 | 1,61 | 81 | 13 / 8 | 0,005 | 0,24 / 0,39 / 0,58 (98) | 0,71 / 0,46 |
| Q3 | 3.1-flash-lite | fechado | emb100 | resumo:1200 | 80 | r1 | 0,74 | 0,82 | 27 | 9 / 5 | 0,009 | 0,11 / 0,38 / 0,29 (98) | 0,23 / 0,10 |
| Q3 | 3.1-flash-lite | fechado | emb300 | resumo:1200 | 80 | r1 | 0,82 | 0,93 | 39 | 13 / 4 | 0,010 | 0,16 / 0,46 / 0,43 (98) | 0,41 / 0,20 |
| Q3 | 3.5-flash-lite | fechado | emb100 | resumo:1200 | 80 | r1 | 0,40 | 0,45 | 12 | 9 / 4 | 0,012 | 0,08 / 0,52 / 0,20 (98) | 0,18 / 0,08 |
| Q3 | 3.5-flash-lite | fechado | emb300 | resumo:1200 | 80 | r1 | 0,46 | 0,50 | 20 | 13 / 5 | 0,016 | 0,11 / 0,60 / 0,28 (98) | 0,28 / 0,14 |
| Q3 | 3.5-flash | fechado | emb100 | resumo:1200 | 80 | r1 | 0,68 | 0,93 | 26 | 9 / 17 | 0,169 | 0,11 / 0,30 / 0,28 (98) | 0,24 / 0,11 |
| Q3 | 3.5-flash | fechado | emb300 | resumo:1200 | 80 | r1 | 0,79 | 1,11 | 50 | 13 / 21 | 0,208 | 0,19 / 0,43 / 0,48 (98) | 0,45 / 0,21 |
| Q3 | 2.5-flash-lite | separado | emb30 | resumo:1200 | 80 | r1 | 0,97 | 2,54 | 120 | 10 / 13 | 0,006 | 0,32 / 0,35 / 0,62 (98) | 0,91 / 0,77 |
| Q3 | 2.5-flash-lite | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 0,97 | 2,43 | 113 | 8 / 12 | 0,005 | 0,30 / 0,34 / 0,61 (98) | 0,94 / 0,77 |
| Q3 | 2.5-flash-lite | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,94 | 2,47 | 108 | 27 / 13 | 0,008 | 0,31 / 0,34 / 0,63 (98) | 0,91 / 0,66 |
| Q3 | 2.5-flash-lite | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,97 | 2,68 | 115 | 26 / 13 | 0,008 | 0,33 / 0,33 / 0,68 (98) | 0,93 / 0,74 |
| Q3 | 2.5-flash | separado | emb30 | resumo:1200 | 80 | r1 | 0,93 | 2,75 | 123 | 10 / 40 | 0,102 | 0,31 / 0,32 / 0,63 (98) | 0,88 / 0,71 |
| Q3 | 2.5-flash | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 0,92 | 2,40 | 109 | 8 / 34 | 0,087 | 0,30 / 0,35 / 0,61 (98) | 0,82 / 0,63 |
| Q3 | 2.5-flash | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,91 | 2,45 | 116 | 27 / 87 | 0,225 | 0,32 / 0,35 / 0,67 (98) | 0,85 / 0,65 |
| Q3 | 2.5-flash | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,92 | 3,14 | 128 | 26 / 85 | 0,220 | 0,33 / 0,31 / 0,67 (98) | 0,91 / 0,74 |
| Q3 | 3.1-flash-lite | separado | emb30 | resumo:1200 | 80 | r1 | 0,99 | 1,36 | 39 | 9 / 6 | 0,011 | 0,19 / 0,40 / 0,44 (98) | 0,37 / 0,23 |
| Q3 | 3.1-flash-lite | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 0,72 | 0,80 | 14 | 7 / 3 | 0,006 | 0,13 / 0,45 / 0,34 (98) | 0,24 / 0,12 |
| Q3 | 3.1-flash-lite | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,95 | 1,75 | 52 | 26 / 10 | 0,021 | 0,21 / 0,36 / 0,50 (98) | 0,50 / 0,29 |
| Q3 | 3.1-flash-lite | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,97 | 2,38 | 89 | 26 / 11 | 0,022 | 0,26 / 0,30 / 0,53 (98) | 0,65 / 0,40 |
| Q3 | 3.5-flash-lite | separado | emb30 | resumo:1200 | 80 | r1 | 0,90 | 1,67 | 60 | 9 / 7 | 0,019 | 0,25 / 0,41 / 0,57 (98) | 0,62 / 0,36 |
| Q3 | 3.5-flash-lite | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 0,89 | 1,04 | 20 | 7 / 3 | 0,010 | 0,16 / 0,44 / 0,41 (98) | 0,33 / 0,17 |
| Q3 | 3.5-flash-lite | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,81 | 1,12 | 29 | 26 / 7 | 0,025 | 0,17 / 0,41 / 0,44 (98) | 0,36 / 0,20 |
| Q3 | 3.5-flash-lite | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,90 | 1,91 | 66 | 26 / 8 | 0,029 | 0,22 / 0,33 / 0,49 (98) | 0,53 / 0,33 |
| Q3 | 3.5-flash | separado | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,55 | 102 | 9 / 25 | 0,238 | 0,29 / 0,31 / 0,60 (98) | 0,89 / 0,66 |
| Q3 | 3.5-flash | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 0,97 | 2,27 | 91 | 8 / 18 | 0,177 | 0,29 / 0,34 / 0,61 (98) | 0,88 / 0,63 |
| Q3 | 3.5-flash | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 1,00 | 2,39 | 103 | 27 / 42 | 0,417 | 0,33 / 0,37 / 0,66 (98) | 0,93 / 0,72 |
| Q3 | 3.5-flash | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 1,00 | 2,75 | 105 | 26 / 44 | 0,432 | 0,33 / 0,33 / 0,64 (98) | 0,94 / 0,74 |
| Q3 | gemma-4-26b-a4b-it | separado+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,98 | 2,22 | 92 | 9 / 9 | — | 0,30 / 0,37 / 0,62 (98) | 0,91 / 0,67 |
| Q3 | gemma-4-26b-a4b-it | padrao+idcurto+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,95 | 1,80 | 79 | 8 / 9 | — | 0,26 / 0,39 / 0,57 (98) | 0,77 / 0,56 |
| Q3 | gemma-4-26b-a4b-it | padrao+lote5+pensar:minimal | emb30 | resumo:1200 | 5 | r1 | 0,96 | 2,10 | 98 | 27 / 12 | — | 0,29 / 0,38 / 0,62 (98) | 0,85 / 0,65 |
| Q3 | gemma-4-26b-a4b-it | separado+idcurto+lote5+pensar:minimal | emb30 | resumo:1200 | 5 | r1 | 0,98 | 2,59 | 117 | 26 / 12 | — | 0,34 / 0,35 / 0,67 (98) | 0,93 / 0,75 |
| Q3 | gemma-4-31b-it | separado+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,97 | 2,32 | 92 | 9 / 12 | — | 0,31 / 0,36 / 0,62 (98) | 0,91 / 0,61 |
| Q3 | gemma-4-31b-it | padrao+idcurto+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,90 | 1,67 | 64 | 8 / 8 | — | 0,26 / 0,42 / 0,57 (98) | 0,73 / 0,43 |
| Q3 | gemma-4-31b-it | padrao+lote5+pensar:minimal | emb30 | resumo:1200 | 5 | r1 | 0,91 | 2,16 | 92 | 27 / 12 | — | 0,29 / 0,36 / 0,60 (98) | 0,82 / 0,52 |
| Q3 | gemma-4-31b-it | separado+idcurto+lote5+pensar:minimal | emb30 | resumo:1200 | 5 | r1 | 0,98 | 2,71 | 114 | 26 / 13 | — | 0,34 / 0,35 / 0,64 (98) | 0,93 / 0,67 |

## Passo 17 — piso de ruído por modelo (r2, r3)

`dados/cen_ruido_modelos.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q3 | 3.1-flash-lite | padrao | emb30 | resumo:1200 | 80 | r2 | 0,76 | 0,84 | 15 | 8 / 5 | 0,009 | 0,13 / 0,41 / 0,34 (98) | 0,24 / 0,12 |
| Q3 | 3.1-flash-lite | padrao | emb30 | resumo:1200 | 80 | r3 | 0,75 | 0,82 | 15 | 8 / 4 | 0,009 | 0,13 / 0,42 / 0,34 (98) | 0,24 / 0,12 |
| Q3 | 3.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r2 | 0,88 | 1,01 | 23 | 9 / 5 | 0,014 | 0,16 / 0,43 / 0,42 (98) | 0,39 / 0,19 |
| Q3 | 3.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r3 | 0,89 | 1,25 | 44 | 9 / 6 | 0,018 | 0,23 / 0,49 / 0,58 (98) | 0,60 / 0,32 |
| Q3 | 3.5-flash | padrao | emb30 | resumo:1200 | 80 | r2 | 0,97 | 2,17 | 91 | 9 / 22 | 0,210 | 0,27 / 0,33 / 0,57 (98) | 0,81 / 0,60 |
| Q3 | 3.5-flash | padrao | emb30 | resumo:1200 | 80 | r3 | 0,97 | 2,25 | 92 | 9 / 22 | 0,216 | 0,28 / 0,32 / 0,56 (98) | 0,87 / 0,63 |
| Q3 | 2.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r2 | 0,92 | 2,34 | 102 | 9 / 13 | 0,006 | 0,31 / 0,37 / 0,64 (98) | 0,93 / 0,77 |
| Q3 | 2.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r3 | 0,91 | 2,04 | 95 | 9 / 10 | 0,005 | 0,29 / 0,38 / 0,63 (98) | 0,89 / 0,67 |
| Q3 | 2.5-flash | padrao | emb30 | resumo:1200 | 80 | r2 | 0,92 | 2,33 | 102 | 9 / 43 | 0,110 | 0,28 / 0,34 / 0,59 (98) | 0,77 / 0,57 |
| Q3 | 2.5-flash | padrao | emb30 | resumo:1200 | 80 | r3 | 0,92 | 2,60 | 105 | 9 / 45 | 0,115 | 0,27 / 0,29 / 0,56 (98) | 0,78 / 0,57 |
| Q3 | gemma-4-26b-a4b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r2 | 0,92 | 1,73 | 80 | 9 / 7 | — | 0,25 / 0,40 / 0,57 (98) | 0,76 / 0,53 |
| Q3 | gemma-4-26b-a4b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r3 | 0,94 | 1,91 | 86 | 9 / 7 | — | 0,27 / 0,38 / 0,59 (98) | 0,81 / 0,57 |
| Q3 | gemma-4-31b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r2 | 0,91 | 1,80 | 68 | 9 / 10 | — | 0,26 / 0,40 / 0,58 (98) | 0,78 / 0,43 |
| Q3 | gemma-4-31b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r3 | 0,91 | 1,82 | 70 | 9 / 10 | — | 0,28 / 0,41 / 0,59 (98) | 0,79 / 0,47 |

## Passo 17 — validação dos vencedores (amostra Q4)

`dados/cen_validar.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q4 | 2.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 0,80 | 2,89 | 152 | 33 / 19 | 0,011 | 0,39 / 0,39 / 0,72 (32) | 0,78 / 0,53 |
| Q4 | 2.5-flash-lite | top3 | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,90 | 140 | 33 / 15 | 0,009 | 0,39 / 0,47 / 0,81 (32) | 0,95 / 0,53 |
| Q4 | 2.5-flash-lite | padrao+completar | emb30 | resumo:1200 | 80 | r1 | 1,00 | 3,98 | 181 | 41 / 21 | 0,013 | 0,48 / 0,38 / 0,88 (32) | 0,99 / 0,70 |
| Q4 | 3.1-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 1,00 | 1,52 | 50 | 32 / 7 | 0,018 | 0,17 / 0,42 / 0,53 (32) | 0,60 / 0,21 |
| Q4 | 3.1-flash-lite | central | nenhum | resumo:1200 | 80 | r1 | 1,00 | 3,15 | 113 | 33 / 13 | 0,027 | 0,48 / 0,47 / 0,81 (32) | 0,84 / 0,42 |
| Q4 | 3.1-flash-lite | literal | nenhum | resumo:1200 | 80 | r1 | 1,00 | 2,95 | 123 | 33 / 12 | 0,026 | 0,43 / 0,45 / 0,84 (32) | 0,94 / 0,54 |
| Q4 | 3.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 0,95 | 1,80 | 67 | 32 / 7 | 0,027 | 0,29 / 0,60 / 0,69 (32) | 0,56 / 0,25 |
| Q4 | 3.5-flash-lite | literal | nenhum | resumo:1200 | 80 | r1 | 0,74 | 1,98 | 97 | 33 / 13 | 0,042 | 0,39 / 0,51 / 0,84 (32) | 0,68 / 0,33 |
| Q4 | 3.5-flash-lite | central | nenhum | resumo:1200 | 80 | r1 | 1,00 | 2,99 | 127 | 33 / 12 | 0,040 | 0,29 / 0,31 / 0,62 (32) | 0,82 / 0,42 |
| Q4 | 3.5-flash | padrao | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,84 | 113 | 33 / 35 | 0,367 | 0,45 / 0,47 / 0,84 (32) | 0,92 / 0,47 |
| Q4 | 3.5-flash | padrao+t0 | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,82 | 118 | 33 / 32 | 0,336 | 0,46 / 0,52 / 0,78 (32) | 0,94 / 0,45 |
| Q4 | 3.5-flash | padrao+pensar:low | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,64 | 103 | 33 / 12 | 0,160 | 0,24 / 0,41 / 0,56 (32) | 0,73 / 0,30 |
| Q4 | 2.5-flash | padrao | emb30 | resumo:1200 | 80 | r1 | 0,78 | 4,92 | 226 | 34 / 140 | 0,360 | 0,18 / 0,42 / 0,34 (32) | 0,78 / 0,65 |
| Q4 | 2.5-flash | central | emb30 | resumo:1200 | 80 | r1 | 0,98 | 4,75 | 199 | 34 / 89 | 0,234 | 0,51 / 0,41 / 0,88 (32) | 0,93 / 0,59 |
| Q4 | 2.5-flash | literal | emb30 | resumo:1200 | 80 | r1 | 0,99 | 4,41 | 191 | 34 / 92 | 0,239 | 0,49 / 0,39 / 0,88 (32) | 0,94 / 0,62 |
| Q4 | gemma-4-26b-a4b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,99 | 2,84 | 133 | 33 / 15 | — | 0,43 / 0,53 / 0,88 (32) | 0,90 / 0,51 |
| Q4 | gemma-4-26b-a4b-it | central+pensar:minimal | nenhum | resumo:1200 | 80 | r1 | 1,00 | 3,52 | 166 | 33 / 17 | — | 0,48 / 0,47 / 0,91 (32) | 0,92 / 0,55 |
| Q4 | gemma-4-26b-a4b-it | central+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,82 | 2,71 | 132 | 33 / 15 | — | 0,18 / 0,56 / 0,38 (32) | 0,77 / 0,42 |
| Q4 | gemma-4-31b-it | padrao | emb30 | resumo:1200 | 80 | r1 | 0,99 | 2,90 | 115 | 33 / 32 | — | 0,41 / 0,52 / 0,91 (32) | 0,91 / 0,49 |
| Q4 | gemma-4-31b-it | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,95 | 2,39 | 95 | 33 / 13 | — | 0,29 / 0,49 / 0,69 (32) | 0,77 / 0,35 |
| Q4 | gemma-4-31b-it | central+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,98 | 2,89 | 119 | 33 / 15 | — | 0,43 / 0,52 / 0,81 (32) | 0,90 / 0,43 |
| Q4 | 3.5-flash | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 1,00 | 3,31 | 134 | 52 / 54 | 0,565 | 0,45 / 0,45 / 0,88 (32) | 0,94 / 0,50 |
| Q4 | 2.5-flash | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,95 | 5,86 | 284 | 52 / 138 | 0,361 | 0,48 / 0,37 / 0,88 (32) | 0,93 / 0,72 |
| Q4 | gemma-4-26b-a4b-it | separado+idcurto+lote5+pensar:minimal | emb30 | resumo:1200 | 5 | r1 | 0,99 | 4,16 | 198 | 51 / 16 | — | 0,47 / 0,41 / 0,88 (32) | 0,91 / 0,60 |
| Q4 | 2.5-flash-lite | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,99 | 4,71 | 210 | 51 / 22 | 0,014 | 0,50 / 0,44 / 0,88 (32) | 0,96 / 0,67 |

## Passo 19 — modelos LOCAIS (Ollama, só GPU): afinação e formato

`dados/cen_local.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q3 | qwen2.5:3b-instruct-q8_0 | padrao | emb30 | resumo:1200 | 80 | r1 | 0,68 | 0,68 | 23 | 9 / 5 | — | 0,10 / 0,34 / 0,27 (98) | 0,24 / 0,11 |
| Q3 | qwen2.5:3b-instruct-q8_0 | central | emb30 | resumo:1200 | 80 | r1 | 0,92 | 1,61 | 38 | 9 / 6 | — | 0,14 / 0,24 / 0,32 (98) | 0,31 / 0,19 |
| Q3 | qwen2.5:3b-instruct-q8_0 | top3 | emb30 | resumo:1200 | 80 | r1 | 0,96 | 1,32 | 35 | 9 / 5 | — | 0,14 / 0,27 / 0,33 (98) | 0,31 / 0,20 |
| Q3 | qwen2.5:3b-instruct-q8_0 | literal | emb30 | resumo:1200 | 80 | r1 | 0,96 | 1,38 | 38 | 9 / 6 | — | 0,16 / 0,30 / 0,35 (98) | 0,30 / 0,22 |
| Q3 | qwen2.5:3b-instruct-q8_0 | central | nenhum | resumo:1200 | 80 | r1 | 0,36 | 0,47 | 0 | 9 / 6 | — | 0,00 / 0,00 / 0,00 (98) | 0,00 / 0,00 |
| Q3 | qwen2.5:3b-instruct-q8_0 | literal | nenhum | resumo:1200 | 80 | r1 | 0,86 | 1,41 | 42 | 9 / 6 | — | 0,14 / 0,26 / 0,27 (98) | 0,31 / 0,20 |
| Q3 | qwen2.5:3b-instruct-q8_0 | padrao | emb30 | resumo:1200 | 80 | r2 | 0,89 | 0,94 | 14 | 9 / 5 | — | 0,11 / 0,31 / 0,29 (98) | 0,22 / 0,11 |
| Q3 | qwen2.5:3b-instruct-q8_0 | padrao | emb30 | resumo:1200 | 80 | r3 | 0,70 | 0,96 | 31 | 9 / 5 | — | 0,13 / 0,30 / 0,29 (98) | 0,24 / 0,13 |
| Q3 | qwen2.5:0.5b | central | emb30 | resumo:1200 | 80 | r1 | 0,02 | 0,25 | 7 | 10 / 14 | — | 0,00 / 0,00 / 0,00 (98) | 0,01 / 0,00 |
| Q3 | qwen2.5:0.5b | top3 | emb30 | resumo:1200 | 80 | r1 | 0,01 | 0,19 | 20 | 9 / 5 | — | 0,00 / 0,00 / 0,00 (98) | 0,00 / 0,00 |
| Q3 | qwen2.5:0.5b | literal | emb30 | resumo:1200 | 80 | r1 | 0,00 | — | 0 | 9 / 8 | — | 0,00 / 0,00 / 0,00 (98) | — |
| Q3 | qwen2.5:0.5b | central | nenhum | resumo:1200 | 80 | r1 | 0,00 | — | 0 | 9 / 12 | — | 0,00 / 0,00 / 0,00 (98) | — |
| Q3 | qwen2.5:0.5b | literal | nenhum | resumo:1200 | 80 | r1 | 0,00 | — | 0 | 9 / 9 | — | 0,00 / 0,00 / 0,00 (98) | — |
| Q3 | qwen2.5:0.5b | padrao | emb30 | resumo:1200 | 80 | r2 | 0,01 | 0,04 | 5 | 9 / 5 | — | 0,00 / 0,00 / 0,00 (98) | 0,01 / 0,00 |
| Q3 | qwen2.5:0.5b | padrao | emb30 | resumo:1200 | 80 | r3 | 0,01 | 0,04 | 5 | 9 / 5 | — | 0,00 / 0,00 / 0,00 (98) | 0,01 / 0,00 |
| Q3 | qwen2.5:0.5b | padrao | emb30 | resumo:1200 | 80 | r1 | 0,01 | 0,04 | 5 | 9 / 8 | — | 0,00 / 0,00 / 0,00 (98) | 0,01 / 0,00 |
| Q3 | llama3.2:3b | padrao | emb30 | resumo:1200 | 80 | r1 | 0,97 | 2,29 | 63 | 10 / 10 | — | 0,20 / 0,22 / 0,47 (98) | 0,34 / 0,19 |
| Q3 | llama3.2:3b | central | emb30 | resumo:1200 | 80 | r1 | 0,70 | 1,81 | 62 | 10 / 12 | — | 0,20 / 0,27 / 0,40 (98) | 0,47 / 0,29 |
| Q3 | llama3.2:3b | top3 | emb30 | resumo:1200 | 80 | r1 | 0,73 | 2,09 | 52 | 10 / 10 | — | 0,21 / 0,24 / 0,42 (98) | 0,45 / 0,31 |
| Q3 | llama3.2:3b | literal | emb30 | resumo:1200 | 80 | r1 | 0,70 | 1,54 | 50 | 10 / 11 | — | 0,17 / 0,24 / 0,34 (98) | 0,41 / 0,24 |
| Q3 | llama3.2:3b | central | nenhum | resumo:1200 | 80 | r1 | 0,70 | 2,12 | 69 | 9 / 12 | — | 0,23 / 0,26 / 0,48 (98) | 0,44 / 0,30 |
| Q3 | llama3.2:3b | literal | nenhum | resumo:1200 | 80 | r1 | 0,96 | 3,25 | 100 | 10 / 12 | — | 0,31 / 0,27 / 0,58 (98) | 0,71 / 0,47 |
| Q3 | llama3.2:3b | padrao | emb30 | resumo:1200 | 80 | r2 | 0,97 | 1,72 | 54 | 10 / 9 | — | 0,17 / 0,25 / 0,38 (98) | 0,40 / 0,22 |
| Q3 | llama3.2:3b | padrao | emb30 | resumo:1200 | 80 | r3 | 0,70 | 1,39 | 51 | 9 / 10 | — | 0,14 / 0,24 / 0,31 (98) | 0,40 / 0,23 |
| Q3 | qwen2.5:3b-instruct-q8_0 | separado | emb30 | resumo:1200 | 80 | r1 | 0,98 | 1,39 | 36 | 9 / 6 | — | 0,16 / 0,29 / 0,34 (98) | 0,33 / 0,22 |
| Q3 | gemma3:4b | padrao | emb30 | resumo:1200 | 80 | r1 | 0,34 | 0,80 | 42 | 9 / 12 | — | 0,12 / 0,35 / 0,26 (98) | 0,28 / 0,22 |
| Q3 | gemma3:4b | central | emb30 | resumo:1200 | 80 | r1 | 0,34 | 0,80 | 39 | 9 / 12 | — | 0,13 / 0,38 / 0,26 (98) | 0,29 / 0,21 |
| Q3 | gemma3:4b | top3 | emb30 | resumo:1200 | 80 | r1 | 0,61 | 1,52 | 64 | 9 / 13 | — | 0,21 / 0,42 / 0,45 (98) | 0,41 / 0,27 |
| Q3 | gemma3:4b | literal | emb30 | resumo:1200 | 80 | r1 | 0,34 | 0,82 | 41 | 9 / 11 | — | 0,13 / 0,37 / 0,26 (98) | 0,28 / 0,22 |
| Q3 | gemma3:4b | central | nenhum | resumo:1200 | 80 | r1 | 0,96 | 2,47 | 115 | 10 / 12 | — | 0,28 / 0,31 / 0,58 (98) | 0,74 / 0,49 |
| Q3 | gemma3:4b | literal | nenhum | resumo:1200 | 80 | r1 | 0,64 | 1,63 | 72 | 9 / 12 | — | 0,21 / 0,39 / 0,44 (98) | 0,46 / 0,34 |
| Q3 | gemma3:4b | padrao | emb30 | resumo:1200 | 80 | r2 | 0,34 | 0,82 | 37 | 9 / 12 | — | 0,14 / 0,41 / 0,28 (98) | 0,30 / 0,23 |
| Q3 | gemma3:4b | padrao | emb30 | resumo:1200 | 80 | r3 | 0,68 | 1,63 | 74 | 9 / 11 | — | 0,18 / 0,26 / 0,36 (98) | 0,50 / 0,37 |
| Q3 | qwen2.5:3b-instruct-q8_0 | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 0,73 | 1,06 | 41 | 8 / 3 | — | 0,14 / 0,31 / 0,34 (98) | 0,29 / 0,17 |
| Q3 | gemma4:e4b | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,93 | 1,94 | 73 | 9 / 7 | — | 0,28 / 0,41 / 0,62 (98) | 0,67 / 0,43 |
| Q3 | gemma4:e4b | central+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,37 | 0,80 | 43 | 9 / 3 | — | 0,16 / 0,46 / 0,31 (98) | 0,35 / 0,28 |
| Q3 | gemma4:e4b | top3+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,04 | 75 | 9 / 8 | — | 0,28 / 0,38 / 0,64 (98) | 0,65 / 0,40 |
| Q3 | gemma4:e4b | literal+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,37 | 0,78 | 37 | 9 / 3 | — | 0,16 / 0,47 / 0,32 (98) | 0,34 / 0,26 |
| Q3 | gemma4:e4b | central+pensar:minimal | nenhum | resumo:1200 | 80 | r1 | 0,37 | 0,95 | 41 | 9 / 4 | — | 0,07 / 0,16 / 0,15 (98) | 0,31 / 0,25 |
| Q3 | gemma4:e4b | literal+pensar:minimal | nenhum | resumo:1200 | 80 | r1 | 0,03 | 0,07 | 3 | 9 / 1 | — | 0,02 / 0,50 / 0,03 (98) | 0,01 / 0,01 |
| Q3 | gemma4:e4b | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r2 | 0,92 | 1,91 | 73 | 9 / 7 | — | 0,28 / 0,41 / 0,62 (98) | 0,63 / 0,40 |
| Q3 | gemma4:e4b | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r3 | 0,96 | 1,89 | 88 | 9 / 8 | — | 0,29 / 0,41 / 0,61 (98) | 0,85 / 0,54 |
| Q3 | qwen2.5:3b-instruct-q8_0 | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,80 | 1,09 | 36 | 28 / 5 | — | 0,07 / 0,19 / 0,17 (98) | 0,16 / 0,09 |
| Q3 | qwen2.5:3b-instruct-q8_0 | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,86 | 0,99 | 26 | 27 / 3 | — | 0,12 / 0,30 / 0,30 (98) | 0,26 / 0,12 |
| Q3 | qwen2.5:0.5b | separado | emb30 | resumo:1200 | 80 | r1 | 0,01 | 0,04 | 5 | 9 / 8 | — | 0,00 / 0,00 / 0,00 (98) | 0,01 / 0,00 |
| Q3 | qwen2.5:0.5b | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 0,00 | — | 0 | 7 / 5 | — | 0,00 / 0,00 / 0,00 (98) | — |
| Q3 | qwen2.5:0.5b | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,17 | 1,03 | 30 | 28 / 25 | — | 0,03 / 0,17 / 0,07 (98) | 0,02 / 0,01 |
| Q3 | qwen2.5:0.5b | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,16 | 0,25 | 10 | 28 / 26 | — | 0,03 / 0,26 / 0,07 (98) | 0,05 / 0,02 |
| Q3 | gemma3:4b | separado | emb30 | resumo:1200 | 80 | r1 | 0,62 | 1,48 | 69 | 9 / 12 | — | 0,20 / 0,41 / 0,40 (98) | 0,46 / 0,32 |
| Q3 | gemma3:4b | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 0,65 | 1,46 | 72 | 8 / 8 | — | 0,21 / 0,44 / 0,45 (98) | 0,53 / 0,34 |
| Q3 | gemma3:4b | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,91 | 3,05 | 140 | 27 / 12 | — | 0,32 / 0,28 / 0,62 (98) | 0,81 / 0,60 |
| Q3 | gemma3:4b | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 1,00 | 3,31 | 151 | 27 / 11 | — | 0,37 / 0,30 / 0,68 (98) | 0,91 / 0,69 |
| Q3 | llama3.2:3b | separado | emb30 | resumo:1200 | 80 | r1 | 0,70 | 1,57 | 56 | 9 / 10 | — | 0,15 / 0,22 / 0,36 (98) | 0,24 / 0,14 |
| Q3 | llama3.2:3b | padrao+idcurto | emb30 | resumo:1200 | 80 | r1 | 0,71 | 1,46 | 64 | 8 / 5 | — | 0,21 / 0,33 / 0,49 (98) | 0,47 / 0,27 |
| Q3 | llama3.2:3b | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,98 | 3,80 | 104 | 29 / 16 | — | 0,31 / 0,23 / 0,60 (98) | 0,52 / 0,33 |
| Q3 | llama3.2:3b | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,96 | 3,48 | 141 | 29 / 14 | — | 0,29 / 0,24 / 0,60 (98) | 0,60 / 0,42 |
| Q3 | gemma4:e4b | separado+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,94 | 2,00 | 93 | 10 / 8 | — | 0,25 / 0,35 / 0,52 (98) | 0,86 / 0,59 |
| Q3 | gemma4:e4b | padrao+idcurto+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,96 | 1,90 | 70 | 8 / 6 | — | 0,30 / 0,43 / 0,65 (98) | 0,70 / 0,45 |
| Q3 | gemma4:e4b | padrao+lote5+pensar:minimal | emb30 | resumo:1200 | 5 | r1 | 0,95 | 2,03 | 90 | 27 / 8 | — | 0,29 / 0,42 / 0,62 (98) | 0,71 / 0,47 |
| Q3 | gemma4:e4b | separado+idcurto+lote5+pensar:minimal | emb30 | resumo:1200 | 5 | r1 | 0,99 | 2,29 | 105 | 26 / 8 | — | 0,31 / 0,37 / 0,64 (98) | 0,83 / 0,59 |

## Passo 19 — modelos locais: validação (amostra Q4)

`dados/cen_validar_local.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q4 | gemma3:4b | padrao | emb30 | resumo:1200 | 80 | r1 | 0,42 | 2,12 | 77 | 33 / 13 | — | 0,24 / 0,27 / 0,47 (32) | 0,26 / 0,11 |
| Q4 | gemma3:4b | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,92 | 4,10 | 177 | 51 / 18 | — | 0,49 / 0,36 / 0,88 (32) | 0,86 / 0,49 |
| Q4 | gemma4:e4b | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 1,00 | 3,26 | 155 | 33 / 12 | — | 0,46 / 0,44 / 0,88 (32) | 0,94 / 0,54 |
| Q4 | gemma4:e4b | padrao+idcurto+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 1,00 | 3,22 | 155 | 32 / 11 | — | 0,45 / 0,45 / 0,88 (32) | 0,95 / 0,52 |
| Q4 | llama3.2:3b | padrao | emb30 | resumo:1200 | 80 | r1 | 0,30 | 0,90 | 44 | 33 / 13 | — | 0,00 / 0,00 / 0,00 (32) | 0,19 / 0,09 |
| Q4 | llama3.2:3b | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,91 | 3,89 | 125 | 55 / 27 | — | 0,48 / 0,30 / 0,81 (32) | 0,68 / 0,30 |
| Q4 | qwen2.5:3b-instruct-q8_0 | padrao | emb30 | resumo:1200 | 80 | r1 | 0,57 | 0,58 | 0 | 34 / 8 | — | 0,00 / 0,00 / 0,00 (32) | 0,00 / 0,00 |
| Q4 | qwen2.5:3b-instruct-q8_0 | literal | emb30 | resumo:1200 | 80 | r1 | 0,34 | 0,40 | 17 | 34 / 10 | — | 0,16 / 0,54 / 0,38 (32) | 0,06 / 0,02 |

## Passo 19 — modelos locais: Psicologia

`dados/cen_psicologia_local.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Psicologia | gemma3:4b | padrao | emb30 | resumo:1200 | 80 | r1 | 0,54 | 1,66 | 26 | 22 / 20 | — | 0,16 / 0,16 / 0,35 (57) | — |
| Psicologia | gemma3:4b | separado+idcurto+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,98 | 3,72 | 85 | 50 / 24 | — | 0,28 / 0,21 / 0,67 (57) | — |
| Psicologia | gemma4:e4b | padrao+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 0,61 | 1,43 | 23 | 13 / 11 | — | 0,15 / 0,33 / 0,30 (57) | — |
| Psicologia | gemma4:e4b | padrao+idcurto+pensar:minimal | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,42 | 44 | 21 / 15 | — | 0,27 / 0,32 / 0,61 (57) | — |
| Psicologia | llama3.2:3b | padrao | emb30 | resumo:1200 | 80 | r1 | 0,38 | 0,43 | 3 | 22 / 19 | — | 0,02 / 0,60 / 0,05 (57) | — |
| Psicologia | llama3.2:3b | padrao+lote5 | emb30 | resumo:1200 | 5 | r1 | 0,96 | 3,43 | 55 | 54 / 29 | — | 0,32 / 0,26 / 0,54 (57) | — |
| Psicologia | qwen2.5:3b-instruct-q8_0 | padrao | emb30 | resumo:1200 | 80 | r1 | 0,75 | 0,75 | 4 | 23 / 7 | — | 0,00 / 0,00 / 0,00 (57) | — |
| Psicologia | qwen2.5:3b-instruct-q8_0 | literal | emb30 | resumo:1200 | 80 | r1 | 0,71 | 0,72 | 19 | 23 / 8 | — | 0,07 / 0,21 / 0,17 (57) | — |

## Passo 15 — votação (r2, r3 dos vencedores)

`dados/cen_votacao.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q3 | 3.1-flash-lite | central | nenhum | resumo:1200 | 80 | r2 | 0,99 | 2,13 | 83 | 9 / 9 | 0,016 | — | 0,74 / 0,45 |
| Q3 | 3.1-flash-lite | central | nenhum | resumo:1200 | 80 | r3 | 0,99 | 2,07 | 84 | 9 / 9 | 0,016 | — | 0,72 / 0,44 |
| Q3 | 3.5-flash-lite | literal | nenhum | resumo:1200 | 80 | r2 | 0,99 | 2,18 | 109 | 9 / 13 | 0,035 | — | 0,87 / 0,61 |
| Q3 | 3.5-flash-lite | literal | nenhum | resumo:1200 | 80 | r3 | 0,99 | 2,18 | 103 | 9 / 12 | 0,032 | — | 0,85 / 0,65 |
| Q3 | 2.5-flash-lite | top3 | emb30 | resumo:1200 | 80 | r2 | 1,00 | 2,46 | 104 | 10 / 13 | 0,006 | — | 0,91 / 0,73 |
| Q3 | 2.5-flash-lite | top3 | emb30 | resumo:1200 | 80 | r3 | 0,95 | 2,11 | 96 | 9 / 11 | 0,005 | — | 0,86 / 0,67 |

## Passo 18 — outra área (Psicologia)

`dados/cen_psicologia.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Psicologia | 2.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 0,92 | 2,50 | 46 | 23 / 23 | 0,012 | 0,17 / 0,25 / 0,37 (57) | — |
| Psicologia | 2.5-flash-lite | top3 | emb30 | resumo:1200 | 80 | r1 | 0,98 | 2,34 | 44 | 23 / 23 | 0,012 | 0,29 / 0,36 / 0,61 (57) | — |
| Psicologia | 3.1-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 0,97 | 1,18 | 17 | 22 / 9 | 0,019 | 0,02 / 0,05 / 0,05 (57) | — |
| Psicologia | 3.1-flash-lite | central | nenhum | resumo:1200 | 80 | r1 | 0,99 | 2,02 | 30 | 23 / 16 | 0,029 | 0,29 / 0,37 / 0,63 (57) | — |
| Psicologia | 3.5-flash-lite | padrao | emb30 | resumo:1200 | 80 | r1 | 0,96 | 1,42 | 25 | 22 / 12 | 0,036 | 0,10 / 0,18 / 0,21 (57) | — |
| Psicologia | 3.5-flash-lite | central | nenhum | resumo:1200 | 80 | r1 | 1,00 | 2,29 | 34 | 23 / 22 | 0,061 | 0,30 / 0,36 / 0,67 (57) | — |
| Psicologia | 3.5-flash | padrao | emb30 | resumo:1200 | 80 | r1 | 1,00 | 2,08 | 33 | 23 / 42 | 0,412 | 0,30 / 0,42 / 0,68 (57) | — |

## Passo 11 — KB fim a fim, controle (2.5-flash-lite, padrão)

`dados/e2e_kb_25lite_padrao_v1.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CC inteira | 2.5-flash-lite | padrao | emb30 | titulo+resumo | 80 | r1 | 0,89 | — | 2498 | 554 / 829 | 0,387 | — | — |

## Passo 11 — KB fim a fim, 2.5-flash-lite + top3

`dados/e2e_kb_25lite_top3.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CC inteira | 2.5-flash-lite | top3 | emb30 | titulo+resumo | 80 | r1 | 0,95 | — | 2515 | 556 / 790 | 0,372 | — | — |

## Passo 11 — KB fim a fim, 3.1-flash-lite + central/nenhum

`dados/e2e_kb_31lite_central_nenhum.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CC inteira | 3.1-flash-lite | central | nenhum | titulo+resumo | 80 | r1 | 0,99 | — | 2069 | 544 / 537 | 0,941 | — | — |

## Passo 12 — cascata → 2.5-flash

`dados/cascata_vocab_2.5-flash.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q3 | cascata:2.5-flash-lite→2.5-flash(≤0) | padrao | emb30 | titulo+resumo |  | r1 | — | — | — | — | — | 0,32 / 0,38 / 0,66 (98) | — |
| Q3 | cascata:2.5-flash-lite→2.5-flash(≤1) | padrao | emb30 | titulo+resumo |  | r1 | — | — | — | — | — | 0,33 / 0,39 / 0,67 (98) | — |
| Q3 | cascata:2.5-flash-lite→2.5-flash(≤2) | padrao | emb30 | titulo+resumo |  | r1 | — | — | — | — | — | 0,33 / 0,40 / 0,68 (98) | — |

## Passo 12 — cascata → 3.5-flash

`dados/cascata_vocab_3.5-flash.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q3 | cascata:2.5-flash-lite→3.5-flash(≤0) | padrao | emb30 | titulo+resumo |  | r1 | — | — | — | — | — | 0,32 / 0,38 / 0,66 (98) | — |
| Q3 | cascata:2.5-flash-lite→3.5-flash(≤1) | padrao | emb30 | titulo+resumo |  | r1 | — | — | — | — | — | 0,33 / 0,38 / 0,67 (98) | — |
| Q3 | cascata:2.5-flash-lite→3.5-flash(≤2) | padrao | emb30 | titulo+resumo |  | r1 | — | — | — | — | — | 0,31 / 0,36 / 0,64 (98) | — |

## Passo 12 — cascata 3.5-lite → 2.5-lite

`dados/cascata_vocab_35lite.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q3 | cascata:3.5-flash-lite→2.5-flash-lite(≤0) | padrao | emb30 | titulo+resumo |  | r1 | — | — | — | — | — | 0,25 / 0,45 / 0,55 (98) | — |
| Q3 | cascata:3.5-flash-lite→2.5-flash-lite(≤1) | padrao | emb30 | titulo+resumo |  | r1 | — | — | — | — | — | 0,32 / 0,40 / 0,67 (98) | — |
| Q3 | cascata:3.5-flash-lite→2.5-flash-lite(≤2) | padrao | emb30 | titulo+resumo |  | r1 | — | — | — | — | — | 0,32 / 0,39 / 0,65 (98) | — |

## Passo 14 — CSO Classifier (sem LLM)

`dados/baseline_cso.json`

| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q3 | cso-classifier | - | cso | titulo+resumo | 0 | r1 | 0,98 | 7,62 | — | — | — | 0,16 / 0,27 / 0,38 (153) | — |
| Q3 | cso-classifier | - | cso | titulo+resumo | 0 | r1 | 0,64 | 2,32 | — | — | — | 0,16 / 0,27 / 0,38 (153) | — |
| Q3 | cso-classifier | - | cso | titulo+resumo | 0 | r1 | 0,69 | 2,40 | — | — | — | 0,16 / 0,27 / 0,38 (153) | — |

