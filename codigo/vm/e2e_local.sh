#!/bin/bash
# Fim a fim com o melhor modelo LOCAL (gemma4:e4b, sem raciocínio, ids curtos): KB de CC
# inteira na GPU da radha-pc (só GPU; 16k: o maior prompt de CC tem ~10k tokens) e bateria
# de busca sobre ela. Espera a escala final: os crescidos de uma KB não podem estar no grafo
# durante a bateria de outra.
until grep -q "== FIM" /home/cloud-di/escala_final2.log 2>/dev/null; do sleep 60; done
E="docker exec -e OLLAMA_EXPERIMENTO_URL=http://172.22.0.1:11435 -e OLLAMA_NUM_CTX=16384 quempuc-app-1 python scripts/experimentos"
echo "== passo 11 local: KB gemma4:e4b (CC inteira)"
$E/kb_variante.py --modelo gemma4:e4b --prompt padrao+idcurto+pensar:minimal --vocab emb30 --saida /tmp/kb_gemma4e4b.pl
echo "== passo 11 local: bateria na KB gemma4:e4b"
docker exec quempuc-app-1 python scripts/experimentos/busca_por_etapa.py --plano ref --kb /tmp/kb_gemma4e4b.pl --saida /tmp/e2e_gemma4e4b.json; docker exec quempuc-app-1 cp /tmp/e2e_gemma4e4b.json /tmp/kb_gemma4e4b.pl.json /app/scripts/experimentos/dados_artigo/
ETQ=$(docker exec quempuc-app-1 python -c "import json; print(json.load(open('/tmp/kb_gemma4e4b.pl.json'))['etiqueta_crescimento'])")
docker exec quempuc-app-1 python scripts/experimentos/kb_variante.py --apagar "$ETQ"
docker exec quempuc-app-1 python scripts/experimentos/comparar_buscas.py /tmp/e2e_prod.json /tmp/e2e_25lite_padrao.json /tmp/e2e_25lite_top3.json /tmp/e2e_31lite_central_nenhum.json /tmp/e2e_gemma4e4b.json
echo "== FIM"
