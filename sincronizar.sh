#!/usr/bin/env bash
# Traz do repositório do QuemPUC o código, os dados e as notas dos experimentos,
# e regenera ANEXOS.md e RESULTADOS.md. Rodar sempre que um passo novo terminar.
#
#   ./sincronizar.sh [caminho-do-quempuc]
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
Q="${1:-$AQUI/../quempuc}"

EXPERIMENTOS="modelos_extracao cenarios grade_modelos busca_por_etapa kb_variante
  comparar_buscas centralidade gabarito_autores posicao_lote cascata baseline_cso
  exportar_prompts obras_info"
mkdir -p "$AQUI/codigo/experimentos" "$AQUI/codigo/quempuc" "$AQUI/dados" "$AQUI/notas"
for f in $EXPERIMENTOS; do cp "$Q/scripts/experimentos/$f.py" "$AQUI/codigo/experimentos/"; done

# O extrator e o vocabulário de papéis do QuemPUC, como estavam quando os
# experimentos rodaram — os scripts acima trocam pedaços DELES em tempo de execução.
for f in app/instances/academic_role_extractor.py app/instances/semantic_roles.py; do
  cp "$Q/$f" "$AQUI/codigo/quempuc/$(basename "$f")"
done
git -C "$Q" log -1 --format='%H %cd' --date=short > "$AQUI/codigo/quempuc/COMMIT"

cp "$Q"/docs/artigo-modelos-dados/*.json "$AQUI/dados/"
cp "$Q/docs/artigo-modelos.md" "$AQUI/notas/artigo-modelos.md"

python3 "$AQUI/gerar_anexos.py"
python3 "$AQUI/gerar_resultados.py"
python3 "$AQUI/gerar_exemplos.py"
echo "ok — $(ls "$AQUI/dados" | wc -l) arquivos de dados; ANEXOS.md regenerado"
