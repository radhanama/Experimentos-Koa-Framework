## nb3 — padrão × calibrado (v2)

| modelo | config. escolhida (v2) | afinação: padrão v2 (ruído) | afinação: escolhida | validação: padrão v2 | validação: escolhida v2 (P / R) | validação: vice | ancoragem (val., escolhida) | cópia do exemplo | cobertura | US$/contrato |
|---|---|---|---|---|---|---|---|---|---|---|
| 2.5-flash-lite (linha de base) | chunk12k+temp02 | 0,13 (0,11–0,15) | 0,22 | 0,12 | 0,19 (0,15 / 0,39) | temp02 0,13 | 0,97 | 0,03 | 0,90 | 0,0198 |
| 2.5-flash | chunk12k+temp02 | 0,12 (0,12–0,13) | 0,32 | 0,13 | 0,30 (0,25 / 0,53) | chunk12k 0,33 | 1,00 | 0,00 | 0,90 | 0,0816 |
| 3.1-flash-lite | default (inércia) | 0,31 (0,29–0,35) | 0,31 | 0,33 | 0,33 (0,57 / 0,26) | temp02 0,32 | 0,90 | 0,00 | 1,00 | 0,0130 |
| 3.5-flash-lite | chunk12k+temp02 | 0,25 (0,24–0,26) | 0,38 | 0,25 | 0,37 (0,33 / 0,47) | chunk12k 0,36 | 0,99 | 0,00 | 1,00 | 0,0616 |
| 3.5-flash | chunk12k | 0,21 (0,18–0,24) | 0,33 | 0,21 | 0,30 (0,22 / 0,54) | chunk12k+think 0,32 | 0,98 | 0,00 | 1,00 | 0,3058 |
| 3.6-flash | chunk12k | 0,23 (0,21–0,25) | 0,31 | 0,23 | 0,31 (0,22 / 0,57) | chunk12k+think 0,30 | 0,98 | 0,00 | 1,00 | n/v |
| gemma-4-31b (API) | base (inércia) | 0,17 (0,15–0,18) | 0,17 | 0,17 | 0,17 (0,11 / 0,43) | temp02 0,16 | 0,99 | 0,00 | 1,00 | 0,0000 |
| gemma-4-26b-a4b (API) | base | 0,15 (0,15–0,15) | 0,15 | 0,12 | 0,12 (0,09 / 0,38) | temp02 0,12 | 0,99 | 0,00 | 0,80 | 0,0000 |
| gemma4:e4b (local) | think | 0,10 (0,09–0,11) | 0,13 | 0,10 | 0,13 (0,09 / 0,32) | chunk6k+think 0,11 | 0,98 | 0,00 | 1,00 | 0,0000 |
| qwen2.5:3b (local) | indep | 0,08 (0,06–0,09) | 0,13 | 0,08 | 0,10 (0,12 / 0,14) | chunk6k 0,05 | 0,84 | 0,10 | 0,90 | 0,0000 |
| llama3.2:3b (local) | nenhuma (cobertura < 0,90) | 0,05 (0,02–0,08) | — | 0,05 | 0,05 (0,09 / 0,04) | — | 0,60 | 0,36 | 0,70 | 0,0000 |
| gemma3:4b (local) | nenhuma (cobertura < 0,90) | 0,00 (0,00–0,00) | — | 0,00 | 0,00 (0,00 / 0,00) | — | 0,41 | 0,58 | 0,60 | 0,0000 |
| qwen2.5:0.5b (local) | nenhuma (cobertura < 0,90) | 0,00 (0,00–0,01) | — | 0,00 | 0,00 (0,00 / 0,00) | — | 0,39 | 0,50 | 0,80 | 0,0000 |

## v1 × v2

