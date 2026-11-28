# Intervalos de confiança e comparações pareadas

Gerado por `analise_ic.py` a partir das saídas guardadas; nenhuma chamada de geração. Taxa: Wilson 95%. Diferença: bootstrap pareado por percentil, 10000 reamostragens, semente 20261127.

## QuemPUC, acerto contra as palavras-chave do autor (limiar 0,75)

### Validação (CC, 32 obras com palavra-chave)

| modelo | configuração | n | acerto [IC 95%] | precisão | conceitos/obra | padrão | ganho sobre o padrão [IC] | p (McNemar) | dif. para a produção calibrada [IC] |
|---|---|---|---|---|---|---|---|---|---|
| gemini-2.5-flash-lite | separado+idcurto+lote5+emb30 | 32 | 0.88 [0.72, 0.95] | 0.44 | 3.8 | 0.72 | +0.16 [0.03, 0.28] | 0.062 | — |
| gemini-2.5-flash | padrao+lote5+emb30 | 32 | 0.88 [0.72, 0.95] | 0.37 | 4.6 | 0.34 | +0.53 [0.34, 0.72] | 0.000 | +0.00 [-0.12, 0.12] |
| gemini-3.5-flash | padrao+lote5+emb30 | 32 | 0.88 [0.72, 0.95] | 0.45 | 3.1 | 0.84 | +0.03 [-0.06, 0.12] | 1.000 | +0.00 [-0.09, 0.09] |
| gemini-3.1-flash-lite | central+nenhum | 32 | 0.81 [0.65, 0.91] | 0.47 | 3.1 | 0.53 | +0.28 [0.09, 0.47] | 0.012 | -0.06 [-0.16, 0.00] |
| gemini-3.5-flash-lite | literal+nenhum | 32 | 0.84 [0.68, 0.93] | 0.51 | 2.3 | 0.69 | +0.16 [0.00, 0.31] | 0.125 | -0.03 [-0.09, 0.00] |
| gemma-4-26b-a4b-it | separado+idcurto+lote5+pensar:minimal+emb30 | 32 | 0.88 [0.72, 0.95] | 0.41 | 4.0 | 0.88 | +0.00 [-0.09, 0.09] | 1.000 | +0.00 [-0.09, 0.09] |
| gemma-4-31b-it | padrao+emb30 | 32 | 0.91 [0.76, 0.97] | 0.52 | 2.8 | — | — | — | +0.03 [0.00, 0.09] |
| gemma4:e4b | padrao+idcurto+pensar:minimal+emb30 | 32 | 0.88 [0.72, 0.95] | 0.45 | 3.2 | 0.88 | +0.00 [-0.12, 0.12] | 1.000 | +0.00 [-0.09, 0.09] |
| gemma3:4b | separado+idcurto+lote5+emb30 | 32 | 0.88 [0.72, 0.95] | 0.36 | 4.2 | 0.47 | +0.41 [0.19, 0.62] | 0.002 | +0.00 [0.00, 0.00] |
| llama3.2:3b | padrao+lote5+emb30 | 32 | 0.81 [0.65, 0.91] | 0.30 | 4.9 | 0.00 | +0.81 [0.66, 0.94] | 0.000 | -0.06 [-0.22, 0.09] |
| qwen2.5:3b-instruct-q8_0 | literal+emb30 | 32 | 0.38 [0.23, 0.55] | 0.54 | 0.8 | 0.00 | +0.38 [0.22, 0.56] | 0.000 | -0.50 [-0.69, -0.34] |

### Psicologia (57 obras com palavra-chave)

