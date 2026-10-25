#!/bin/bash
# Refaz os Gemma LOCAIS (gemma3:4b, gemma4:e4b): na fase B foram roteados por engano para
# a API do Gemini (provedor_de mandava todo «gemma*» para lá → HTTP 404, 16 células vazias).
# Corrigido: nome com «:» é Ollama. Depois, a afinação de formato dos 5 locais.
docker exec quempuc-app-1 python -c "
import json; p='/tmp/cen_local.json'; d=json.load(open(p))
d['celulas']=[c for c in d['celulas'] if c['modelo'] not in ('gemma3:4b','gemma4:e4b')]
json.dump(d, open(p,'w'), ensure_ascii=False, indent=1)"
X="docker exec -e OLLAMA_EXPERIMENTO_URL=http://172.22.0.1:11435 -e OLLAMA_NUM_CTX=8192 quempuc-app-1 python scripts/experimentos/cenarios.py"
echo "== local C: gemma3:4b e gemma4:e4b (amostra Q3)"
$X --amostra 3 --max-obras 40 --celulas "gemma3:4b;emb30;resumo:1200;padrao,gemma3:4b;emb30;resumo:1200;central,gemma3:4b;emb30;resumo:1200;top3,gemma3:4b;emb30;resumo:1200;literal,gemma3:4b;nenhum;resumo:1200;central,gemma3:4b;nenhum;resumo:1200;literal,gemma3:4b;emb30;resumo:1200;padrao;r2,gemma3:4b;emb30;resumo:1200;padrao;r3,gemma4:e4b;emb30;resumo:1200;padrao,gemma4:e4b;emb30;resumo:1200;central,gemma4:e4b;emb30;resumo:1200;top3,gemma4:e4b;emb30;resumo:1200;literal,gemma4:e4b;nenhum;resumo:1200;central,gemma4:e4b;nenhum;resumo:1200;literal,gemma4:e4b;emb30;resumo:1200;padrao;r2,gemma4:e4b;emb30;resumo:1200;padrao;r3" --saida /tmp/cen_local.json --retomar
echo "== local C: formato nos 5 locais (amostra Q3)"
$X --amostra 3 --max-obras 40 --celulas "qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;separado,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;padrao+idcurto,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;padrao+lote5,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;separado+idcurto+lote5,qwen2.5:0.5b;emb30;resumo:1200;separado,qwen2.5:0.5b;emb30;resumo:1200;padrao+idcurto,qwen2.5:0.5b;emb30;resumo:1200;padrao+lote5,qwen2.5:0.5b;emb30;resumo:1200;separado+idcurto+lote5,gemma3:4b;emb30;resumo:1200;separado,gemma3:4b;emb30;resumo:1200;padrao+idcurto,gemma3:4b;emb30;resumo:1200;padrao+lote5,gemma3:4b;emb30;resumo:1200;separado+idcurto+lote5,gemma4:e4b;emb30;resumo:1200;separado,gemma4:e4b;emb30;resumo:1200;padrao+idcurto,gemma4:e4b;emb30;resumo:1200;padrao+lote5,gemma4:e4b;emb30;resumo:1200;separado+idcurto+lote5,llama3.2:3b;emb30;resumo:1200;separado,llama3.2:3b;emb30;resumo:1200;padrao+idcurto,llama3.2:3b;emb30;resumo:1200;padrao+lote5,llama3.2:3b;emb30;resumo:1200;separado+idcurto+lote5" --saida /tmp/cen_local.json --retomar
echo "== FIM"
