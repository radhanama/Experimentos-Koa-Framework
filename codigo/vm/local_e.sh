#!/bin/bash
# Locais, validação e generalização: padrão × vencedor da afinação (Q3) na amostra Q4
# (outros professores, só obras com resumo) e na Psicologia. num_ctx 16k: com resumo o
# prompt de 40 obras chega a ~12k tokens e o Ollama cortaria o COMEÇO (a instrução) em 8k. qwen2.5:0.5b fica fora
# (nenhuma configuração elegível). Só GPU; 8k; teto 4096; think=false no gemma4.
X="docker exec -e OLLAMA_EXPERIMENTO_URL=http://172.22.0.1:11435 -e OLLAMA_NUM_CTX=16384 quempuc-app-1 python scripts/experimentos/cenarios.py"
echo "== local E: validar (amostra Q4)"
$X --amostra 4 --max-obras 40 --so-com-resumo --celulas "gemma3:4b;emb30;resumo:1200;padrao,gemma3:4b;emb30;resumo:1200;separado+idcurto+lote5,gemma4:e4b;emb30;resumo:1200;padrao+pensar:minimal,gemma4:e4b;emb30;resumo:1200;padrao+idcurto+pensar:minimal,llama3.2:3b;emb30;resumo:1200;padrao,llama3.2:3b;emb30;resumo:1200;padrao+lote5,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;padrao,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;literal" --saida /tmp/cen_validar_local.json --retomar
echo "== local E: Psicologia"
$X --area Psicologia --amostra 5 --max-obras 40 --celulas "gemma3:4b;emb30;resumo:1200;padrao,gemma3:4b;emb30;resumo:1200;separado+idcurto+lote5,gemma4:e4b;emb30;resumo:1200;padrao+pensar:minimal,gemma4:e4b;emb30;resumo:1200;padrao+idcurto+pensar:minimal,llama3.2:3b;emb30;resumo:1200;padrao,llama3.2:3b;emb30;resumo:1200;padrao+lote5,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;padrao,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;literal" --saida /tmp/cen_psicologia_local.json --retomar
echo "== FIM"
