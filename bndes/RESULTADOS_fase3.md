# Caso BNDES — fase 3: ajuste iterativo do prompt por modelo (30–31/10/2026)

_Exploratória, pós-fase 2. Pergunta: ajustar o prompt do nb3 com base nos erros de cada modelo melhora a
extração? Métrica primária v2 (F1 de itens por contrato, média macro), a mesma da fase 2. Placar completo:
`resultados/fase3/placar_fase3.txt` (`placar.sh`)._

## 1. Desenho

- **Contratos:** `dev3` = os 3 primeiros do conjunto de ajuste (023_2024 Soluti, 028_2022 Telsinc,
  050_2021 IBM Connect Direct); `dev1` = o primeiro, para os modelos locais pequenos. A validação não foi usada.
- **Ponto de partida:** a configuração vencedora de cada modelo na fase 2. A comparação usa a mesma
  configuração sem guia, sobre os mesmos contratos: a rodada da fase 2 restrita a dev3, mais réplicas novas
  (r1–r3) onde houve.
- **Intervenções** (modificadores `guide=vN` e `cont=source`, em `prompt_guides.py`). Uma versão nunca é
  editada depois de usada.
  - **v1**: percorrer cláusula a cláusula, usar o tipo de fato mais específico, copiar literalmente, listas
    com " ; ".
  - **v2**: seguir o nível de detalhe do exemplo, no máximo um fato por tipo e cláusula.
  - **v3**: mínima (só cópia literal e não copiar o exemplo).
  - **v4 / v5**: v1 / v2 com a regra de lista corrigida (ver §3).
  - **contsrc**: a continuação (2ª parte) reenvia o contrato e a TBox, que a continuação do notebook não leva.
- **Ciclo:** rodar → diagnosticar os erros (`diag.py`: recall e precisão por tipo de fato, amostras de faltas e
  de falsos positivos) → nova versão da guia → rodar de novo.

## 2. Resultado

| modelo (config da fase 2) | sem guia em dev3 (réplicas) | melhor com guia (réplicas) | leitura |
|---|---|---|---|
| gemini-3.1-flash-lite (default) | 0,27 / 0,29 / 0,32 → **0,29** | g1+contsrc 0,35 / 0,30 → 0,33; g4+contsrc 0,39 / 0,23 / 0,29 → 0,30 | dentro do ruído |
| gemini-2.5-flash-lite (chunk12k+temp02) | 0,28 / 0,31 / 0,28 → **0,29** | g2 0,33 / 0,28 → 0,31 | dentro do ruído |
| gemini-3.5-flash-lite (chunk12k+temp02) | 0,32 / 0,34 / 0,38 → **0,35** | g4+contsrc 0,38 (1); g2 0,37 / 0,34 → 0,36 | dentro do ruído |
| gemini-2.5-flash (chunk12k+temp02) | **0,34** | g3 0,27 | piora |
| gemini-3.5-flash (chunk12k) | **0,31** | g3 0,33; g4 0,29 | empate |
| gemini-3.6-flash (chunk12k) | **0,34** | g3 0,31; g4 0,28 | piora |
| gemma-4-26b (base) | **0,19** | g2 / g4 0,14 | piora |
| gemma-4-31b (base) | 0,14 / 0,19 / 0,16 → **0,16** | g4 0,16; g1 0,02* / g2 0,06* | dentro do ruído (g4); g1/g2 incompletos* |
| gemma4:e4b local (think) | **0,17** | g1 / g2 0,13 | piora |
| qwen2.5:3b local (indep) | **0,18** | g2 0,16 | piora |
| llama3.2:3b / gemma3:4b / qwen2.5:0.5b (dev1) | 0,12 / 0,00 / 0,00 | 0,08 / 0,00 / 0,00 | formato inválido, a guia não muda |

\* gemma-4-31b: g4 completou os 3 contratos depois de reexecuções; g1 e g2 ficaram com 1 de 3 contratos após 6
tentativas (30/10, HTTP 500/503 da API gratuita; os faltantes contam como 0) e não entram na leitura.

**Ruído.** A mesma configuração varia até 0,16 entre réplicas em 3 contratos (3.1-flash-lite g4+contsrc:
0,39 → 0,23). Nenhuma diferença entre guia e sem guia passa disso.

## 3. O que os diagnósticos mostraram

1. **Defeito da própria guia (v1/v2).** "Juntar itens com ' ; '" contradiz o exemplo e a referência, que
   escrevem listas Prolog (`['a', 'b']`). Os modelos que obedeceram (3.5-flash, 3.6-flash, 3.1-flash-lite,
   Gemma 4) juntaram cada lista numa única string e perderam todos os itens dela: 3.5/3.6-flash caíram para 0,19
   com a v1. A v4/v5 corrige isso (zero " ; " nas saídas), mas não traz ganho além do ruído.
2. **A guia mexe sobretudo na quantidade de itens.** Os modelos lite extraem pouco, e a guia ajuda um pouco a
   cobertura deles. Os flash e os Gemma já extraem demais (100–340 itens em dev3), e a guia aumenta isso:
   a cobertura sobe, mas a precisão cai mais.
3. **A referência é esparsa.** Cerca de 50 fatos por contrato, mas só 6–22 itens específicos (fora do
   boilerplate). Cerca de 60% dos itens "específicos" dos modelos são paráfrases de boilerplate e contam como
   falso positivo. As saídas continuam 93–100% ancoradas no texto do contrato. Parte do teto é da métrica
   contra essa referência, não do modelo.
4. **Continuação com o contrato (contsrc)** elimina os fatos inventados na 2ª parte, mas o efeito no F1 fica
   dentro do ruído.
5. **Modelos locais pequenos:** o gargalo é o formato (Prolog inválido, laços de repetição), que nenhuma guia
   de conteúdo corrige.

## 4. Conclusão

O ajuste iterativo do prompt, guiado pelos erros, não melhorou nenhum modelo além do ruído nesta referência.
Para os modelos mais fortes ou maiores, ele piorou o resultado, porque os fez extrair mais itens. Os ajustes
de configuração da fase 2 (tamanho do pedaço, temperatura, itens independentes) seguem como a calibração
que vale; a fase 3 não muda a seleção nem a validação.
