# Perfil de comportamento → instrução por modelo

**Tese.** Cada modelo tem um desvio próprio na mesma tarefa: uns falam demais, outros
de menos, uns copiam a lista que recebem, outros somem com texto longo. Um prompt único
otimiza para um modelo e prejudica outro. Para tirar de cada modelo o que queremos, a
instrução tem de **compensar o desvio daquele modelo**. Isso vale para a quantidade, mas
também para o apego à lista, a literalidade, o comportamento com texto longo e o formato
da saída.

Os números abaixo vêm de `dados/` (tabelas no `ANEXOS.md`, Anexo D) e das seções citadas
de `notas/artigo-modelos.md`.

## Eixos de comportamento medidos

| eixo | como se mede | onde |
|---|---|---|
| **Quantidade** | conceitos por obra; obras devolvidas vazias | Q4, Q6, Anexo D |
| **Acerto do essencial** | obra com ≥1 conceito do núcleo dos modelos fortes | Q6 |
| **Precisão × recall contra o autor** | palavras-chave do próprio autor no Lattes | passo 10 |
| **Apego à lista** | % de conceitos controlados × precisão quando a ontologia vai inteira | Q3, passo 8/F2 |
| **Carga por chamada** | cobertura com 25 → 300 obras por chamada; posição no lote | Q2/Q4, passo 9 |
| **Texto longo** | conceitos e cobertura de 1k a 643k caracteres | passo 8/F3–F4 |
| **Erro de sentido** | leitura dos conceitos de um documento conhecido | passo 8/F4 |
| **Custo oculto** | tokens de raciocínio ÷ tokens de saída | passo 8/F4, passo 16 |

## Perfil de cada modelo e o que a instrução precisa fazer

| modelo | desvio observado | o que a instrução precisa compensar |
|---|---|---|
| **2.5-flash-lite** (produção) | Fala muito: ~4 conceitos por obra, 15–31 num documento longo. Copia a lista quando recebe a ontologia inteira: +76% de conceitos controlados, mas a precisão contra o autor cai de ~0,45 para 0,27. Fez um erro de sentido (confundiu ajuste de banco de dados com fine-tuning). Aguenta 300 obras por chamada. | **Conter e ancorar.** Lista curta de candidatos (`emb30`), nunca a ontologia inteira. Teto de conceitos por obra em documentos longos. Pedir o termo do próprio texto em vez do rótulo da lista. O prompt «central» corta 12% dos controlados: para ele, o padrão é melhor. |
| **2.5-flash** | O mais rico: ~5,6 conceitos por obra. Mesmo apego à lista que o 2.5-lite. | Igual ao 2.5-flash-lite. O excesso aqui vira ruído mais do que acerto (precisão 0,47). |
| **3.5-flash** | Fala pouco e acerta o essencial: ~3 conceitos por obra, núcleo em 99% das obras. Devolve as mesmas 5 ideias centrais da tese do trecho de 4k ao texto inteiro. Aguenta o vocabulário inteiro (cobertura 0,96). Gasta ~14× a saída em raciocínio, cobrado como saída. | **Liberar e limitar o raciocínio.** Não precisa de lista nem de «extraia o central»: o «central» não muda nada nele. O desvio é de custo, não de qualidade. |
| **3.5-flash-lite** | Lê «extraia POUCO» ao pé da letra: 9% de obras vazias e núcleo em 65%. Em compensação, tem a maior precisão de todos (0,53–0,69). Com mais de ~25 obras por chamada perde metade (cobertura 0,48 com 300). Devolve lista vazia a partir de ~65k tokens. Com a lista curta (`emb30`), fica pior do que sem lista. | **Puxar e aliviar.** Instrução «central»: o primeiro item é o tema principal e toda obra tem um (núcleo 0,65 → 0,86). Sem lista de candidatos (`nenhum`), mapeando depois. Lotes pequenos. Documento longo em pedaços. |
| **3.1-flash-lite** | O mais econômico em palavras: 10% de obras vazias, núcleo em 45%, precisão baixa (0,34). | **Puxar.** «Central» ajuda (núcleo 0,45 → 0,73), mas não chega aos outros: para extração, só com cascata ou votação (passos 12 e 15). |

## O que isso muda no método

1. **Prompt por modelo, não prompt único.** O mesmo «central» que leva o 3.5-flash-lite de
   0,65 a 0,86 no núcleo tira 12% dos conceitos controlados do 2.5-flash-lite (Q6).
2. **A instrução corrige o desvio, não só o tamanho.** Também conta onde ancorar (lista
   curta, lista nenhuma, termo do texto), quanto mandar por chamada, como picotar documento
   longo e quanto raciocínio deixar.
3. **Calibração barata.** Uma rodada pequena (≈130 obras, poucos centavos de dólar) mede
   o perfil de um modelo novo nos eixos acima e escolhe a variante. É o passo 17
   (`dados/cen_prompts.json`), com o resultado a registrar aqui.

## Prompt recomendado por modelo

_A preencher com o passo 17: 4 variantes × 4 modelos, mesma amostra, medidos pelo núcleo e
pelo gabarito dos autores._

| modelo | variante | vocab | obras por chamada | texto longo |
|---|---|---|---|---|
| 2.5-flash-lite | padrão (provisório) | emb30 | até 300 | — |
| 3.5-flash | padrão (provisório) | emb30 ou inteiro | ≤ 100 | inteiro serve |
| 3.5-flash-lite | central (provisório) | nenhum | ≤ 25 | em pedaços (F5) |
| 3.1-flash-lite | central (provisório) | nenhum | ≤ 25 | em pedaços (F5) |