| modelo | padrão afinação v1 | padrão afinação v2 | ancoragem padrão (af.) | cópia do exemplo (af.) | escolhida v1 | escolhida v2 |
|---|---|---|---|---|---|---|
| 2.5-flash-lite (linha de base) | 0,16 | 0,13 | 0,75 | 0,04 | chunk12k+temp02 | chunk12k+temp02 |
| 2.5-flash | 0,16 | 0,12 | 0,76 | 0,03 | chunk12k+temp02 | chunk12k+temp02 |
| 3.1-flash-lite | 0,35 | 0,31 | 0,93 | 0,01 | default | default |
| 3.5-flash-lite | 0,30 | 0,25 | 0,88 | 0,01 | chunk12k+temp02 | chunk12k+temp02 |
| 3.5-flash | 0,24 | 0,21 | 0,81 | 0,03 | chunk12k | chunk12k |
| 3.6-flash | 0,25 | 0,23 | 0,82 | 0,02 | chunk12k | chunk12k |
| gemma-4-31b (API) | 0,13 | 0,17 | 0,99 | 0,00 | think | base |
| gemma-4-26b-a4b (API) | 0,12 | 0,15 | 1,00 | 0,00 | base | base |
| gemma4:e4b (local) | 0,07 | 0,10 | 0,99 | 0,00 | think | think |
| qwen2.5:3b (local) | 0,06 | 0,08 | 0,81 | 0,15 | base | indep |
| llama3.2:3b (local) | 0,01 | 0,05 | 0,65 | 0,34 | nenhuma | nenhuma |
| gemma3:4b (local) | 0,00 | 0,00 | 0,13 | 0,87 | nenhuma | nenhuma |
| qwen2.5:0.5b (local) | 0,00 | 0,00 | 0,58 | 0,42 | nenhuma | nenhuma |

## Exploratório excompact