| modelo | configuração | n | acerto [IC 95%] | precisão | conceitos/obra | padrão | ganho sobre o padrão [IC] | p (McNemar) | dif. para a produção calibrada [IC] |
|---|---|---|---|---|---|---|---|---|---|
| gemini-2.5-flash-lite | separado+idcurto+lote5+emb30 | 57 | 0.70 [0.57, 0.80] | 0.28 | 3.1 | 0.37 | +0.33 [0.18, 0.49] | 0.000 | — |
| gemini-2.5-flash | padrao+lote5+emb30 | 57 | 0.67 [0.54, 0.78] | 0.26 | 3.5 | 0.63 | +0.04 [-0.07, 0.14] | 0.754 | -0.04 [-0.14, 0.05] |
| gemini-3.5-flash | padrao+lote5+emb30 | 57 | 0.70 [0.57, 0.80] | 0.34 | 2.5 | 0.68 | +0.02 [-0.05, 0.09] | 1.000 | +0.00 [-0.12, 0.12] |
| gemini-3.1-flash-lite | central+nenhum | 57 | 0.63 [0.50, 0.74] | 0.37 | 2.1 | 0.05 | +0.58 [0.44, 0.72] | 0.000 | -0.07 [-0.19, 0.05] |
| gemini-3.5-flash-lite | literal+nenhum | 57 | 0.60 [0.47, 0.71] | 0.34 | 2.1 | 0.21 | +0.39 [0.23, 0.54] | 0.000 | -0.11 [-0.23, 0.02] |
| gemma-4-26b-a4b-it | separado+idcurto+lote5+pensar:minimal+emb30 | 57 | 0.67 [0.54, 0.78] | 0.29 | 3.0 | 0.63 | +0.04 [-0.05, 0.12] | 0.688 | -0.04 [-0.12, 0.07] |
| gemma-4-31b-it | padrao+emb30 | 57 | 0.65 [0.52, 0.76] | 0.39 | 2.2 | — | — | — | -0.05 [-0.18, 0.05] |
| gemma4:e4b | padrao+idcurto+pensar:minimal+emb30 | 57 | 0.61 [0.48, 0.73] | 0.32 | 2.3 | 0.30 | +0.32 [0.19, 0.44] | 0.000 | -0.09 [-0.21, 0.04] |
| gemma3:4b | separado+idcurto+lote5+emb30 | 57 | 0.67 [0.54, 0.78] | 0.21 | 3.5 | 0.35 | +0.32 [0.18, 0.46] | 0.000 | -0.04 [-0.16, 0.09] |
| llama3.2:3b | padrao+lote5+emb30 | 57 | 0.54 [0.42, 0.67] | 0.26 | 3.1 | 0.05 | +0.49 [0.35, 0.63] | 0.000 | -0.16 [-0.28, -0.04] |
| qwen2.5:3b-instruct-q8_0 | literal+emb30 | 57 | 0.18 [0.10, 0.29] | 0.21 | 0.8 | 0.00 | +0.18 [0.09, 0.28] | 0.002 | -0.53 [-0.67, -0.37] |

### Ajuste (CC, 98 obras com palavra-chave)

