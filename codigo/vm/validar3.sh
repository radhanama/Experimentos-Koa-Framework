#!/bin/bash
# Vencedores que mudaram com a afinação de FORMATO (3.5-flash e 2.5-flash: lote5; Gemma 26b:
# separado+idcurto+lote5; 2.5-flash-lite: as 3 correções empataram com top3): validação na
# Q4 e Psicologia. As células já feitas (padrão etc.) são reaproveitadas por --retomar.
until grep -q "== FIM" /home/cloud-di/validar2.log 2>/dev/null; do sleep 60; done
X="docker exec quempuc-app-1 python scripts/experimentos/cenarios.py"
echo "== validar formato (amostra Q4)"
$X --amostra 4 --max-obras 40 --so-com-resumo --celulas "gemini-3.5-flash;emb30;resumo:1200;padrao+lote5,gemini-2.5-flash;emb30;resumo:1200;padrao+lote5,gemma-4-26b-a4b-it;emb30;resumo:1200;separado+idcurto+lote5+pensar:minimal,gemini-2.5-flash-lite;emb30;resumo:1200;separado+idcurto+lote5,gemini-2.5-flash-lite;emb30;resumo:1200;top3,gemini-3.1-flash-lite;nenhum;resumo:1200;central,gemini-3.5-flash-lite;nenhum;resumo:1200;literal" --saida /tmp/cen_validar.json --retomar
echo "== Psicologia formato"
$X --area Psicologia --amostra 5 --max-obras 40 --celulas "gemini-3.5-flash;emb30;resumo:1200;padrao+lote5,gemini-2.5-flash;emb30;resumo:1200;padrao+lote5,gemma-4-26b-a4b-it;emb30;resumo:1200;separado+idcurto+lote5+pensar:minimal,gemini-2.5-flash-lite;emb30;resumo:1200;separado+idcurto+lote5,gemini-2.5-flash-lite;emb30;resumo:1200;top3,gemini-3.1-flash-lite;nenhum;resumo:1200;central,gemini-3.5-flash-lite;nenhum;resumo:1200;literal" --saida /tmp/cen_psicologia.json --retomar
echo "== FIM"