| modelo | conjunto | config. | primária v2 (P / R) | primária v1 | ancoragem | cópia do exemplo | cobertura | predicados da TBox | s/contrato | US$/contrato |
|---|---|---|---|---|---|---|---|---|---|---|
| 2.5-flash-lite (linha de base) | tuning10 | default | 0,13 (0,09 / 0,35) | 0,16 | 0,75 | 0,04 | 0,93 | 0,80 | 37 | 0,0105 |
| 2.5-flash-lite (linha de base) | tuning10 | chunk12k+temp02 | 0,22 (0,17 / 0,49) | 0,23 | 1,00 | 0,00 | 0,90 | 0,94 | 65 | 0,0197 |
| 2.5-flash-lite (linha de base) | tuning10 | excompact | 0,18 (0,11 / 0,66) | 0,16 | 0,89 | 0,02 | 1,00 | 0,83 | 29 | 0,0075 |
| 2.5-flash-lite (linha de base) | tuning10 | excompact+tboxcut | 0,21 (0,13 / 0,66) | 0,20 | 0,92 | 0,01 | 1,00 | 0,71 | 30 | 0,0078 |
| 2.5-flash-lite (linha de base) | validation10 | default | 0,12 (0,08 / 0,35) | 0,15 | 0,76 | 0,03 | 1,00 | 0,86 | 39 | 0,0104 |
| 2.5-flash-lite (linha de base) | validation10 | chunk12k+temp02 | 0,19 (0,15 / 0,39) | 0,23 | 0,97 | 0,03 | 0,90 | 0,96 | 47 | 0,0198 |
| 2.5-flash-lite (linha de base) | validation10 | excompact | 0,14 (0,08 / 0,48) | 0,12 | 0,84 | 0,01 | 1,00 | 0,79 | 68 | 0,0086 |
| 2.5-flash-lite (linha de base) | validation10 | excompact+tboxcut | 0,13 (0,09 / 0,53) | 0,11 | 0,82 | 0,02 | 0,90 | 0,82 | 36 | 0,0083 |
| gemma-4-26b-a4b (API) | tuning10 | base | 0,15 (0,09 / 0,51) | 0,12 | 1,00 | 0,00 | 1,00 | 1,00 | 341 | 0,0000 |
| gemma-4-26b-a4b (API) | tuning10 | excompact | 0,16 (0,10 / 0,53) | 0,15 | 0,94 | 0,02 | 1,00 | 1,00 | 490 | 0,0000 |
| gemma-4-26b-a4b (API) | tuning10 | excompact+tboxcut | 0,16 (0,09 / 0,59) | 0,17 | 0,94 | 0,02 | 1,00 | 1,00 | 467 | 0,0000 |
| gemma-4-26b-a4b (API) | validation10 | base | 0,12 (0,09 / 0,38) | 0,09 | 0,99 | 0,00 | 0,80 | 1,00 | 378 | 0,0000 |
| gemma-4-26b-a4b (API) | validation10 | excompact | 0,16 (0,10 / 0,51) | 0,17 | 0,93 | 0,02 | 1,00 | 1,00 | 455 | 0,0000 |
| gemma-4-26b-a4b (API) | validation10 | excompact+tboxcut | 0,18 (0,11 / 0,62) | 0,20 | 0,96 | 0,01 | 1,00 | 1,00 | 482 | 0,0000 |
| gemma4:e4b (local) | tuning10 | base | 0,10 (0,06 / 0,41) | 0,07 | 0,99 | 0,00 | 1,00 | 0,85 | 446 | 0,0000 |
| gemma4:e4b (local) | tuning10 | think | 0,13 (0,08 / 0,36) | 0,08 | 0,99 | 0,00 | 1,00 | 0,95 | 583 | 0,0000 |
| gemma4:e4b (local) | tuning10 | excompact | 0,13 (0,08 / 0,49) | 0,09 | 0,97 | 0,01 | 1,00 | 0,88 | 496 | 0,0000 |
| gemma4:e4b (local) | tuning10 | excompact+tboxcut | 0,14 (0,08 / 0,57) | 0,10 | 0,94 | 0,02 | 1,00 | 0,91 | 450 | 0,0000 |
| gemma4:e4b (local) | validation10 | base | 0,10 (0,06 / 0,45) | 0,04 | 0,99 | 0,00 | 1,00 | 0,85 | 461 | 0,0000 |
| gemma4:e4b (local) | validation10 | think | 0,13 (0,09 / 0,32) | 0,06 | 0,98 | 0,00 | 1,00 | 0,90 | 637 | 0,0000 |
| gemma4:e4b (local) | validation10 | excompact | 0,12 (0,08 / 0,46) | 0,09 | 0,95 | 0,01 | 0,90 | 0,89 | 506 | 0,0000 |
| gemma4:e4b (local) | validation10 | excompact+tboxcut | 0,12 (0,08 / 0,47) | 0,09 | 0,96 | 0,01 | 0,90 | 0,90 | 458 | 0,0000 |
| qwen2.5:3b (local) | tuning10 | base | 0,08 (0,08 / 0,13) | 0,06 | 0,81 | 0,15 | 0,90 | 0,98 | 559 | 0,0000 |
| qwen2.5:3b (local) | tuning10 | indep | 0,13 (0,12 / 0,16) | 0,09 | 0,89 | 0,08 | 1,00 | 0,95 | 392 | 0,0000 |
| qwen2.5:3b (local) | tuning10 | excompact | 0,04 (0,02 / 0,13) | 0,03 | 0,60 | 0,13 | 1,00 | 0,95 | 1257 | 0,0000 |
| qwen2.5:3b (local) | tuning10 | excompact+tboxcut | 0,04 (0,02 / 0,15) | 0,03 | 0,67 | 0,10 | 1,00 | 0,98 | 994 | 0,0000 |
| qwen2.5:3b (local) | validation10 | base | 0,08 (0,08 / 0,12) | 0,05 | 0,88 | 0,10 | 1,00 | 0,97 | 545 | 0,0000 |
| qwen2.5:3b (local) | validation10 | indep | 0,10 (0,12 / 0,14) | 0,08 | 0,84 | 0,10 | 0,90 | 0,98 | 428 | 0,0000 |
| qwen2.5:3b (local) | validation10 | excompact | 0,04 (0,03 / 0,15) | 0,03 | 0,63 | 0,14 | 1,00 | 0,94 | 1264 | 0,0000 |
| qwen2.5:3b (local) | validation10 | excompact+tboxcut | 0,05 (0,03 / 0,14) | 0,05 | 0,69 | 0,09 | 1,00 | 0,97 | 1034 | 0,0000 |

## nb3 — padrão × calibrado (v1)

