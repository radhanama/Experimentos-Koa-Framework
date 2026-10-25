#!/bin/bash
# Gemma via API leva ~55 min por célula (26b; 85k tokens de raciocínio); com
# thinkingLevel=minimal, 28–30 s em 6 obras (4–7× mais rápido, mesma saída no teste). A fase A completa
# levaria ~17 h. Corte: Gemma nas 6 configurações que mais discriminaram (as mesmas dos
# locais) e menos repetições. Espera a célula em curso (26b/central) terminar, encerra a
# fila longa e segue com a curta. Grava «== FIM» no matriz_a.log para o fechado.sh seguir.
ok() { docker exec quempuc-app-1 python -c "import json,sys; d=json.load(open('/tmp/cen_afinar.json'))['celulas']; sys.exit(0 if any(c['modelo']=='gemma-4-26b-a4b-it' and c['prompt']=='central' and c['vocab']=='emb30' for c in d) else 1)"; }
until ok; do sleep 60; done
pkill -f "[m]atriz_a.sh"
docker exec quempuc-app-1 python -c "
import os,signal
for p in os.listdir('/proc'):
    if p.isdigit() and int(p)!=os.getpid():
        try: c=open('/proc/%s/cmdline'%p,'rb').read()
        except Exception: continue
        if b'cenarios.py' in c and b'gemma-4-31b-it;emb30;resumo:1200;conter' in c: os.kill(int(p),signal.SIGTERM)
"
sleep 5
X="docker exec quempuc-app-1 python scripts/experimentos/cenarios.py"
echo "== matriz A2: Gemma, raciocínio mínimo nas 6 configurações + padrão normal (amostra Q3)"
$X --amostra 3 --max-obras 40 --celulas "gemma-4-26b-a4b-it;emb30;resumo:1200;padrao,gemma-4-26b-a4b-it;emb30;resumo:1200;padrao+pensar:minimal,gemma-4-26b-a4b-it;emb30;resumo:1200;central+pensar:minimal,gemma-4-26b-a4b-it;emb30;resumo:1200;top3+pensar:minimal,gemma-4-26b-a4b-it;emb30;resumo:1200;literal+pensar:minimal,gemma-4-26b-a4b-it;nenhum;resumo:1200;central+pensar:minimal,gemma-4-26b-a4b-it;nenhum;resumo:1200;literal+pensar:minimal,gemma-4-31b-it;emb30;resumo:1200;padrao,gemma-4-31b-it;emb30;resumo:1200;padrao+pensar:minimal,gemma-4-31b-it;emb30;resumo:1200;central+pensar:minimal,gemma-4-31b-it;emb30;resumo:1200;top3+pensar:minimal,gemma-4-31b-it;emb30;resumo:1200;literal+pensar:minimal,gemma-4-31b-it;nenhum;resumo:1200;central+pensar:minimal,gemma-4-31b-it;nenhum;resumo:1200;literal+pensar:minimal" --saida /tmp/cen_afinar.json --retomar
echo "== matriz A2: ruído"
$X --amostra 3 --max-obras 40 --celulas "gemini-2.5-flash-lite;emb30;resumo:1200;padrao;r2,gemini-2.5-flash-lite;emb30;resumo:1200;padrao;r3,gemini-2.5-flash;emb30;resumo:1200;padrao;r2,gemini-2.5-flash;emb30;resumo:1200;padrao;r3,gemma-4-26b-a4b-it;emb30;resumo:1200;padrao+pensar:minimal;r2,gemma-4-26b-a4b-it;emb30;resumo:1200;padrao+pensar:minimal;r3,gemma-4-31b-it;emb30;resumo:1200;padrao+pensar:minimal;r2,gemma-4-31b-it;emb30;resumo:1200;padrao+pensar:minimal;r3" --saida /tmp/cen_ruido_modelos.json --retomar
echo "== FIM" | tee -a /home/cloud-di/matriz_a.log
