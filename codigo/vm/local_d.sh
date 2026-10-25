#!/bin/bash
# gemma4:e4b local raciocina e gasta o teto de saída pensando: 11/24 chamadas voltaram com
# resposta VAZIA. Refeito com raciocínio desligado no Ollama («pensar:minimal» → think=false),
# como o Gemma 4 da API. As células antigas dele ficam guardadas à parte. Depois, o formato
# nos 5 locais (o do gemma4 também sem raciocínio).
docker exec quempuc-app-1 python -c "
import json; p='/tmp/cen_local.json'; d=json.load(open(p))
json.dump({'celulas':[c for c in d['celulas'] if c['modelo']=='gemma4:e4b' and '+' not in c.get('prompt','')]}, open('/tmp/cen_local_gemma4_com_raciocinio.json','w'), ensure_ascii=False)
d['celulas']=[c for c in d['celulas'] if not (c['modelo']=='gemma4:e4b' and 'pensar' not in c.get('prompt',''))]
json.dump(d, open(p,'w'), ensure_ascii=False, indent=1)"
X="docker exec -e OLLAMA_EXPERIMENTO_URL=http://172.22.0.1:11435 -e OLLAMA_NUM_CTX=8192 quempuc-app-1 python scripts/experimentos/cenarios.py"
echo "== local D: gemma4:e4b sem raciocínio (amostra Q3)"
$X --amostra 3 --max-obras 40 --celulas "gemma4:e4b;emb30;resumo:1200;padrao+pensar:minimal,gemma4:e4b;emb30;resumo:1200;central+pensar:minimal,gemma4:e4b;emb30;resumo:1200;top3+pensar:minimal,gemma4:e4b;emb30;resumo:1200;literal+pensar:minimal,gemma4:e4b;nenhum;resumo:1200;central+pensar:minimal,gemma4:e4b;nenhum;resumo:1200;literal+pensar:minimal,gemma4:e4b;emb30;resumo:1200;padrao+pensar:minimal;r2,gemma4:e4b;emb30;resumo:1200;padrao+pensar:minimal;r3" --saida /tmp/cen_local.json --retomar
echo "== local D: formato nos 5 locais (amostra Q3)"
$X --amostra 3 --max-obras 40 --celulas "qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;separado,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;padrao+idcurto,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;padrao+lote5,qwen2.5:3b-instruct-q8_0;emb30;resumo:1200;separado+idcurto+lote5,qwen2.5:0.5b;emb30;resumo:1200;separado,qwen2.5:0.5b;emb30;resumo:1200;padrao+idcurto,qwen2.5:0.5b;emb30;resumo:1200;padrao+lote5,qwen2.5:0.5b;emb30;resumo:1200;separado+idcurto+lote5,gemma3:4b;emb30;resumo:1200;separado,gemma3:4b;emb30;resumo:1200;padrao+idcurto,gemma3:4b;emb30;resumo:1200;padrao+lote5,gemma3:4b;emb30;resumo:1200;separado+idcurto+lote5,llama3.2:3b;emb30;resumo:1200;separado,llama3.2:3b;emb30;resumo:1200;padrao+idcurto,llama3.2:3b;emb30;resumo:1200;padrao+lote5,llama3.2:3b;emb30;resumo:1200;separado+idcurto+lote5,gemma4:e4b;emb30;resumo:1200;separado+pensar:minimal,gemma4:e4b;emb30;resumo:1200;padrao+idcurto+pensar:minimal,gemma4:e4b;emb30;resumo:1200;padrao+lote5+pensar:minimal,gemma4:e4b;emb30;resumo:1200;separado+idcurto+lote5+pensar:minimal" --saida /tmp/cen_local.json --retomar
echo "== FIM"