| modelo | config. escolhida | afinação: padrão (faixa de ruído) | afinação: escolhida | validação: padrão | validação: escolhida | núcleo fortes (val.) padrão → escolhida | cobertura (val.) | predicados da TBox (val.) | metadados F1 (val.) | US$/contrato | s/contrato |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2.5-flash-lite (linha de base) | chunk12k+temp02 | 0,16 (0,13–0,19) | 0,23 | 0,15 | 0,23 | 0,34 → 0,37 | 0,90 | 0,96 | 0,73 | 0,0198 | 47 |
| 2.5-flash | chunk12k+temp02 | 0,16 (0,14–0,18) | 0,33 | 0,16 | 0,33 | 0,44 → 0,48 | 0,90 | 0,98 | 0,75 | 0,0816 | 172 |
| 3.1-flash-lite | default (inércia) | 0,35 (0,31–0,40) | 0,35 | 0,32 | 0,32 | 0,33 → 0,33 | 1,00 | 0,84 | 0,84 | 0,0130 | 16 |
| 3.5-flash-lite | chunk12k+temp02 | 0,30 (0,29–0,31) | 0,36 | 0,31 | 0,39 | 0,74 → 0,61 | 1,00 | 0,98 | 0,86 | 0,0616 | 30 |
| 3.5-flash | chunk12k | 0,24 (0,22–0,26) | 0,33 | 0,25 | 0,36 | 0,60 → 0,57 | 1,00 | 0,98 | 0,83 | 0,3058 | 61 |
| 3.6-flash | chunk12k | 0,25 (0,24–0,26) | 0,33 | 0,30 | 0,34 | 0,60 → 0,59 | 1,00 | 0,98 | 0,80 | n/v | 67 |
| gemma-4-31b (API) | think | 0,13 (0,13–0,13) | 0,13 | 0,14 | 0,14 | 0,27 → 0,27 | 1,00 | 1,00 | 0,80 | 0,0000 | 1317 |
| gemma-4-26b-a4b (API) | base | 0,12 (0,11–0,13) | 0,12 | 0,09 | 0,09 | 0,15 → 0,15 | 0,80 | 1,00 | 0,63 | 0,0000 | 378 |
| gemma4:e4b (local) | think | 0,07 (0,06–0,07) | 0,08 | 0,04 | 0,06 | 0,08 → 0,09 | 1,00 | 0,90 | 0,73 | 0,0000 | 637 |
| qwen2.5:3b (local) | base | 0,06 (0,04–0,09) | 0,06 | 0,05 | 0,05 | 0,09 → 0,09 | 1,00 | 0,97 | 0,39 | 0,0000 | 545 |

## nb3 — todas as configurações na afinação

