#!/bin/bash
# F5 — tese em pedaços de 16k (cada pedaço uma «obra»); depois da rodada 3.
until grep -q "== FIM" /home/cloud-di/rodada3.log; do sleep 60; done
X="docker exec quempuc-app-1 python scripts/experimentos/cenarios.py --documento /app/scripts/experimentos/docs_longos/antony.txt --titulo-doc 'Constructing and Exploring Knowledge for Decision Support' --professor-doc 'Sérgio Lifschitz' --pedaco 16000"
echo "== F5 pedaços lote 1"; eval $X --lote 1 --celulas "'gemini-2.5-flash-lite;emb30;resumo:integral;padrao,gemini-3.5-flash-lite;emb30;resumo:integral;padrao,gemini-3.5-flash;emb30;resumo:integral;padrao'" --saida /tmp/cen_tese_pedacos_l1.json --retomar
echo "== F5 pedaços lote 8"; eval $X --lote 8 --celulas "'gemini-2.5-flash-lite;emb30;resumo:integral;padrao,gemini-3.5-flash-lite;emb30;resumo:integral;padrao,gemini-3.5-flash;emb30;resumo:integral;padrao'" --saida /tmp/cen_tese_pedacos_l8.json --retomar
echo "== FIM"
