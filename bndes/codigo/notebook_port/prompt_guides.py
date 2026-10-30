"""Phase 3 (prompt tuning, 30/10): extraction guidance added to the nb3 prompt, one version per tuning iteration.
Each version is kept (never edited after a run used it) so every run stays reproducible; the run records the
version through the `guide=` modifier. Inserted after the notebook's CRITICAL OUTPUT RULES."""

GUIDES: dict[str, str] = {
    # v1: from the errors of the phase-2 winners on 3 tuning contracts (reference picks specific fact types such as
    # gestor_contrato / prazo_suspensao / vedacao_aditivos that models skip; models paraphrase list items).
    "v1": """
        EXTRACTION GUIDANCE:
        - Go through the contract clause by clause, in order. For every clause write its contract_clause/4 fact and
          then its contract_clause_fact/5 facts.
        - For each fact use the most specific type in allowed_fact_type that fits (for example gestor_contrato,
          fiscal_contrato, prazo_suspensao, vedacao_aditivos, legislacao_rescisao, forma_cobranca_multas,
          retencoes_tributarias), not a generic one.
        - Copy every value literally from the contract text: the shortest passage that states the fact. Do not
          paraphrase, summarise or complete it with outside knowledge.
        - When a clause lists several items (obligations, penalties, documents), write one fact whose value joins
          the items with ' ; ', one item per obligation, each item as worded in the text.
        - Write a fact only if the contract text states it. Never copy values from the output example: it is a
          different contract.""",
    # v2: v1 doubled the output of the flash models (2.5/3.5/3.6-flash: 100 -> 150-240 items on dev3, precision
    # halved) while helping the lite ones, which under-extract. v2 keeps literal copying but asks for the example's
    # level of detail instead of completeness.
    "v2": """
        EXTRACTION GUIDANCE:
        - Follow the level of detail of the output example: for each clause write the contract_clause/4 fact and
          only the kinds of contract_clause_fact/5 facts the example writes for a similar clause, about as many.
        - At most one fact per fact type in a clause. When a clause lists several items (obligations, penalties,
          documents), put them in that one fact, joined with ' ; '.
        - Copy every value literally from the contract text: the shortest passage that states the fact, keeping
          numbers and names exactly as written. Do not paraphrase or summarise.
        - Write a fact only if the contract text states it. Never copy values from the output example: it is a
          different contract.""",
    # v3: minimal (flash models lost recall under v1 and v2; test whether literal copying alone helps them).
    "v3": """
        EXTRACTION GUIDANCE:
        - Copy every value literally from the contract text, keeping numbers and names exactly as written; do not
          paraphrase.
        - Never copy values from the output example: it is a different contract.""",
    # v4 = v1 and v5 = v2 with the list rule fixed: "joined with ' ; '" contradicted the example and the reference,
    # which write lists as Prolog lists; models that obeyed (3.5/3.6-flash, Gemma 4) collapsed every list into one
    # string and lost all its items (dev3, 30/10).
    "v4": """
        EXTRACTION GUIDANCE:
        - Go through the contract clause by clause, in order. For every clause write its contract_clause/4 fact and
          then its contract_clause_fact/5 facts.
        - For each fact use the most specific type in allowed_fact_type that fits (for example gestor_contrato,
          fiscal_contrato, prazo_suspensao, vedacao_aditivos, legislacao_rescisao, forma_cobranca_multas,
          retencoes_tributarias), not a generic one.
        - Copy every value literally from the contract text: the shortest passage that states the fact. Do not
          paraphrase, summarise or complete it with outside knowledge.
        - When a clause lists several items (obligations, penalties, documents), write the value as a Prolog list,
          as the example does: ['first item', 'second item'], one element per item, each as worded in the text.
        - Write a fact only if the contract text states it. Never copy values from the output example: it is a
          different contract.""",
    "v5": """
        EXTRACTION GUIDANCE:
        - Follow the level of detail of the output example: for each clause write the contract_clause/4 fact and
          only the kinds of contract_clause_fact/5 facts the example writes for a similar clause, about as many.
        - At most one fact per fact type in a clause. When a clause lists several items (obligations, penalties,
          documents), write that fact's value as a Prolog list, as the example does: ['first item', 'second item'],
          one element per item.
        - Copy every value literally from the contract text: the shortest passage that states the fact, keeping
          numbers and names exactly as written. Do not paraphrase or summarise.
        - Write a fact only if the contract text states it. Never copy values from the output example: it is a
          different contract.""",
}

# Continuation that keeps the source (phase 3): the notebook's continuation prompt carries neither the TBox nor the
# contract, and in phase 2 a third or more of what it added was not in the contract.
CONTINUATION_WITH_SOURCE = """
        You are continuing the generation of a Prolog model that was truncated due to output limits.

        You MUST:
        - Continue from where you stopped.
        - Output ONLY the remaining Prolog code (new facts/rules).
        - DO NOT repeat any fact or rule already produced.
        - Write only facts stated in the contract text below; if nothing is missing, output nothing.
        - Use only the vocabulary of the ontology definition below.
        - DO NOT include markdown fences, explanations, or headings.
        - Keep the same naming conventions and style.
        - Ensure each new fact ends with a period.

        Ontology Definition:
        ---
        {bootstrap}
        ---

        Text to analyze:
        ---
        {content}
        ---

        Already generated Prolog (DO NOT REPEAT):
        ---
        {partial}
        ---

        Continue the Prolog model (NEXT PART):
        """