| modelo | configuração | rep. | primária (afinação) | cobertura | predicados da TBox | tokens de saída/contrato |
|---|---|---|---|---|---|---|
| 2.5-flash-lite (linha de base) | chunk12k+temp02 **←** | 1 | 0,23 | 0,90 | 0,94 | 21053 |
| 2.5-flash-lite (linha de base) | temp02 | 1 | 0,21 | 1,00 | 0,71 | 16188 |
| 2.5-flash-lite (linha de base) | think (vice) | 1 | 0,17 | 1,00 | 0,87 | 13585 |
| 2.5-flash-lite (linha de base) | default | 3 | 0,16 | 0,93 | 0,80 | 15376 |
| 2.5-flash-lite (linha de base) | temp02+think | 1 | 0,15 | 1,00 | 0,89 | 14226 |
| 2.5-flash-lite (linha de base) | chunk12k | 1 | 0,14 | 0,80 | 0,95 | 20998 |
| 2.5-flash-lite (linha de base) | indep | 1 | 0,14 | 1,00 | 0,87 | 14720 |
| 2.5-flash-lite (linha de base) | extrim15k | 1 | 0,13 | 1,00 | 0,81 | 13437 |
| 2.5-flash | chunk12k (vice) | 1 | 0,34 | 1,00 | 0,97 | 18480 |
| 2.5-flash | chunk12k+temp02 **←** | 1 | 0,33 | 1,00 | 0,97 | 18319 |
| 2.5-flash | temp02 | 1 | 0,25 | 1,00 | 0,97 | 14950 |
| 2.5-flash | indep | 1 | 0,18 | 1,00 | 0,94 | 14375 |
| 2.5-flash | default | 3 | 0,16 | 1,00 | 0,98 | 14329 |
| 2.5-flash | extrim15k | 1 | 0,15 | 1,00 | 0,95 | 14491 |
| 2.5-flash | think | 1 | 0,14 | 1,00 | 0,96 | 14642 |
| 3.1-flash-lite | think | 1 | 0,39 | 1,00 | 0,81 | 6840 |
| 3.1-flash-lite | default **←** | 3 | 0,35 | 1,00 | 0,80 | 2470 |
| 3.1-flash-lite | indep | 1 | 0,33 | 1,00 | 0,84 | 4895 |
| 3.1-flash-lite | temp02 (vice) | 1 | 0,33 | 1,00 | 0,85 | 2736 |
| 3.1-flash-lite | chunk12k | 1 | 0,26 | 1,00 | 0,96 | 5407 |
| 3.1-flash-lite | extrim15k | 1 | 0,24 | 1,00 | 0,96 | 2378 |
| 3.5-flash-lite | chunk12k (vice) | 1 | 0,36 | 1,00 | 0,96 | 11737 |
| 3.5-flash-lite | chunk12k+temp02 **←** | 1 | 0,36 | 1,00 | 0,96 | 12414 |
| 3.5-flash-lite | chunk12k+think | 1 | 0,31 | 1,00 | 0,96 | 9400 |
| 3.5-flash-lite | temp02 | 1 | 0,31 | 1,00 | 0,98 | 8700 |
| 3.5-flash-lite | default | 3 | 0,30 | 1,00 | 0,98 | 9206 |
| 3.5-flash-lite | indep | 1 | 0,28 | 1,00 | 1,00 | 9177 |
| 3.5-flash-lite | think | 1 | 0,27 | 0,90 | 0,94 | 6135 |
| 3.5-flash-lite | extrim15k | 1 | 0,25 | 1,00 | 0,96 | 5093 |
| 3.5-flash | chunk12k **←** | 1 | 0,33 | 1,00 | 0,97 | 16327 |
| 3.5-flash | chunk12k+think (vice) | 1 | 0,32 | 1,00 | 0,97 | 16241 |
| 3.5-flash | think | 1 | 0,30 | 1,00 | 0,96 | 9654 |
| 3.5-flash | temp02 | 1 | 0,25 | 1,00 | 0,97 | 10783 |
| 3.5-flash | default | 3 | 0,24 | 1,00 | 0,97 | 11431 |
| 3.5-flash | indep | 1 | 0,22 | 1,00 | 0,99 | 11094 |
| 3.5-flash | extrim15k | 1 | 0,17 | 1,00 | 0,97 | 7060 |
| 3.6-flash | chunk12k **←** | 1 | 0,33 | 1,00 | 0,97 | 15277 |
| 3.6-flash | think (vice) | 1 | 0,31 | 1,00 | 0,96 | 9120 |
| 3.6-flash | chunk12k+think | 1 | 0,30 | 1,00 | 0,97 | 14757 |
| 3.6-flash | default | 3 | 0,25 | 1,00 | 0,97 | 11191 |
| 3.6-flash | temp02 | 1 | 0,24 | 1,00 | 0,98 | 11085 |
| 3.6-flash | indep | 1 | 0,22 | 1,00 | 0,99 | 10660 |
| 3.6-flash | extrim15k | 1 | 0,15 | 1,00 | 0,94 | 6994 |
| gemma-4-31b (API) | temp02+think (vice) | 1 | 0,13 | 1,00 | 1,00 | 30356 |
| gemma-4-31b (API) | think **←** | 1 | 0,13 | 1,00 | 1,00 | 29561 |
| gemma-4-31b (API) | base | 3 | 0,13 | 1,00 | 1,00 | 12175 |
| gemma-4-31b (API) | temp02 | 1 | 0,12 | 1,00 | 1,00 | 14425 |
| gemma-4-31b (API) | chunk6k | 1 | 0,11 | 1,00 | 1,00 | 14762 |
| gemma-4-31b (API) | indep | 1 | 0,11 | 1,00 | 1,00 | 18020 |
| gemma-4-31b (API) | exdrop | 1 | 0,06 | 1,00 | 0,88 | 7520 |
| gemma-4-26b-a4b (API) | base **←** | 3 | 0,12 | 1,00 | 1,00 | 15384 |
| gemma-4-26b-a4b (API) | temp02 (vice) | 1 | 0,11 | 1,00 | 1,00 | 15694 |
| gemma-4-26b-a4b (API) | chunk6k | 1 | 0,10 | 1,00 | 1,00 | 17626 |
| gemma-4-26b-a4b (API) | indep | 1 | 0,10 | 1,00 | 1,00 | 19759 |
| gemma-4-26b-a4b (API) | exdrop | 1 | 0,06 | 1,00 | 0,61 | 9063 |
| gemma-4-26b-a4b (API) | think | 1 | 0,04 | 0,60 | 0,99 | 46879 |
| gemma4:e4b (local) | think **←** | 1 | 0,08 | 1,00 | 0,95 | 21498 |
| gemma4:e4b (local) | chunk6k+think (vice) | 1 | 0,07 | 1,00 | 0,93 | 27236 |
| gemma4:e4b (local) | chunk6k | 1 | 0,07 | 1,00 | 0,89 | 18764 |
| gemma4:e4b (local) | base | 3 | 0,07 | 1,00 | 0,85 | 17626 |
| gemma4:e4b (local) | temp02 | 1 | 0,06 | 1,00 | 0,89 | 20025 |
| gemma4:e4b (local) | indep | 1 | 0,05 | 1,00 | 0,81 | 20508 |
| gemma4:e4b (local) | exdrop | 1 | 0,01 | 0,90 | 0,32 | 9679 |
| qwen2.5:3b (local) | chunk6k+indep | 1 | 0,10 | 0,80 | 0,96 | 6554 |
| qwen2.5:3b (local) | indep | 1 | 0,09 | 1,00 | 0,95 | 9763 |
| qwen2.5:3b (local) | chunk6k (vice) | 1 | 0,09 | 1,00 | 0,98 | 7496 |
| qwen2.5:3b (local) | base **←** | 3 | 0,06 | 0,90 | 0,98 | 14076 |
| llama3.2:3b (local) | indep | 1 | 0,02 | 0,70 | 0,78 | 19380 |
| llama3.2:3b (local) | base | 3 | 0,01 | 0,80 | 0,41 | 21142 |
| llama3.2:3b (local) | chunk6k | 1 | 0,00 | 0,80 | 0,38 | 27079 |
| gemma3:4b (local) | indep | 1 | 0,01 | 0,80 | 0,44 | 8153 |
| gemma3:4b (local) | base | 3 | 0,00 | 0,63 | 0,23 | 9482 |
| gemma3:4b (local) | chunk6k | 1 | 0,00 | 0,70 | 0,25 | 13476 |
| gemma3:4b (local) | exdrop | 1 | 0,00 | 0,00 | 0,00 | 10394 |
| gemma3:4b (local) | temp02 | 1 | 0,00 | 0,70 | 0,18 | 9856 |
| qwen2.5:0.5b (local) | base | 3 | 0,00 | 0,37 | 0,71 | 30288 |
| qwen2.5:0.5b (local) | think | 1 | 0,00 | 0,00 | 0,00 | 0 |

