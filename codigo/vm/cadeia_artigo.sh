#!/bin/bash
# Encadeia as etapas restantes do artigo de modelos, uma de cada vez (cota da API).
while pgrep -f grade_modelos >/dev/null; do sleep 30; done
M=gemini-2.5-flash-lite,gemini-3.1-flash-lite,gemini-3.5-flash-lite,gemini-2.5-flash,gemini-3.5-flash
X="docker exec -e PYTHONIOENCODING=utf-8 quempuc-app-1 python3 /app/scripts/experimentos"
echo "Q4 titulo $(date)" > /home/cloud-di/cadeia.status
$X/modelos_extracao.py --modelos $M --amostra 4 --max-obras 40 --so-com-resumo --texto titulo --saida /tmp/q4_titulo.json > /home/cloud-di/q4_titulo.log 2>&1
echo "Q4 resumo $(date)" > /home/cloud-di/cadeia.status
$X/modelos_extracao.py --modelos $M --amostra 4 --max-obras 40 --so-com-resumo --texto titulo+resumo --saida /tmp/q4_resumo.json > /home/cloud-di/q4_resumo.log 2>&1
echo "Q5 busca $(date)" > /home/cloud-di/cadeia.status
E="etapa:busca_extrair_entidades,etapa:busca_pessoa_ou_tema,etapa:busca_resolver_topico,etapa:busca_gerar_consulta,etapa:busca_executar_consulta,etapa:busca_evidencia_combinada,etapa:busca_explicar_evidencia"
$X/busca_por_etapa.py --forte gemini-3.5-flash --fraco gemini-3.1-flash-lite --plano ref,ref,todas:gemini-2.5-flash-lite,todas:gemini-3.1-flash-lite,todas:gemini-3.5-flash-lite,todas:gemini-2.5-flash,$E --saida /tmp/q5_busca.json > /home/cloud-di/q5_busca.log 2>&1
echo "FIM $(date)" > /home/cloud-di/cadeia.status
