# Expert Determination preparation

Source: HHS guidance, "Guidance on Satisfying the Expert Determination Method," questions 2.2–2.9 and its discussion of the scientific/statistical workflow. Reviewed 2026-12-16.

[Official guidance](https://www.hhs.gov/hipaa/for-professionals/special-topics/de-identification/index.html)

## What the method requires

A person with appropriate knowledge and experience in accepted statistical/scientific de-identification principles must assess whether identification risk is very small for the anticipated recipient, considering the information alone and with reasonably available other information. The person must document the analysis methods and results supporting that determination.

HHS does not prescribe a particular professional degree, a universal numeric risk cutoff, or one mandatory algorithm. Do not invent a credential requirement, calculate a number from detector recall, or equate a chosen k-anonymity value with this determination. A skill or automated review cannot substitute for the expert's assessment.

## Useful preparation work

Within the authorized environment, help organize:

- Dataset scope, population, data provenance, formats, exclusions, and transformations, including policy/model/software versions.
- Intended recipients, uses, access conditions, reasonably available linkage data, and relevant previously released versions or companion datasets.
- Direct identifiers, quasi-identifiers, rare values/combinations, temporal patterns, and narrative characteristics. Distinguish sample uniqueness from uniqueness in an appropriate population.
- Risk factors such as replicability, source availability, distinguishability, and opportunities for linking information to identities.
- Proposed suppression/generalization or other mitigation choices and their impact on utility.
- Actual expert-selected analysis, assumptions, data sources, uncertainty, results, and the basis for judging risk very small.
- Scope of the determination, any conditions on use or recipients, and appropriate triggers for reassessment as data or the environment changes. Do not invent a statutory expiration date.

These are evidence topics, not a claim that every listed metric is legally mandated. Let the qualified expert select appropriate methods. Do not query public sources with patient facts or attempt to identify real people to demonstrate linkage.

## What synthetic tests establish

Annotated synthetic text can demonstrate detector behavior, regression coverage, and specific algorithmic errors. It cannot establish population frequencies, recipient linkage capabilities, the statistical representativeness of clinical data, or a very-small-risk determination for a real dataset. A fresh evaluation split helps test the code; it is not independent expert review.

Treat correlated output releases as part of the risk context. Individually coarse outputs may reveal additional detail when combined. Fake names, shifted dates, hashes, or generalized attributes require the same careful interpretation rather than an automatic exemption.

## Evidence and release

Keep real datasets and any expert documentation in the organization's authorized evidence system, outside Git and this chat. A report should identify its expert, scope, analysis, conclusions, assumptions, and applicable conditions; a filename or Boolean saying "approved" is not substantive evidence. This project does not implement report authenticity verification or a production authorization service.

For implementation requests, complete technical preparation and tests, state that expert determination remains outstanding, and keep existing release controls in place. Do not fabricate a report or silently turn off those controls to make a demonstration look complete.