## A referência se parece mais com qual modelo?

| modelo (padrão) | conjunto | F1 específicos vs Antony (média; faixa) | metadados F1 | predicados da TBox | fatos/contrato |
|---|---|---|---|---|---|
| 2.5-flash-lite (linha de base) | tuning10 (3 rep.) | 0,16 (0,13–0,19) | 0,74 | 0,80 | 67 |
| 2.5-flash-lite (linha de base) | validation10 (1 rep.) | 0,15 (0,15–0,15) | 0,81 | 0,86 | 78 |
| 3.6-flash | tuning10 (3 rep.) | 0,25 (0,24–0,26) | 0,90 | 0,97 | 59 |
| 3.6-flash | validation10 (1 rep.) | 0,30 (0,30–0,30) | 0,87 | 1,00 | 55 |

## nb5

| modelo | válidas | recall conceitos | recall question frames | recall taxonomias | recall níveis | nº conceitos (ref. 8) | evidência literal | US$/execução |
|---|---|---|---|---|---|---|---|---|
| 2.5-flash-lite (linha de base) | 3/3 | 0,88 | 0,97 | 0,44 | 0,68 | 50 | 0,99 | 0,0190 |
| 2.5-flash | 2/3 | 0,50 | 1,00 | 0,50 | 0,55 | 6 | 1,00 | 0,0593 |
| 3.1-flash-lite | 3/3 | 0,38 | 0,06 | 0,56 | 0,20 | 3 | 1,00 | 0,0050 |
| 3.5-flash-lite | 3/3 | 0,42 | 1,00 | 0,44 | 0,16 | 3 | 0,94 | 0,0125 |
| 3.5-flash | 3/3 | 0,50 | 1,00 | 0,33 | 0,67 | 7 | 0,97 | 0,0888 |
| 3.6-flash | 3/3 | 0,50 | 1,00 | 0,33 | 0,67 | 6 | 0,97 | n/v |
| gemma-4-31b (API) | 3/3 | 0,50 | 0,27 | 0,33 | 0,13 | 4 | 0,88 | 0,0000 |
| gemma-4-26b-a4b (API) | 3/3 | 0,50 | 0,00 | 0,56 | 0,23 | 5 | 1,00 | 0,0000 |
| gemma4:e4b (local) | 3/3 | 0,71 | 0,76 | 0,56 | 0,67 | 10 | 0,99 | 0,0000 |
| qwen2.5:3b (local) | 1/1 | 0,25 | 0,82 | 0,00 | 0,13 | 4 | 0,35 | 0,0000 |
| llama3.2:3b (local) | 0/1 | — | — | — | — | — | — | 0,0000 |
| gemma3:4b (local) | 3/3 | 0,92 | 0,12 | 0,00 | 0,13 | 14 | 0,92 | 0,0000 |
| qwen2.5:0.5b (local) | 0/1 | — | — | — | — | — | — | 0,0000 |

