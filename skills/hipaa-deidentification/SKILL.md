---
name: hipaa-deidentification
description: Apply official HHS HIPAA de-identification guidance when designing, reviewing, or testing Presidio pipelines, Safe Harbor coverage, or Expert Determination preparation. Supports technical implementation and evidence review; does not perform an expert determination or authorize PHI disclosure.
---

# HIPAA de-identification guidance

Use the HHS guidance to distinguish implementable transformations from conclusions requiring qualified review. Help improve the prototype without presenting a detector, a passing test suite, or this skill as a HIPAA certification.

## Authority and scope

Primary source: [HHS, Guidance Regarding Methods for De-identification of PHI](https://www.hhs.gov/hipaa/for-professionals/special-topics/de-identification/index.html), reviewed on 2026-12-16. This skill paraphrases the guidance; the authoritative source controls legal interpretation. Recheck the relevant official section before a consequential legal conclusion or a change to a legal exception. If unavailable, state that verification is incomplete and continue independently authorized technical work without inventing an updated rule.

HIPAA applicability depends on the holder, role, and information. Do not classify every sensitive datum in every US context as HIPAA PHI or treat HIPAA as a complete statement of US privacy law. Identify material missing context without delaying ordinary synthetic implementation or tests.

Safe Harbor and Expert Determination are alternative methods. Both can leave some re-identification risk; neither requires or establishes zero risk. Document what the implementation does separately from whether a legal de-identification standard is satisfied.

## Route the task

- For removal rules, dates, ages, geographic exceptions, identifiers, or narrative review, read [Safe Harbor decisions](references/safe-harbor.md).
- For risk analysis, statistical claims, qualified review, linked datasets, or release evidence, read [Expert Determination preparation](references/expert-determination.md).
- For this repository's implementation, corpus metrics, and execution constraints, read [Project application](references/project.md). Verify the current source rather than relying on the reference as a live inventory.

## Working procedure

1. Establish the requested method, data format, intended use, and recipient context to the extent the task requires. An unclear method means technical preparation, not permission to certify or disclose data.
2. Map the relevant identifier categories to actual detection, transformation, tests, and gaps. Include relatives, employers, household members, and unstructured context. Registered recognizers are capabilities, not proven coverage.
3. Separate HHS requirements, stricter local choices, implementation heuristics, and facts requiring external evidence. For example, removing all detected years is a conservative project choice; preserving a ZIP prefix needs the applicable evidence.
4. Implement and test the authorized changes using fictitious annotated examples. Check partial escapes, complete misses, overlap handling, normalization, blocked/rejected inputs, and preservation of useful clinical content. Keep evaluation data independent of the detector.
5. Report measured denominators, excluded inputs, per-category gaps, and over-redaction limits. Do not turn synthetic recall, a clean rescan, a confidence score, or a k-value into a compliance or re-identification-risk claim.
6. Preserve review and release controls. State which technical work is complete and which human assessment or organizational evidence remains. Complete authorized code, documentation, and regression work even when a release conclusion cannot be made.

## Boundaries

This skill supplies no authorization to access real PHI, contact external services with records, approve release, create credentials, or modify production. Follow the project's actual permissions and execution policy. Use synthetic fixtures in this prototype's development and validation. Do not request patient records in chat or commit records, candidates, original-to-substitute maps, or expert reports to Git.

Faker substitutions and pseudonyms do not establish de-identification. A second pass with the same detector shares its blind spots. Text-only processing cannot clear photographs, voice/fingerprint material, attachments, or hidden document metadata. The remaining narrative can identify someone even when every recognized identifier was removed.

When discussing results, lead with the implemented behavior and validation, then name the specific remaining limitation. Cite the relevant HHS section near substantive legal claims. Do not invent an expert, a determination, a universal risk threshold, or an approval artifact.
