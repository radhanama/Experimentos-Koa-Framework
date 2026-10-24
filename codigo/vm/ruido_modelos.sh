#!/bin/bash
# Piso de ruído POR MODELO (o de 0,68 é só do 2.5-flash-lite): o padrão r2, r3 nas mesmas
# condições da afinação v1 (r1 está lá). Decide se a diferença do Q3 é deriva ou ruído do
# próprio modelo, e serve à votação (passo 15). Espera a afinação acabar.
until grep -q "== FIM" /home/cloud-di/afinar.log; do sleep 60; done
X="docker exec quempuc-app-1 python scripts/experimentos/cenarios.py"
echo "== ruído por modelo (amostra Q3)"
$X --amostra 3 --max-obras 40 --celulas "gemini-3.1-flash-lite;emb30;resumo:1200;padrao;r2,gemini-3.1-flash-lite;emb30;resumo:1200;padrao;r3,gemini-3.5-flash-lite;emb30;resumo:1200;padrao;r2,gemini-3.5-flash-lite;emb30;resumo:1200;padrao;r3,gemini-3.5-flash;emb30;resumo:1200;padrao;r2,gemini-3.5-flash;emb30;resumo:1200;padrao;r3" --saida /tmp/cen_ruido_modelos.json --retomar
echo "== FIM"
