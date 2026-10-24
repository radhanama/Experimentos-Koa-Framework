# Exemplos — casos bons e ruins

_Gerado por `gerar_exemplos.py`. Cada caso é escolhido por regra fixa (descrita em cada seção), sobre os dados de `dados/`; não há escolha à mão._

Os conceitos são os que o modelo devolveu, em inglês, antes do mapeamento ao vocabulário. As palavras-chave do autor vêm do Lattes e não são vistas pelo modelo.

## A. A mesma obra, cinco modelos (prompt padrão)

Regra: entre as obras da amostra Q4 com palavras-chave do autor, a de **maior** e a de **menor** divergência entre modelos (conceitos distintos na união ÷ média por modelo).

### Maior divergência

**«Optimization of Reservoir Development Plan Using the System OCTOPUS»** — Marco Aurelio Cavalcanti Pacheco

> The oil production optimization involves a multidisciplinary expert team to draw up development plans to oil field, making strategic and operational decisions considering possible alternatives. The decisions seek to increase the oil recovery and the net present value of the project. This fact highli…

Palavras-chave do autor: optimization, well placement, genetic algothm

| modelo | conceitos | batem com o autor |
|---|---|---|
| 2.5-flash-lite | oil production control, optimization, reservoir development plan, system octopus | optimization |
| 2.5-flash | octopus, oil well placement, reservoir optimization | oil well placement, reservoir optimization |
| 3.5-flash | decision support systems, reservoir development plan | — |
| 3.5-flash-lite | optimization, reservoir development plan | optimization |
| 3.1-flash-lite | intelligent computing | — |

### Menor divergência

**«Modelo Neuro-Fuzzy Hierárquico Politree com aprendizado por reforço para agentes inteligentes»** — Marley Maria Bernardes Rebuzzi Vellasco, Karla Tereza Figueiredo Leite

