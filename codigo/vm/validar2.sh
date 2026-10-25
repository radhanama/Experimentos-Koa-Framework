#!/bin/bash
# Matriz, fase B para os 3 modelos que entraram depois (2.5-flash, Gemma 4 26b e 31b):
# validação na Q4 (vencedor, 2º e padrão) e Psicologia (padrão × vencedor), como os outros.
# Espera a afinação de formato da API (uma carga por vez).
until grep -q "== FIM" /home/cloud-di/formato_api.log 2>/dev/null; do sleep 60; done
X="docker exec quempuc-app-1 python scripts/experimentos/cenarios.py"
echo "== validar novos (amostra Q4)"
$X --amostra 4 --max-obras 40 --so-com-resumo --celulas "gemini-2.5-flash;emb30;resumo:1200;padrao,gemini-2.5-flash;emb30;resumo:1200;central,gemini-2.5-flash;emb30;resumo:1200;literal,gemma-4-26b-a4b-it;emb30;resumo:1200;padrao+pensar:minimal,gemma-4-26b-a4b-it;nenhum;resumo:1200;central+pensar:minimal,gemma-4-26b-a4b-it;emb30;resumo:1200;central+pensar:minimal,gemma-4-31b-it;emb30;resumo:1200;padrao,gemma-4-31b-it;emb30;resumo:1200;padrao+pensar:minimal,gemma-4-31b-it;emb30;resumo:1200;central+pensar:minimal" --saida /tmp/cen_validar.json --retomar
echo "== Psicologia novos"
$X --area Psicologia --amostra 5 --max-obras 40 --celulas "gemini-2.5-flash;emb30;resumo:1200;padrao,gemini-2.5-flash;emb30;resumo:1200;central,gemma-4-26b-a4b-it;emb30;resumo:1200;padrao+pensar:minimal,gemma-4-26b-a4b-it;nenhum;resumo:1200;central+pensar:minimal,gemma-4-31b-it;emb30;resumo:1200;padrao,gemma-4-31b-it;emb30;resumo:1200;padrao+pensar:minimal" --saida /tmp/cen_psicologia.json --retomar
echo "== FIM"
