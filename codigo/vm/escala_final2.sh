#!/bin/bash
# Resto do passo 11, depois de dois restarts do contêiner às 09h43 (não feitos pelo
# experimento) terem matado as KBs do top3 e do 3.1-flash-lite. Cada resultado é copiado
# na hora para a pasta montada (dados_artigo), que sobrevive a restart/recriação.
E="docker exec quempuc-app-1 python scripts/experimentos"
G=/app/scripts/experimentos/dados_artigo
for cfg in "gemini-2.5-flash-lite top3 emb30 25lite_top3" "gemini-3.1-flash-lite central nenhum 31lite_central_nenhum"; do
  set -- $cfg
  echo "== passo 11: KB $4 (CC inteira)"
  $E/kb_variante.py --modelo $1 --prompt $2 --vocab $3 --saida /tmp/kb_$4.pl
  docker exec quempuc-app-1 cp /tmp/kb_$4.pl.json $G/e2e_kb_$4.json
  echo "== passo 11: bateria na KB $4"
  $E/busca_por_etapa.py --plano ref --kb /tmp/kb_$4.pl --saida /tmp/e2e_$4.json
  docker exec quempuc-app-1 cp /tmp/e2e_$4.json $G/
  ETQ=$(docker exec quempuc-app-1 python -c "import json; print(json.load(open('/tmp/kb_$4.pl.json'))['etiqueta_crescimento'])")
  $E/kb_variante.py --apagar "$ETQ"
done
docker exec quempuc-app-1 cp /tmp/e2e_prod.json /tmp/e2e_25lite_padrao.json $G/
$E/comparar_buscas.py /tmp/e2e_prod.json /tmp/e2e_25lite_padrao.json /tmp/e2e_25lite_top3.json /tmp/e2e_31lite_central_nenhum.json
echo "== FIM"