> Este trabalho apresenta um novo modelo híbrido neuro-fuzzy para aprendizado automático de ações efetuadas por agentes. O objetivo do modelo é dotar um agente de inteligência, tornando-o capaz de, através da interação com o seu ambiente, adquirir e armazenar o conhecimento e raciocinar (inferir uma a…

Palavras-chave do autor: Sistema hierárquicos, Sistemas Híbridos Neuro-Fuzzy, Controle, Reinforcement Learning

| modelo | conceitos | batem com o autor |
|---|---|---|
| 2.5-flash-lite | binary space partitioning, intelligent agents, neuro fuzzy models, reinforcement learning | neuro fuzzy models, reinforcement learning |
| 2.5-flash | binary space partitioning, intelligent agents, neuro fuzzy approach, neuro fuzzy models, reinforcement learning | neuro fuzzy approach, neuro fuzzy models, reinforcement learning |
| 3.5-flash | intelligent agents, neuro fuzzy approach, neuro fuzzy models, reinforcement learning, rlhf | neuro fuzzy approach, neuro fuzzy models, reinforcement learning |
| 3.5-flash-lite | intelligent agents, neuro fuzzy approach, neuro fuzzy models, reinforcement learning, soft computing | neuro fuzzy approach, neuro fuzzy models, reinforcement learning |
| 3.1-flash-lite | intelligent agents, neuro fuzzy approach, neuro fuzzy models, soft computing | neuro fuzzy approach, neuro fuzzy models |

## B/C. 3.5-flash-lite devolve a obra vazia

Regra: obras da amostra Q4 que o 3.5-flash-lite devolveu **sem conceito** com o prompt padrão, enquanto o 2.5-flash-lite acertou palavra do autor: **0** obras. Com o prompt «central», **0** delas passam a ter conceito. Mostra-se a primeira de cada (por uid).

## B/C. 3.1-flash-lite devolve a obra vazia

Regra: obras da amostra Q4 que o 3.1-flash-lite devolveu **sem conceito** com o prompt padrão, enquanto o 2.5-flash-lite acertou palavra do autor: **2** obras. Com o prompt «central», **2** delas passam a ter conceito. Mostra-se a primeira de cada (por uid).

**«A Simulation Model for Electromagnetic Wave Propagation Within Production Pipes of Oil Wells»** — Marco Aurelio Cavalcanti Pacheco

> Abstract The propagation of electromagnetic waves within oil production pipes has been studied, taking into account the variation in oil temperature along the pipe. This work shows the development of a simulation model under uncertainties, which is able to simulate the electromagnetic propagation in…

Palavras-chave do autor: Downhole Wireless Telemetry, Production Pipe, Inhomogeneous Waveguide Simulation, Electromagnectic Waves, Simulation Model

| | conceitos |
|---|---|
| 2.5-flash-lite, padrão | electromagnetic wave propagation, intensity inhomogeneity, production pipes, simulation example |
| 3.1-flash-lite, padrão | **(vazio)** |
| 3.1-flash-lite, **central** | intelligent computing, production wells |

## D. Copiar da lista em vez de ler o texto (2.5-flash-lite)

Regra: na amostra Q4, conceitos que o 2.5-flash-lite devolveu **só** quando recebeu a ontologia controlada inteira (15 mil rótulos) e que **não têm nenhuma palavra** no título nem no resumo. 22 obras têm ≥ 2 desses; mostra-se a com mais.

**«Busc@NIMA: um Sistema de Recuperação de Informações com Semântica de Meio Ambiente»** — Sergio Lifschitz

> O sistema Busc@NIMA permite identificar competências existentes, na área de meio ambiente, em laboratórios e departamentos coordenados por professores e pesquisadores da PUC-Rio. Neste trabalho descrevemos como se dá a obtenção dos dados com base nos CV Lattes e a conversão para o formato RDF usando…

Palavras-chave do autor: _(nenhuma)_

| vocabulário no prompt | conceitos |
|---|---|
| 30 candidatos (`emb30`) | environmental science, information retrieval, rdf |
| ontologia inteira (`controlada`) | academic production, busc nima, competencecontext, cv lattes, departments, domain ontologies, environment, image indexing, information retrieval, learning activities, nosql, pesquisadores, quadro docente, rdf, relational databases, research laboratories, sparql, xslt |

Só com a lista inteira, e sem apoio no texto: **academic production, competencecontext, departments, domain ontologies, environment, image indexing, learning activities, quadro docente, relational databases, research laboratories**.

## E. Excesso (2.5-flash)

Regra: a obra da amostra Q4 com mais conceitos do 2.5-flash.

**«Otimização de alternativas para o desenvolvimento de campos de petróleo»** — Marley Maria Bernardes Rebuzzi Vellasco, Marco Aurelio Cavalcanti Pacheco

> Este artigo apresenta um sistema de suporte à decisão para a otimização de alternativas de desenvolvimento de campos de petróleo. O desenvolvimento de um campo de petróleo consiste na escolha de uma alternativa para a explotação de um reservatório petrolífero, conhecido e delimitado, que permita pro…

Palavras-chave do autor: Algoritmos Genéticos, Algoritmos Culturais, Otimização

| modelo | nº | conceitos |
|---|---|---|
| 2.5-flash | 7 | coevolution, cultural algorithm, evolutionary algorithms, oil field development, optimization, parallel computing, reservoir simulation model |
| 3.5-flash | 5 | evolutionary algorithms, genetic algorithms, hybrid metaheuristics, intelligent well optimization, oil field development |
| 3.5-flash-lite | 3 | evolutionary computation, genetic algorithms, intelligent well optimization |

## F. Documento longo: a tese de Seabra (2026)

Conceitos devolvidos para a tese inteira e para cortes dela, por modelo.

| modelo | vocab | texto (caracteres) | nº | conceitos |
|---|---|---|---|---|
| 2.5-flash-lite | controlada | 1000 | 1 | decision support techniques |
| 2.5-flash-lite | controlada | 4000 | 6 | decision support techniques, design domains, knowledge construction, knowledge discovery, neurosymbolic ai, ontological support |
| 2.5-flash-lite | controlada | 16000 | 11 | argumentation semantics, cybersecurity criticality assessment, decision support techniques, design domains, it service contracts, knowledge construction, knowledge discovery, neurosymbolic ai, ontological support, ontology, organizational |
| 2.5-flash-lite | controlada | 64000 | 17 | bndes, cybersecurity criticality assessment, decision support techniques, design domains, it service contracts, knowledge construction, knowledge discovery, neural complementation, neuro symbolic integration, neurosymbolic ai, ontological support, ontology development, organizational, organizational decision making, semantic grounding, semantic service, symbolic verification |
| 2.5-flash-lite | controlada | 256000 | 14 | cybersecurity criticality assessment, decision support techniques, design domains, it service contracts, knowledge construction, knowledge discovery, knowledge representation, logic based environment, neuro symbolic integration, neurosymbolic ai, ontological support, ontology development, organizational decision making, semantic information |
| 2.5-flash-lite | controlada | integral | 14 | cybersecurity criticality assessment, decision model, decision support techniques, design domains, formal model, it service contracts, knowledge construction, knowledge discovery, neuro symbolic integration, neurosymbolic ai, ontological support, ontology development, semantic grounding, semantic model |
| 2.5-flash-lite | emb30 | 1000 | 5 | decision support systems, decision support techniques, knowledge discovery, knowledge engineering, knowledge representation |
| 2.5-flash-lite | emb30 | 4000 | 7 | decision making computer assisted, decision support techniques, knowledge construction, knowledge discovery, knowledge graphs engineering, knowledge representation, neurosymbolic ai |
| 2.5-flash-lite | emb30 | 16000 | 14 | decision making computer assisted, decision support system, decision support techniques, intelligent decision support systems, knowledge based systems, knowledge construction, knowledge discovery, knowledge discovery in databases, knowledge graphs engineering, knowledge representation, knowledge representation and reasoning, neurosymbolic ai, ontology development, ontology engineering |
| 2.5-flash-lite | emb30 | 64000 | 17 | cybersecurity criticality assessment, decision process, decision support techniques, design domains, evidential reasoning, knowledge construction, knowledge discovery, knowledge representation, neural complementation, neuro symbolic integration, neurosymbolic ai, ontological support, ontology development, reasoning, semantic information, semantic integration, understanding |
| 2.5-flash-lite | emb30 | 256000 | 15 | decision making computer assisted, decision support system, decision support systems, decision support techniques, knowledge construction, knowledge discovery, knowledge discovery in databases, knowledge graphs engineering, knowledge representation, knowledge representation and reasoning, neurosymbolic ai, ontology development, ontology engineering, semantic information, semantic integration |
| 2.5-flash-lite | emb30 | integral | 31 | architectural knowledge exploiting, architecture knowledge exploiting, case based reasoning approaches, cognitive informatics, decision making computer assisted, decision modeling, decision support system, decision support systems, decision support techniques, decision systems, description logics, design domains, domain specific ontologies, inductive logic programming, intelligent decision support systems, knowledge based systems, knowledge construction, knowledge discovery, knowledge discovery in database, knowledge discovery in databases, knowledge discovery process, knowledge engineering, knowledge graphs engineering, knowledge representation, knowledge representation and reasoning, knowledge visualization, neurosymbolic ai, ontological support, ontology construction, ontology engineering, ontology learning |
| 3.5-flash | controlada | 1000 | 1 | decision support systems |
| 3.5-flash | controlada | 4000 | 4 | decision support systems, knowledge construction, neurosymbolic ai, ontology |
| 3.5-flash | controlada | 16000 | 5 | cybersecurity, decision support systems, large language models, ontologies, reasoning |
| 3.5-flash | controlada | 64000 | 5 | cybersecurity, decision support systems, knowledge construction, neurosymbolic ai, ontology |
| 3.5-flash | controlada | 256000 | 4 | decision support systems, knowledge construction, ontologies, semantic information |
| 3.5-flash | controlada | integral | 4 | decision support systems, knowledge construction, neuro symbolic integration, ontologies |
| 3.5-flash | emb30 | 1000 | 2 | decision support systems, knowledge construction |
| 3.5-flash | emb30 | 4000 | 3 | decision support systems, knowledge construction, neurosymbolic ai |
| 3.5-flash | emb30 | 16000 | 4 | cybersecurity, decision support systems, knowledge construction, knowledge representation |
| 3.5-flash | emb30 | 64000 | 5 | decision support system, domain specific ontologies, knowledge construction, knowledge representation and reasoning, neurosymbolic ai |
| 3.5-flash | emb30 | 256000 | 3 | decision support systems, knowledge construction, knowledge representation and reasoning |
| 3.5-flash | emb30 | integral | 5 | decision support systems, knowledge construction, knowledge representation, neurosymbolic ai, ontological support |
| 3.5-flash-lite | controlada | 1000 | 2 | decision support system, knowledge management |
| 3.5-flash-lite | controlada | 4000 | 3 | decision support system, knowledge management, neurosymbolic ai |
| 3.5-flash-lite | controlada | 16000 | 4 | artificial intelligence, decision support techniques, knowledge graphs, ontologies |
| 3.5-flash-lite | controlada | 64000 | 0 | **(vazio)** |
| 3.5-flash-lite | controlada | 256000 | 0 | **(vazio)** |
| 3.5-flash-lite | controlada | integral | 0 | **(vazio)** |
| 3.5-flash-lite | emb30 | 1000 | 2 | decision support system, knowledge representation |
| 3.5-flash-lite | emb30 | 4000 | 3 | decision support systems, knowledge construction, neurosymbolic ai |
| 3.5-flash-lite | emb30 | 16000 | 4 | decision support system, domain specific ontologies, knowledge representation, ontology engineering |
| 3.5-flash-lite | emb30 | 64000 | 5 | decision support systems, domain specific ontologies, intelligent decision support systems, knowledge representation, ontology construction |
| 3.5-flash-lite | emb30 | 256000 | 0 | **(vazio)** |
| 3.5-flash-lite | emb30 | integral | 0 | **(vazio)** |

## G. Documento longo: proposta de tese sobre tuning de banco de dados

Conceitos devolvidos para a proposta, por modelo e tamanho. Procurar «fine tuning»: o tema é ajuste (tuning) de banco de dados, não ajuste fino de modelo.

| modelo | vocab | texto (caracteres) | nº | conceitos |
|---|---|---|---|---|
| 2.5-flash-lite | emb30 | 1000 | 3 | ontology, parameter efficient tuning, tuning method |
| 2.5-flash-lite | emb30 | 4000 | 4 | on dbtuning, ontology, parameter efficient tuning, tuning method |
| 2.5-flash-lite | emb30 | 16000 | 19 | allegrograph, cache partitioning, database, database management systems, database tuning, dexter, heuristic approaches, index system, materialized view, ontology, outer tuning framework, owl, parameter efficient tuning, shacl, sparql, spin, swrl, tpc h, tuning method |
| 2.5-flash-lite | emb30 | integral | 25 | allegrograph, cache partitioning, database, dexter, fine tuning learning, heuristic approaches, index system, inductive logic programming, intelligent tutoring systems, knowledge discovery in database, materialized view, on dbtuning, ontology based data access, ontology evaluation, ontology learning, ontology matching, outer tuning, parameter efficient tuning, query optimizer, self adaptive software, shacl, sparql, spin, swrl, tpc h |
| 3.5-flash | emb30 | 1000 | 2 | ontology, tuning method |
| 3.5-flash | emb30 | 4000 | 3 | database, on dbtuning, tuning method |
| 3.5-flash | emb30 | 16000 | 5 | database tuning, on dbtuning, spin, swrl, tuning method |
| 3.5-flash | emb30 | integral | 4 | on dbtuning, outer tuning, spin, tuning method |
| 3.5-flash-lite | emb30 | 1000 | 2 | ontology based data access, tuning method |
| 3.5-flash-lite | emb30 | 4000 | 2 | ontology, tuning method |
| 3.5-flash-lite | emb30 | 16000 | 4 | ontology based data access, ontology evaluation, ontology matching, tuning method |
| 3.5-flash-lite | emb30 | integral | 4 | ontology based data access, ontology evaluation, ontology matching, tuning method |