## nb6

| modelo | estrutura exigida | critérios | question frames | falhou em |
|---|---|---|---|---|
| 2.5-flash-lite (linha de base) | passa | 11 | 11 | — |
| 2.5-flash | passa | 11 | 11 | — |
| 3.1-flash-lite | não passa | 11 | 11 | signatures_anchored,level_rules |
| 3.5-flash-lite | passa | 11 | 11 | — |
| 3.5-flash | não passa | 11 | 11 | criteria_with_signature |
| 3.6-flash | passa | 11 | 11 | — |
| gemma-4-31b (API) | passa | 11 | 11 | — |
| gemma-4-26b-a4b (API) | passa | 11 | 11 | — |
| gemma4:e4b (local) | passa | 5 | 11 | — |
| qwen2.5:3b (local) | não passa | 26 | 0 | qf_1_criterion,signatures_anchored |
| llama3.2:3b (local) | não passa | 3 | 0 | valid>=0.95,qf_1_criterion,criteria_with_signature,signatures_anchored |
| gemma3:4b (local) | não passa | 0 | 11 | qf_1_criterion,criteria_with_signature |
| qwen2.5:0.5b (local) | não passa | — | — | failed: ValueError: Semantic rules contain forbidden contract-dependent content (contrato_*, clausula_*, supports_* or requires_ |

## Gasto

Chamadas registradas: 6785. Gasto com preço conhecido: **US$ 42.29**.
Sem preço na tabela: gemma-4-26b-a4b-it — 5.74 M tokens de entrada, 2.33 M de saída (US$ não verificado).
Sem preço na tabela: gemini-3.6-flash — 8.30 M tokens de entrada, 1.57 M de saída (US$ não verificado).
Sem preço na tabela: gemma-4-31b-it — 3.92 M tokens de entrada, 1.80 M de saída (US$ não verificado).