| modelo | configuração | n | acerto [IC 95%] | precisão | conceitos/obra | padrão | ganho sobre o padrão [IC] | p (McNemar) | dif. para a produção calibrada [IC] |
|---|---|---|---|---|---|---|---|---|---|
| gemini-2.5-flash-lite | separado+idcurto+lote5+emb30 | 98 | 0.68 [0.59, 0.77] | 0.33 | 2.7 | 0.63 | +0.05 [-0.02, 0.12] | 0.267 | — |
| gemini-2.5-flash | padrao+lote5+emb30 | 98 | 0.67 [0.58, 0.76] | 0.35 | 2.5 | 0.39 | +0.29 [0.18, 0.40] | 0.000 | -0.01 [-0.07, 0.06] |
| gemini-3.5-flash | padrao+lote5+emb30 | 98 | 0.66 [0.57, 0.75] | 0.37 | 2.4 | 0.58 | +0.08 [0.02, 0.14] | 0.021 | -0.02 [-0.08, 0.04] |
| gemini-3.1-flash-lite | central+nenhum | 98 | 0.70 [0.61, 0.79] | 0.41 | 2.1 | 0.34 | +0.37 [0.26, 0.48] | 0.000 | +0.02 [-0.06, 0.10] |
| gemini-3.5-flash-lite | literal+nenhum | 98 | 0.63 [0.53, 0.72] | 0.37 | 2.2 | 0.61 | +0.02 [-0.07, 0.11] | 0.832 | -0.05 [-0.11, 0.01] |
| gemma-4-26b-a4b-it | separado+idcurto+lote5+pensar:minimal+emb30 | 98 | 0.67 [0.58, 0.76] | 0.35 | 2.6 | 0.58 | +0.09 [0.02, 0.16] | 0.022 | -0.01 [-0.07, 0.05] |
| gemma-4-31b-it | padrao+emb30 | 98 | 0.64 [0.54, 0.73] | 0.42 | 1.9 | — | — | — | -0.04 [-0.11, 0.03] |
| gemma4:e4b | padrao+idcurto+pensar:minimal+emb30 | 98 | 0.65 [0.55, 0.74] | 0.43 | 1.9 | 0.62 | +0.03 [-0.03, 0.09] | 0.508 | -0.03 [-0.10, 0.04] |
| gemma3:4b | separado+idcurto+lote5+emb30 | 98 | 0.68 [0.59, 0.77] | 0.30 | 3.3 | 0.26 | +0.43 [0.34, 0.53] | 0.000 | +0.00 [-0.06, 0.06] |
| llama3.2:3b | padrao+lote5+emb30 | 98 | 0.60 [0.50, 0.69] | 0.23 | 3.7 | 0.47 | +0.13 [0.02, 0.24] | 0.041 | -0.08 [-0.17, 0.01] |
| qwen2.5:3b-instruct-q8_0 | literal+emb30 | 98 | 0.35 [0.26, 0.45] | 0.30 | 1.4 | 0.27 | +0.08 [0.02, 0.14] | 0.021 | -0.34 [-0.44, -0.23] |

### Uma configuração para todos × uma por modelo (amostra de ajuste)

Só entram configurações rodadas em TODOS os modelos da comparação. «por modelo» é a calibrada da Tabela 2; os Gemma rodam com o raciocínio que o extrator usa.

**API Gemini (5)** — 5 modelos, 15 configurações comuns. Padrão de produção: média 0.51. Melhor configuração única: `separado+idcurto+lote5+emb30`, média 0.60 (pior modelo 0.49). Uma por modelo: média 0.67.

| configuração única | média | pior modelo | melhor modelo |
|---|---|---|---|
| `separado+idcurto+lote5+emb30` | 0.60 | 0.49 | 0.68 |
| `central+emb30` | 0.60 | 0.55 | 0.66 |
| `central+completar+emb30` | 0.58 | 0.52 | 0.61 |
| `padrao+lote5+emb30` | 0.58 | 0.44 | 0.67 |
| `separado+emb30` | 0.57 | 0.44 | 0.63 |
| `literal+emb30` | 0.57 | 0.51 | 0.61 |
| `padrao+completar+emb30` | 0.54 | 0.44 | 0.67 |
| `padrao+t0+emb30` | 0.53 | 0.34 | 0.65 |
| `padrao+idcurto+emb30` | 0.52 | 0.34 | 0.61 |
| `top3+emb30` | 0.51 | 0.31 | 0.67 |
| `padrao+t0.7+emb30` | 0.51 | 0.32 | 0.65 |
| `padrao+emb30` | 0.51 | 0.34 | 0.63 |
| `conter+emb30` | 0.50 | 0.23 | 0.65 |
| `aberto+emb30` | 0.48 | 0.26 | 0.58 |
| `fechado+emb30` | 0.26 | 0.15 | 0.48 |

Na validação a configuração única não foi rodada para: gemini-2.5-flash, gemini-3.5-flash, gemini-3.1-flash-lite, gemini-3.5-flash-lite.


**todos os calibráveis** — 11 modelos, 8 configurações comuns. Padrão de produção: média 0.49. Melhor configuração única: `separado+idcurto+lote5+emb30`, média 0.60 (pior modelo 0.30). Uma por modelo: média 0.63.

