#!/bin/bash
# Modelos LOCAIS (Ollama na radha-pc, via túnel + repasse 172.22.0.1:11435), SÓ GPU:
# pré-voo garante 100% GPU no num_ctx usado; cada chamada força num_gpu=999 (falha em vez
# de descer para a CPU). Afinação nas 6 variantes que mais discriminaram + ruído r2/r3.
# Roda em paralelo com a fila Gemini (recurso diferente: GPU local, não a cota da API).
X="docker exec -e OLLAMA_EXPERIMENTO_URL=http://172.22.0.1:11435 -e OLLAMA_NUM_CTX=16384 quempuc-app-1 python scripts/experimentos/cenarios.py"
echo "== local A: qwen2.5 3b e 0.5b (amostra Q3)"
$X --amostra 3 --max-obras 40 --celulas "qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;padrao,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;central,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;top3,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;literal,qwen2.5:3b-instruct-q8_0;nenhum;resumo:1200;central,qwen2.5:3b-instruct-q8_0;nenhum;resumo:1200;literal,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;padrao;r2,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;padrao;r3,qwen2.5:0.5b;emb30;resumo:1200;padrao,qwen2.5:0.5b;emb30;resumo:1200;central,qwen2.5:0.5b;emb30;resumo:1200;top3,qwen2.5:0.5b;emb30;resumo:1200;literal,qwen2.5:0.5b;nenhum;resumo:1200;central,qwen2.5:0.5b;nenhum;resumo:1200;literal,qwen2.5:0.5b;emb30;resumo:1200;padrao;r2,qwen2.5:0.5b;emb30;resumo:1200;padrao;r3" --saida /tmp/cen_local.json --retomar
echo "== FIM"
