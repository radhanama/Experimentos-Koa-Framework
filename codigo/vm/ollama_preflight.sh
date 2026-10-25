#!/bin/sh
# Pré-voo SÓ-GPU (regra da autora: nunca rodar na CPU). Para cada modelo, o maior num_ctx
# em que ele carrega 100% na GPU; o que não cabe em nenhum fica fora. Roda NA máquina local da GPU.
# Saída: uma linha «modelo num_ctx processador» por modelo em ~/preflight_artigo.tsv.
OUT=~/preflight_artigo.tsv; : > $OUT
for m in "$@"; do
  escolhido=""
  for ctx in ${CTXS:-16384 12288 8192 4096}; do
    resp=$(curl -s --max-time 300 http://localhost:11434/api/generate -d "{\"model\":\"$m\",\"prompt\":\"ok\",\"stream\":false,\"keep_alive\":\"60s\",\"options\":{\"num_ctx\":$ctx,\"num_gpu\":999,\"num_predict\":4}}")
    proc=$(ollama ps | awk -v m="$m" 'NR>1 && $1==m {for(i=1;i<=NF;i++) if ($i ~ /GPU|CPU/) {print $(i-1), $i; exit}}')
    ollama stop "$m" >/dev/null 2>&1
    echo "$m ctx=$ctx -> ${proc:-sem carga} $(echo "$resp" | head -c 80)"
    case "$proc" in "100% GPU") escolhido=$ctx; break;; esac
  done
  printf "%s\t%s\t%s\n" "$m" "${escolhido:-NAO_CABE}" "${proc:-?}" >> $OUT
done
cat $OUT
