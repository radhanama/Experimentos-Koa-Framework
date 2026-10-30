#!/usr/bin/env bash
# Traz do projeto do caso BNDES (port dos notebooks + resultados da fase 2) o que pode ser
# distribuído: código, protocolo, resultados agregados e prompts com o contrato mascarado.
# NÃO copia contratos, saídas dos modelos nem o gabarito com citações (documentos do BNDES).
#
#   ./sincronizar.sh [caminho-do-koa-bndes]
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
K="${1:-$HOME/projects/koa-bndes}"
limpa() { sed -e 's/radha-pc/máquina local/g' -e 's/revisao_referencia_radha/revisao_referencia_autora/g' -e 's/a radha marcar/a autora marcar/g' -e 's/`KOA_ENV_FILE=\.env\.pago`/chave paga no ambiente/g' -e 's/\.env\.pago/arquivo de ambiente/g'; }

mkdir -p "$AQUI/codigo/notebook_port" "$AQUI/codigo/validacao" "$AQUI/dados" "$AQUI/prompts"
cp "$K"/framework/koa/notebook_port/*.py "$AQUI/codigo/notebook_port/"
git -C "$K/framework" log -1 --format='%H %cd' --date=short > "$AQUI/codigo/notebook_port/COMMIT"
sed -i 's#http://10\.0\.0\.[0-9]*:11434#http://localhost:11434#' "$AQUI/codigo/notebook_port/llm.py"
sed -e 's/rotulo_radha/rotulo_revisor/g' -e 's/revisao_radha/revisao_revisor/g' -e "s/'radha'/'revisor'/g" -e 's/"radha"/"revisor"/g' \
    -e 's/a radha marcar/o revisor marcar/g' -e 's/`radha`/`revisor`/g' "$K/validacao_manual/rotular.py" > "$AQUI/codigo/validacao/rotular.py"
cp "$K/validacao_manual/checklist.json" "$AQUI/codigo/validacao/"

limpa < "$K/PROTOCOLO_fase2.md" > "$AQUI/PROTOCOLO.md"
limpa < "$K/RESULTADOS_fase2.md" > "$AQUI/RESULTADOS.md"
limpa < "$K/RESULTADOS_fase3.md" > "$AQUI/RESULTADOS_fase3.md"
limpa < "$K/validacao_manual/referencia_resumo.md" > "$AQUI/VALIDACAO_REFERENCIA.md"
limpa < "$K/resultados/fase2/tabelas_fase2.md" > "$AQUI/dados/tabelas_fase2.md"
cp "$K"/resultados/fase2/{analise_fase2.json,analise_v1_antes_v2.json,selecao_v1_v2_final.txt} "$AQUI/dados/"
cp "$K/resultados/fase3/placar_fase3.txt" "$AQUI/dados/"

# Prompts do nb3 de cada configuração escolhida, montados sobre um contrato e mascarados.
( cd "$K/framework" && PYTHONPATH=. python3 "$AQUI/codigo/renderizar_prompts.py" \
    "$K/dados/contratos/Contrato OCS 011_2022 - Zoom (Storage Huawei).txt" "$AQUI/prompts" >/dev/null 2>&1 )

if grep -rE "radha|10\.0\.0\.[0-9]" "$AQUI" --exclude=sincronizar.sh | grep -v "revisao-radha\")" ; then echo "nome de máquina/pessoa — revisar" >&2; exit 1; fi
if grep -rlE "AIza[0-9A-Za-z_-]{20}" "$AQUI" ; then echo "CHAVE ENCONTRADA — abortar" >&2; exit 1; fi
echo "ok — $(ls "$AQUI/prompts" | wc -l) prompts; $(ls "$AQUI/codigo/notebook_port"/*.py | wc -l) módulos"
