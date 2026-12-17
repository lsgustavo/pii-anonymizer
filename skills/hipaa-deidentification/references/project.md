# Applying the guidance to this project

This reference applies to the `pii-anonymizer` prototype. If the skill is used elsewhere, inspect that project's instructions and source instead of importing these implementation assumptions.

## Read only what the task needs

- `protection.py`: default removal, local recognizer registration, warning/failure handling, normalization, residual scan, and the review result.
- `clinical_patterns.py`: supplemental heuristics and their conservative trade-offs.
- `main.py`: review entrypoint and the separate fictional Faker demonstration.
- `PRIVACY.md`: the current coverage matrix, unsupported formats, and requirements before real use.
- `clinical_corpus.py`, `evaluate_corpus.py`, and `CORPUS.md`: fictional data, gold spans, measured denominators, splits, and interpretation limits.
- `test_protection.py` and `test_clinical_corpus.py`: release-blocking and detection/evaluation regressions.

The source of truth is the current code and evidence. Do not hard-code a test count, recall percentage, registered-entity count, or commit as a permanent fact in advice.

## Invariants for implementation changes

The default produces review material rather than a legal conclusion. Its summary excludes input and candidate text; release remains disabled. Preserve the distinction between the requested review method and a completed determination. Text-only support does not clear attachments, photographs, audio, or metadata.

The project's removal of all detected ZIPs and years is stricter than some Safe Harbor exceptions. Do not describe that conservative choice as a universal legal requirement. Conversely, do not preserve a legally excepted detail without checking the conditions and remaining context.

Only fictitious fixtures are authorized for development validation here. This is a standalone personal prototype with no dependency on an organization-specific audit toolkit. Activate the project's `.venv` and run examples, evaluators, and tests directly from its root:

```bash
source .venv/bin/activate
python -m unittest -v
```

Use locally available dependencies and bounded local processing without external API calls, real credentials, patient/customer data, production systems, or shared services. This skill does not authorize processing real records or disclosing them externally. Follow existing user authorization for separate setup work.

Store no original-to-substitute maps, PHI, candidate outputs, real reports, or evaluation output artifacts in Git. Source-authored fictional fixtures and their annotations are test code, not real clinical evidence. Report implementation improvements separately from security findings; this skill does not request a full security audit or issue creation.

## Interpret the evaluator honestly

Full-span recall measures coverage of annotated alphanumeric source characters; partial coverage is not success. Rejected and withheld cases must not inflate detector recall. Report candidate exposure separately from authorized external disclosure, and measure benign clinical controls separately from recall. Marked controls do not measure overall precision.

A clean second scan shares the first scan's blind spots. No corpus test or favorable percentage enables automatic release. Preserve unknown formats, contextual gaps, and representative-real-corpus evaluation as explicit limitations.
