#!/bin/bash
# Passo 17, etapa 3 — VALIDAR em amostra independente (Q4: 4 professores × 40 obras com
# resumo, outros professores) o vencedor de cada modelo e o 2º colocado, contra o padrão.
# Escolha da afinação em escolha_afinacao.json. Espera o ruído por modelo acabar.
until grep -q "== FIM" /home/cloud-di/ruido_modelos.log; do sleep 60; done
X="docker exec quempuc-app-1 python scripts/experimentos/cenarios.py"
echo "== validar vencedores (amostra Q4)"
$X --amostra 4 --max-obras 40 --so-com-resumo --celulas "gemini-2.5-flash-lite;emb30;resumo:1200;padrao,gemini-2.5-flash-lite;emb30;resumo:1200;top3,gemini-2.5-flash-lite;emb30;resumo:1200;padrao+completar,gemini-3.1-flash-lite;emb30;resumo:1200;padrao,gemini-3.1-flash-lite;nenhum;resumo:1200;central,gemini-3.1-flash-lite;nenhum;resumo:1200;literal,gemini-3.5-flash-lite;emb30;resumo:1200;padrao,gemini-3.5-flash-lite;nenhum;resumo:1200;literal,gemini-3.5-flash-lite;nenhum;resumo:1200;central,gemini-3.5-flash;emb30;resumo:1200;padrao,gemini-3.5-flash;emb30;resumo:1200;padrao+t0,gemini-3.5-flash;emb30;resumo:1200;padrao+pensar:low" --saida /tmp/cen_validar.json --retomar
echo "== FIM"
