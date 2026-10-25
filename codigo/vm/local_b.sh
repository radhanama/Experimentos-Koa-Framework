#!/bin/bash
# Locais, fase B (Ollama 0.40.11, SÓ GPU, num_ctx 8k, num_predict 4096, timeout 10 min):
# gemma3:4b, gemma4:e4b e llama3.2:3b (reserva no lugar do llama3.1:8b, que só cabe 100%
# na GPU com 4k — pouco para o lote). Refaz também a célula padrão do qwen2.5:0.5b, feita
# antes do teto de saída. Mesmas 8 células por modelo (amostra Q3).
docker exec quempuc-app-1 python -c "
import json; p='/tmp/cen_local.json'; d=json.load(open(p))
d['celulas']=[c for c in d['celulas'] if not (c['modelo']=='qwen2.5:0.5b' and c.get('prompt')=='padrao' and c.get('rep','r1')=='r1')]
json.dump(d, open(p,'w'), ensure_ascii=False, indent=1)"
X="docker exec -e OLLAMA_EXPERIMENTO_URL=http://172.22.0.1:11435 -e OLLAMA_NUM_CTX=8192 quempuc-app-1 python scripts/experimentos/cenarios.py"
echo "== local B: gemma3:4b, gemma4:e4b, llama3.2:3b (amostra Q3)"
$X --amostra 3 --max-obras 40 --celulas "qwen2.5:0.5b;emb30;resumo:1200;padrao,gemma3:4b;emb30;resumo:1200;padrao,gemma3:4b;emb30;resumo:1200;central,gemma3:4b;emb30;resumo:1200;top3,gemma3:4b;emb30;resumo:1200;literal,gemma3:4b;nenhum;resumo:1200;central,gemma3:4b;nenhum;resumo:1200;literal,gemma3:4b;emb30;resumo:1200;padrao;r2,gemma3:4b;emb30;resumo:1200;padrao;r3,gemma4:e4b;emb30;resumo:1200;padrao,gemma4:e4b;emb30;resumo:1200;central,gemma4:e4b;emb30;resumo:1200;top3,gemma4:e4b;emb30;resumo:1200;literal,gemma4:e4b;nenhum;resumo:1200;central,gemma4:e4b;nenhum;resumo:1200;literal,gemma4:e4b;emb30;resumo:1200;padrao;r2,gemma4:e4b;emb30;resumo:1200;padrao;r3,llama3.2:3b;emb30;resumo:1200;padrao,llama3.2:3b;emb30;resumo:1200;central,llama3.2:3b;emb30;resumo:1200;top3,llama3.2:3b;emb30;resumo:1200;literal,llama3.2:3b;nenhum;resumo:1200;central,llama3.2:3b;nenhum;resumo:1200;literal,llama3.2:3b;emb30;resumo:1200;padrao;r2,llama3.2:3b;emb30;resumo:1200;padrao;r3" --saida /tmp/cen_local.json --retomar
echo "== FIM"
