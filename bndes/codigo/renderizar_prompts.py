"""Gera os prompts do nb3 exatamente como são enviados em cada configuração escolhida, com o texto do
contrato e o exemplo (saída de outro contrato) trocados por marcadores. Usa o port dos notebooks
(koa.notebook_port) com um cliente que só registra o prompt.

    PYTHONPATH=<framework> python3 renderizar_prompts.py <contrato.txt> <saida_dir>
"""
import re
import sys
from pathlib import Path

from koa.notebook_port import cli, fase2, pipeline
from koa.notebook_port.llm import LlmClient
from koa.notebook_port.modifiers import PromptModifiers

ESCOLHIDAS = {  # seleção final (métrica v2), mais o padrão de cada família
    "api_padrao": ("gemini-2.5-flash-lite", "default"),
    "api_chunk12k": ("gemini-3.6-flash", "chunk12k"),
    "api_chunk12k+temp02": ("gemini-3.5-flash-lite", "chunk12k+temp02"),
    "contexto16k_base": ("gemma4:e4b", "base"),
    "contexto16k_indep": ("qwen2.5:3b-instruct-q8_0", "indep"),
    "contexto16k_chunk6k": ("gemma4:e4b", "chunk6k"),
    "exploratorio_excompact": ("gemma4:e4b", "excompact"),
    "exploratorio_excompact+tboxcut": ("gemma-4-26b-a4b-it", "excompact+tboxcut"),
}


class Gravador(LlmClient):
    def _generate(self, prompt, call, overrides):
        self.prompts.append(prompt)
        call.text = ""


def mascarar(prompt: str, exemplo: str) -> str:
    if exemplo and exemplo in prompt:
        preds = sorted(set(re.findall(r"^([a-z_]+)\(", exemplo, re.M)))
        prompt = prompt.replace(exemplo, f"<<EXEMPLO: ABox Prolog de outro contrato do conjunto, {len(exemplo)} caracteres; "
                                         f"predicados: {', '.join(preds)}>>")
    prompt = re.sub(r"(Text to analyze:\n\s*---\n)(.*?)(\n\s*---)",
                    lambda m: f"{m.group(1)}        <<TEXTO DO CONTRATO (ou do pedaço): {len(m.group(2).strip())} caracteres>>{m.group(3)}",
                    prompt, count=1, flags=re.S)
    return prompt


def main(txt: str, out: str) -> None:
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    tbox = cli.TBOX.read_text(encoding="utf-8")
    exemplo_base = cli.EXAMPLE.read_text(encoding="utf-8")
    for nome, (modelo, config) in ESCOLHIDAS.items():
        cfg = fase2.resolve(modelo, config, "nb3")
        mods = PromptModifiers.parse(",".join(cfg["mods"]) or None)
        cli_ = Gravador(provider="registro", model=modelo)
        cli_.prompts = []
        pipeline.run_nb3_contract(cli_, Path(txt), tbox, exemplo_base, mods)
        from koa.notebook_port.modifiers import apply_example
        ex = apply_example(exemplo_base, mods.example)
        p = cli_.prompts[0]
        cab = (f"# {nome}: modelo {modelo}, configuração `{config}`\n# modificadores: {mods.label()}; "
               f"raciocínio: {cfg['thinking']}; temperatura: {cfg['temperature'] or 'padrão do modelo'}\n"
               f"# chamadas por contrato neste exemplo: {len(cli_.prompts)}; tamanho do 1º prompt: {len(p)} caracteres\n\n")
        (out_dir / f"nb3__{nome}.txt").write_text(cab + mascarar(p, ex), encoding="utf-8")
        if mods.max_parts > 1 and len(cli_.prompts) > 1:   # continuação (PART 2) do notebook
            (out_dir / f"nb3__{nome}__parte2.txt").write_text(cab + mascarar(cli_.prompts[1], ex), encoding="utf-8")
        print(nome, len(cli_.prompts), len(p))


if __name__ == "__main__":
    main(*sys.argv[1:3])
