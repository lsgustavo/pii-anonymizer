**pii-anonymizer** é um projeto de estudos e prototipagem voltado para identificar e anonimizar informações pessoalmente identificáveis (PII) — como nomes, e-mails, telefones e documentos — em textos, utilizando a ferramenta open-source Presidio.

## Sensitive-data review

The default pipeline now removes detected identifiers and returns a review candidate with release disabled. It does not certify HIPAA de-identification or production readiness. See [PRIVACY.md](PRIVACY.md) for Safe Harbor coverage, Expert Determination prerequisites, API changes, limitations, and validation requirements.

Use Python 3.12 and the local `.venv`. Dependencies are declared in `requirements.txt`; the English `en_core_web_lg` model must be installed separately. The current validated model version is 3.8.0. The default analyzer requires a locally installed model and never downloads it during processing.

`python main.py` demonstrates review metadata with fictional text. `python main.py --synthetic-demo` explicitly selects the Faker demonstration. Both commands, and tests, must be run through the configured `bin/run-sandbox` as required by the project instructions. Do not include real sensitive data or review evidence in Git.

## Clinical regression fixtures

See [CORPUS.md](CORPUS.md) for the 24 fully fictional annotated records, evaluation methodology, measured corrections, and sandbox commands. The evaluator reports detector misses separately from blocked/rejected records and checks preservation of marked clinical phrases. Passing this synthetic corpus does not establish real-world accuracy or legal compliance.

## HIPAA guidance skill

[hipaa-deidentification](skills/hipaa-deidentification/SKILL.md) provides reusable agent guidance based on the official HHS document. It routes Safe Harbor rules, Expert Determination preparation, and project-specific validation through focused references. It does not perform an expert determination or authorize PHI disclosure. `AGENTS.md` points project work to this guidance when relevant.

## Condominium regression fixtures

[CONDOMINIUM.md](CONDOMINIUM.md) describes 12 fictional English-language property-management records covering residents, visitors, billing, maintenance, parking, access, delivery, and support. Select them with `python evaluate_corpus.py --corpus condominium` through the same sandbox wrapper. This corpus uses generic privacy review without assuming HIPAA applicability. Clinical and HHS corpora remain available separately.