| configuração única | média | pior modelo | melhor modelo |
|---|---|---|---|
| `separado+idcurto+lote5+emb30` | 0.60 | 0.30 | 0.68 |
| `padrao+lote5+emb30` | 0.56 | 0.17 | 0.67 |
| `separado+emb30` | 0.52 | 0.34 | 0.63 |
| `padrao+idcurto+emb30` | 0.51 | 0.34 | 0.65 |
| `top3+emb30` | 0.51 | 0.31 | 0.67 |
| `central+emb30` | 0.50 | 0.26 | 0.66 |
| `padrao+emb30` | 0.49 | 0.26 | 0.64 |
| `literal+emb30` | 0.49 | 0.26 | 0.62 |

Na validação a configuração única não foi rodada para: gemini-2.5-flash, gemini-3.5-flash, gemini-3.1-flash-lite, gemini-3.5-flash-lite, gemma-4-31b-it, gemma4:e4b, llama3.2:3b, qwen2.5:3b-instruct-q8_0.



### A configuração única × a calibrada, modelo a modelo (amostra de ajuste)

Configuração única: `separado+idcurto+lote5+emb30` (nos Gemma, com o raciocínio no mínimo).

| modelo | única | calibrada | calibrada − única [IC] |
|---|---|---|---|
| gemini-2.5-flash-lite | 0.68 | 0.68 | +0.00 [0.00, 0.00] |
| gemini-2.5-flash | 0.67 | 0.67 | +0.00 [-0.06, 0.06] |
| gemini-3.5-flash | 0.64 | 0.66 | +0.02 [-0.03, 0.07] |
| gemini-3.1-flash-lite | 0.53 | 0.70 | +0.17 [0.07, 0.28] |
| gemini-3.5-flash-lite | 0.49 | 0.63 | +0.14 [0.03, 0.26] |
| gemma-4-26b-a4b-it | 0.67 | 0.67 | +0.00 [0.00, 0.00] |
| gemma-4-31b-it | 0.64 | 0.64 | +0.00 [-0.07, 0.07] |
| gemma4:e4b | 0.64 | 0.65 | +0.01 [-0.08, 0.10] |
| gemma3:4b | 0.68 | 0.68 | +0.00 [0.00, 0.00] |
| llama3.2:3b | 0.60 | 0.60 | +0.00 [-0.09, 0.09] |
| qwen2.5:3b-instruct-q8_0 | 0.30 | 0.35 | +0.05 [-0.04, 0.14] |

## Validação maior (CC, 300 obras com palavra-chave, 15 docentes fora do ajuste e da validação)

Cinco modelos Gemini (três lite, dois flash); quase todas as obras só têm título.

| modelo | padrão [IC] | única [IC] | própria [IC] | única − padrão [IC] | própria − padrão [IC] | própria − única [IC] |
|---|---|---|---|---|---|---|
| 2.5-flash-lite | 0.51 [0.46, 0.57] | 0.54 [0.48, 0.60] | 0.54 [0.48, 0.60] | +0.03 [-0.01, 0.06] | +0.03 [-0.01, 0.06] | — |
| 3.1-flash-lite | 0.35 [0.30, 0.41] | 0.44 [0.39, 0.50] | 0.55 [0.49, 0.60] | +0.09 [0.05, 0.14] | +0.20 [0.14, 0.25] | +0.10 [0.06, 0.15] |
| 3.5-flash-lite | 0.33 [0.28, 0.39] | 0.39 [0.34, 0.45] | 0.45 [0.40, 0.51] | +0.06 [0.01, 0.10] | +0.12 [0.07, 0.17] | +0.06 [0.01, 0.11] |
| 2.5-flash | 0.51 [0.45, 0.56] | 0.55 [0.49, 0.61] | 0.53 [0.47, 0.58] | +0.04 [0.02, 0.07] | +0.02 [-0.01, 0.05] | -0.02 [-0.05, 0.01] |
| 3.5-flash | 0.49 [0.44, 0.55] | 0.51 [0.46, 0.57] | 0.50 [0.44, 0.56] | +0.02 [-0.02, 0.06] | +0.01 [-0.02, 0.04] | -0.01 [-0.04, 0.02] |

