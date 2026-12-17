# Sensitive text processing

This prototype prepares review candidates. It does not certify de-identification, determine legal applicability, authorize disclosure, or implement a production PHI service. No actual patient or customer data is included in the repository or tests.

## Default behavior

`main.transform(text)` returns a `ReviewResult`, not a string. Its `candidate_text` is sensitive review material, not approved output. Treat both input and candidate as PHI until the appropriate review is complete. `summary()` excludes text and original values; its counts and metadata still belong in the authorized environment. `release()` always raises `ReviewRequired`. There is intentionally no approval Boolean or expert certificate file that enables automatic release.

The default path removes detected values rather than replacing them with realistic identities. It explicitly registers local global and US Presidio recognizers, including Medicare, insurance, claims, prescription, referral, prior authorization, NPI, and routing recognizers that may be disabled by default. NLP supplies names and locations. Runtime summaries list the entities actually registered and component versions. Presence in this list is not proof of detection accuracy.

Supplemental patterns conservatively cover numeric identifiers, ZIP codes, common street-address forms, labeled internal identifiers, calendar years, and some explicit ages over 89. They are heuristics, not complete recognizers for each HIPAA category. Overlapping spans are removed as a union to avoid leaving the remainder of an overlapping identifier visible.

Dates and calendar years that are detected are removed entirely, including years that Safe Harbor may permit. All detected geography and ZIP codes are removed; no Census-based ZIP-prefix exception is used. Unambiguous detected ages over 89 become `[AGE_90_PLUS]`; overlapping detections may remove the age entirely. Written-out ages, dates, unusual addresses, and indirect age clues still require review.

A second scan checks for residual detections. If any remain, the candidate is replaced by `[WITHHELD]`. Reusing the detector cannot find all of its own blind spots: a clean scan never approves release. Any processing exception or Presidio warning blocks candidate preparation. Presidio decision tracing is rejected, and its logger is suppressed during guarded processing. The wrapper serializes processing while sharing one local model to bound concurrent model memory. Missing models cause failure rather than an automatic download. Unsupported control characters are rejected, compatibility characters are normalized, and input length is bounded.

## Safe Harbor review matrix

The eighteen categories also apply to relatives, employers, and household members. Review the entire source and candidate, not just detected spans.

| Category | Automated assistance and remaining review |
| --- | --- |
| Names | PERSON recognizer; aliases, initials, misspellings, relationships, and missed names require review. |
| Geography below state level | LOCATION, common street patterns, ZIP removal; arbitrary address formats and geocodes remain incomplete. State names may also be removed conservatively. |
| Dates and ages over 89 | DATE_TIME, year removal, limited age patterns; indirect dates and unrecognized ages require review. |
| Telephone numbers | PHONE_NUMBER and numeric fallback; obfuscated and verbal numbers require review. |
| Fax numbers | Telephone-like patterns; do not assume every fax format is covered. |
| Email addresses | Local email recognizer; obfuscation and unusual syntax require review. |
| Social Security numbers | US_SSN and numeric fallback; labels and malformed values need review. |
| Medical record numbers | Labeled-ID and numeric fallback patterns; no universal format exists. |
| Health plan beneficiary numbers | US_MBI and US_HEALTH_INSURANCE_MEMBER_ID; insurer-specific formats need review. |
| Account numbers | US_BANK_NUMBER, IBAN_CODE, and labeled/numeric patterns; institution-specific formats need review. |
| Certificate/license numbers | US_DRIVER_LICENSE, MEDICAL_LICENSE, and labeled IDs; other licenses require review. |
| Vehicle identifiers and license plates | Limited VIN/plate labels; general plates and unlabelled VINs are not comprehensively recognized. |
| Device identifiers/serial numbers | MAC_ADDRESS, UUID, and labeled IDs; other device identifiers require review. |
| URLs | URL recognizer; embedded and encoded identifiers require review. |
| IP addresses | IP_ADDRESS recognizer; nonstandard representations require review. |
| Biometric identifiers | Only some textual labels can be removed. Actual fingerprint and voice data are unsupported. |
| Full-face photographs/comparable images | Unsupported; this text-only API cannot inspect images or attachments. |
| Other unique identifying characteristics/codes | Partial numeric, labeled, and UUID assistance. Rare narratives, occupations, events, and combinations require contextual review. |

Safe Harbor also requires absence of actual knowledge that the remaining information could identify a person alone or with other information. This cannot be established by regular expressions or a confidence score. The matrix is a review checklist, not a compliance claim.

## Expert Determination preparation

`main.transform(text, method="expert_determination")` uses the same conservative transformation and returns expert-specific review requirements, rather than requiring Safe Harbor as a second method. It does not perform an Expert Determination or calculate a regulatory risk score.

A person with appropriate statistical/scientific expertise must evaluate the real dataset in its authorized environment, anticipated recipients, reasonably available linkage information, direct and indirect identifiers, rare combinations, and the proposed transformations. The expert must document methods, assumptions, results, and a justification that identification risk is very small. There is no universal HIPAA numeric threshold; a k-anonymity value or a detector's score alone is not a determination.

Keep the expert's documentation outside this repository in the organization's controlled evidence system. It should identify dataset/version scope, transformation policy and component versions, intended recipients and uses, residual-risk assessment, and reassessment conditions. Release authorization and evidence verification need an independently designed and reviewed organizational workflow; they are not implemented by this prototype. Safe Harbor and Expert Determination are alternative methods, not two automated stages or certificates.

## Before handling real sensitive data

