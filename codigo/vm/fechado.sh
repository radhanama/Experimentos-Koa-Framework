#!/bin/bash
# Hipótese da revisão (24/10, 19h): modelos menores vão melhor se só precisam ESCOLHER
# termos fixos da ontologia, sem inventar? O «fechado» com emb30 (~20 candidatos) não
# separa «não sabe usar termo fixo» de «o termo certo não estava na lista». Teste justo:
# fechado com 100 e 300 candidatos (CC, ontologia rica) + fechado/aberto na Psicologia.
# Espera a matriz A (uma carga de API por vez).
until grep -q "== FIM" /home/cloud-di/matriz_a.log; do sleep 60; done
X="docker exec quempuc-app-1 python scripts/experimentos/cenarios.py"
echo "== fechado com lista maior (CC, amostra Q3)"
$X --amostra 3 --max-obras 40 --celulas "gemini-2.5-flash-lite;emb100;resumo:1200;fechado,gemini-2.5-flash-lite;emb300;resumo:1200;fechado,gemini-3.1-flash-lite;emb100;resumo:1200;fechado,gemini-3.1-flash-lite;emb300;resumo:1200;fechado,gemini-3.5-flash-lite;emb100;resumo:1200;fechado,gemini-3.5-flash-lite;emb300;resumo:1200;fechado,gemini-3.5-flash;emb100;resumo:1200;fechado,gemini-3.5-flash;emb300;resumo:1200;fechado" --saida /tmp/cen_afinar.json --retomar
echo "== fechado/aberto na Psicologia"
$X --area Psicologia --amostra 5 --max-obras 40 --celulas "gemini-2.5-flash-lite;emb30;resumo:1200;fechado,gemini-2.5-flash-lite;emb30;resumo:1200;aberto,gemini-3.1-flash-lite;emb30;resumo:1200;fechado,gemini-3.1-flash-lite;emb30;resumo:1200;aberto,gemini-3.5-flash-lite;emb30;resumo:1200;fechado,gemini-3.5-flash-lite;emb30;resumo:1200;aberto,gemini-3.5-flash;emb30;resumo:1200;fechado,gemini-3.5-flash;emb30;resumo:1200;aberto" --saida /tmp/cen_psicologia.json --retomar
echo "== FIM"