Calibrado de cada modelo − calibrado da produção (2.5-flash-lite):
- 3.1-flash-lite: +0.01 [-0.03, 0.04]
- 3.5-flash-lite: -0.09 [-0.13, -0.05]
- 2.5-flash: -0.01 [-0.05, 0.02]
- 3.5-flash: -0.04 [-0.07, -0.01]

## Busca de ponta a ponta (34 perguntas; concordância com a busca sobre a KB de produção)

| KB | intenção [IC] | conceitos ancorados [IC] | 3 primeiros [IC] | dif. para o controle: conceitos [IC] | dif. para o controle: 3 primeiros [IC] |
|---|---|---|---|---|---|
| production x production (search noise) | 0.94 [0.85, 1.00] | 0.91 [0.84, 0.97] | 0.90 [0.79, 0.97] | — | — |
| control: 2.5-flash-lite, default | 0.97 [0.91, 1.00] | 0.70 [0.62, 0.78] | 0.80 [0.68, 0.91] | — | — |
| 2.5-flash-lite, top3 | 1.00 [1.00, 1.00] | 0.80 [0.73, 0.87] | 0.86 [0.76, 0.94] | +0.10 [0.04, 0.18] | +0.06 [-0.01, 0.14] |
| 3.1-flash-lite, central, no list | 0.94 [0.85, 1.00] | 0.75 [0.66, 0.84] | 0.76 [0.64, 0.86] | +0.05 [-0.04, 0.12] | -0.04 [-0.13, 0.04] |
| gemma4:e4b local, default + short ids | 0.94 [0.85, 1.00] | 0.77 [0.68, 0.85] | 0.79 [0.67, 0.90] | +0.07 [0.01, 0.13] | -0.01 [-0.07, 0.05] |

## BNDES, Semantic Onboarding (F1 por item; 10 contratos de validação)

| modelo | padrão → calibrada | F1 padrão [IC] | F1 calibrada [IC] | ganho [IC] |
|---|---|---|---|---|
| gemini-25-flash-lite | default → chunk12k+temp02 | 0.12 [0.08, 0.19] | 0.19 [0.13, 0.26] | +0.06 [-0.02, 0.15] (8/10 contratos) |
| gemini-25-flash | default → chunk12k+temp02 | 0.13 [0.08, 0.21] | 0.30 [0.21, 0.40] | +0.18 [0.10, 0.24] (9/10 contratos) |
| gemini-31-flash-lite | default → default | 0.33 [0.26, 0.39] | 0.33 [0.26, 0.39] | — |
| gemini-35-flash-lite | default → chunk12k+temp02 | 0.25 [0.20, 0.30] | 0.37 [0.30, 0.45] | +0.12 [0.02, 0.24] (7/10 contratos) |
| gemini-35-flash | default → chunk12k | 0.21 [0.14, 0.30] | 0.30 [0.24, 0.38] | +0.10 [0.05, 0.15] (9/10 contratos) |
| gemini-36-flash | default → chunk12k | 0.23 [0.15, 0.34] | 0.31 [0.24, 0.38] | +0.08 [0.02, 0.13] (7/10 contratos) |
| gemma-4-31b-it | base → base | 0.17 [0.12, 0.25] | 0.17 [0.12, 0.25] | — |
| gemma-4-26b-a4b-it | base → base | 0.12 [0.07, 0.17] | 0.12 [0.07, 0.17] | — |
| gemma4-e4b | base → think | 0.10 [0.06, 0.15] | 0.13 [0.08, 0.21] | +0.03 [0.00, 0.07] (7/10 contratos) |
| qwen25-3b-instruct-q8_0 | base → indep | 0.08 [0.05, 0.12] | 0.10 [0.05, 0.14] | +0.01 [-0.03, 0.05] (6/10 contratos) |

3.5-flash-lite calibrado − 3.5-flash calibrado: +0.07 [0.03, 0.11].

3.5-flash-lite calibrado − 2.5-flash-lite padrão (linha de base): +0.25 [0.20, 0.31].

gemma4:e4b local calibrado − 2.5-flash-lite padrão (linha de base): +0.00 [-0.02, 0.03].