1. Establish applicable law, organizational authorization, purpose, and an approved environment. Do not send PHI to this chat, GitHub, external NLP APIs, telemetry, or developer support systems.
2. Use managed access controls, encryption, retention/deletion rules, incident procedures, protected review storage, and appropriate agreements. A local venv and this wrapper do not supply those controls.
3. Enforce network isolation and OS resource limits around processing, protect temporary storage, disable core dumps and logging of text/traceback locals, and assess dependency/model supply-chain controls. Cached model vocabulary and process memory may retain fragments until the process exits; this code does not promise secure memory erasure.
4. Evaluate an authorized representative corpus locally with expert/manual annotations, including misspellings, OCR, Unicode, dates, age inference, addresses, and contextual identifiers. Measure false negatives by category and document limits; synthetic unit tests do not establish real-world recall.
5. Complete the review appropriate to the selected method and obtain organizational release authorization outside this prototype. Safe Harbor requires review of the eighteen categories and the actual-knowledge condition. Expert Determination requires the qualified expert's documented analysis. Consider source/candidate context, metadata, and attachments in the relevant review.

No parser for PDFs, images, audio, document metadata, tables, archives, or encrypted documents is provided. Only English plain text is supported. Names/locations and patterns can miss PII. Input that already contains sensitive narratives remains sensitive even if the second scan reports zero detections. Production suitability and legal de-identification remain unvalidated.

## Synthetic demonstration

The previous format-preserving Faker behavior is available as `main.synthetic_preview(text)` and `python main.py --synthetic-demo`. Use it only with fictitious fixtures. It is not Safe Harbor processing. `python main.py` uses only the built-in fictional text and prints review metadata, not the candidate. Never pass actual sensitive text as a shell argument.

## Validation

Run tests directly from the project root with the local `.venv` Python, using fictitious data and bounded local processing without external API calls. No external audit toolkit is required. The automated tests cover explicit recognizer registration, representative recognizer detections, conservative date/age/address handling, residual blocking, overlap removal, error redaction, model availability, offline operation, and mandatory review. They do not test against real PHI or prove compliance.

## Official references

- [HHS: HIPAA de-identification guidance](https://www.hhs.gov/hipaa/for-professionals/special-topics/de-identification/index.html)
- [Presidio: supported entities](https://presidio.dataprivacystack.org/supported_entities/)

## Synthetic corpus validation

[CORPUS.md](CORPUS.md) describes 24 fictional clinical records, independent span annotations, development/reserved splits, measured escapes, false-positive controls, and remaining limits. Policy `us-text-review-v2` adds general clinical-label, role-name, obfuscated-email, post-office-box, written-age, employer, and narrow contextual-identifier heuristics. These rules extend partial coverage and do not resolve arbitrary contextual re-identification or authorize release.


## HHS-guided technical revision

Reviewed against the official HHS guidance on 2026-12-16, especially section 3.2 (identifier derivatives), section 3.3 (dates and inferred ages), section 3.10 (free text), and section 2 (Expert Determination). Policy `us-text-review-v3` addresses demonstrated technical gaps, not a legal determination.

| Gap found | Technical correction | Remaining limitation |
| --- | --- | --- |
| Patient/household initials and initial-plus-surname forms could remain. | Added bounded initial/name rules, including relationship labels. | Arbitrary aliases, unlabeled initials, misspellings, and coreference remain incomplete. |
| Labeled final SSN digits and masked identifier fragments escaped. | Remove recognized partial-identifier labels and their short numeric values. | Unlabeled, verbal, or encoded fragments require review; keeping final digits is not automatically Safe Harbor. |
| Some abbreviated dates and written/inferred age forms escaped. | Added context-labeled short dates, written age labels, contextual age/sex shorthand, and nineties/centenarian forms. | Ambiguous dates and age inference across multiple records still need review. Years/ZIPs continue to be removed conservatively. |
| A recognizable high-profile role could survive without an exclusivity keyword. | Added limited role-and-institution patterns. | No general contextual-identifiability or actual-knowledge algorithm is supplied. |
| Expert-method metadata imposed the Safe Harbor checklist as a second method. | Separate common review tasks from method-specific requirements. | No expert analysis, risk threshold, or authentic report verification is implemented. |
| A clean rescan summary did not show per-category automation limits. | Return all eighteen category statuses, each requiring human review; biometrics/images are unsupported. | This inventory is not category completeness or release approval. |

The category inventory is a technical assistance matrix for both routes, not an assertion that an Expert Determination must implement Safe Harbor. `requirements` expresses only the selected route's requirements. `automated_coverage_complete`, `compliance_determined`, and `release_allowed` remain false.

Eight new, directed, fictional notes in `hhs_cases.py` contain 17 annotations and eight benign clinical controls. Baseline v2 fully covered 5/17 annotations, partially covered three, missed nine, and exposed 12 annotated fragments in review material. V3 covers 17/17 on this regression set and preserves all eight marked controls. This was a defect-driven set used to develop fixes, not a new independent holdout benchmark. The prior 24-note corpus remains a separate regression suite.

Review by people still needs to establish applicability, understand local identifier formats, inspect unsupported media/metadata, evaluate unusual narratives and actual knowledge for Safe Harbor, or obtain the appropriate expert analysis for Expert Determination. Neither these tests nor the new metadata establish production readiness or authorize real disclosure.

## Other personal-data domains

`method="privacy_review"` selects generic review requirements without assuming Safe Harbor or Expert Determination applies. It retains conservative removal, incomplete-coverage metadata, and release blocking. Policy `us-text-review-v4` adds property-management label heuristics described in [CONDOMINIUM.md](CONDOMINIUM.md). The condominium fixtures are synthetic English text, not a validation for other languages, document formats, or jurisdictions.
