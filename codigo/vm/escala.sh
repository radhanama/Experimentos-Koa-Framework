#!/bin/bash
# Escala com as configurações VALIDADAS (passo 17): Psicologia (18), votação (15), tese em
# pedaços (F5) e fim a fim (11). Uma carga de API por vez; base limpa, crescidos isolados.
#   2.5-flash-lite  top3 / emb30        (validado)
#   3.1-flash-lite  central / nenhum    (validado)
#   3.5-flash-lite  padrao / emb30      (inconclusivo → inércia; central/nenhum junto)
#   3.5-flash       padrao / emb30      (t0 não validado)
X="docker exec quempuc-app-1 python scripts/experimentos/cenarios.py"
E="docker exec quempuc-app-1 python scripts/experimentos"

echo "== passo 18: Psicologia (5 × 40)"
$X --area Psicologia --amostra 5 --max-obras 40 --celulas "gemini-2.5-flash-lite;emb30;resumo:1200;padrao,gemini-2.5-flash-lite;emb30;resumo:1200;top3,gemini-3.1-flash-lite;emb30;resumo:1200;padrao,gemini-3.1-flash-lite;nenhum;resumo:1200;central,gemini-3.5-flash-lite;emb30;resumo:1200;padrao,gemini-3.5-flash-lite;nenhum;resumo:1200;central,gemini-3.5-flash;emb30;resumo:1200;padrao" --saida /tmp/cen_psicologia.json --retomar

echo "== passo 15: votação (Q3; r1 está na afinação)"
$X --amostra 3 --max-obras 40 --celulas "gemini-3.1-flash-lite;nenhum;resumo:1200;central;r2,gemini-3.1-flash-lite;nenhum;resumo:1200;central;r3,gemini-3.5-flash-lite;nenhum;resumo:1200;central;r2,gemini-3.5-flash-lite;nenhum;resumo:1200;central;r3,gemini-2.5-flash-lite;emb30;resumo:1200;top3;r2,gemini-2.5-flash-lite;emb30;resumo:1200;top3;r3" --saida /tmp/cen_votacao.json --retomar

D="--documento /app/scripts/experimentos/docs_longos/antony.txt --titulo-doc 'Constructing and Exploring Knowledge for Decision Support' --professor-doc 'Sérgio Lifschitz' --pedaco 16000"
C="'gemini-2.5-flash-lite;emb30;resumo:integral;top3,gemini-3.1-flash-lite;nenhum;resumo:integral;central,gemini-3.5-flash-lite;emb30;resumo:integral;padrao,gemini-3.5-flash;emb30;resumo:integral;padrao'"
for L in 1 8; do
  echo "== F5: tese em pedaços de 16k, lote $L"
  eval $X $D --lote $L --celulas $C --saida /tmp/cen_tese_pedacos_l$L.json --retomar
done

echo "== passo 11: bateria na KB de produção (ref × ref = ruído)"
$E/busca_por_etapa.py --plano ref,ref --saida /tmp/e2e_prod.json
for cfg in "gemini-2.5-flash-lite padrao emb30 25lite_padrao" "gemini-2.5-flash-lite top3 emb30 25lite_top3" "gemini-3.1-flash-lite central nenhum 31lite_central_nenhum"; do
  set -- $cfg
  echo "== passo 11: KB $4 (CC inteira)"
  $E/kb_variante.py --modelo $1 --prompt $2 --vocab $3 --saida /tmp/kb_$4.pl
  echo "== passo 11: bateria na KB $4"
  $E/busca_por_etapa.py --plano ref --kb /tmp/kb_$4.pl --saida /tmp/e2e_$4.json
  ETQ=$(docker exec quempuc-app-1 python -c "import json; print(json.load(open('/tmp/kb_$4.pl.json'))['etiqueta_crescimento'])")
  $E/kb_variante.py --apagar "$ETQ"
done
$E/comparar_buscas.py /tmp/e2e_prod.json /tmp/e2e_25lite_padrao.json /tmp/e2e_25lite_top3.json /tmp/e2e_31lite_central_nenhum.json
echo "== FIM"
