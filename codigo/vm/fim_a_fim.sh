#!/bin/bash
# Passo 11 — espera os cenários acabarem; uma carga pesada de API por vez.
until grep -q "== FIM" /home/cloud-di/cenarios.log; do sleep 60; done
E="docker exec quempuc-app-1 python scripts/experimentos"
echo "== KB 2.5-flash-lite/padrao (controle)"; $E/kb_variante.py --modelo gemini-2.5-flash-lite --prompt padrao --saida /tmp/kb_25lite_padrao.pl
echo "== KB 3.5-flash-lite/central"; $E/kb_variante.py --modelo gemini-3.5-flash-lite --prompt central --saida /tmp/kb_35lite_central.pl
echo "== KB 3.1-flash-lite/central"; $E/kb_variante.py --modelo gemini-3.1-flash-lite --prompt central --saida /tmp/kb_31lite_central.pl
echo "== busca KB produção"; $E/busca_por_etapa.py --plano ref,ref --saida /tmp/e2e_prod.json
for k in 25lite_padrao 35lite_central 31lite_central; do
  echo "== busca KB $k"; $E/busca_por_etapa.py --plano ref --kb /tmp/kb_$k.pl --saida /tmp/e2e_$k.json
done
$E/comparar_buscas.py /tmp/e2e_prod.json /tmp/e2e_25lite_padrao.json /tmp/e2e_35lite_central.json /tmp/e2e_31lite_central.json
echo "== FIM"
