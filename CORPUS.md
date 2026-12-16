# Synthetic clinical regression corpus

All 24 records in `clinical_corpus.py` were written from scratch for this repository. None is copied from a patient record, customer document, dataset, or external service. Names and narratives are fictional; contact domains are example domains and phone fixtures use the fictional 202-555-01xx range. Invalid dummy identifiers and published test-format values are intentional. Real places serve only as location-detection fixtures, without a connection to a real person.

The records cover primary care, cardiology, geriatrics, telephone triage, oncology, emergency care, device follow-up, counseling, pediatrics, billing, travel, rehabilitation, community visits, orthopedics, and referral coordination. They are short test notes, not validated representations of a clinical population.

## Annotations and split

A small markup parser separates independently authored gold identifier spans from plain input text. `[[NAME|Ada Example]]` becomes `Ada Example` plus an offset annotation. `[[KEEP|Lungs clear at rest]]` marks a benign clinical control. The detector never receives annotation markup, gold values, or case IDs.

Sixteen development records contain 94 identifier annotations. Eight records were reserved until after the first detector corrections: seven valid records contain 39 annotations, and one intentionally rejected record contains four annotations and an invisible character. The complete corpus has 137 identifier annotations, of which 133 are evaluated for detector recall and four are excluded because input is rejected. Each record has one clinical control; 23 controls are evaluated after rejection of one input.

The reserved records were not used to select the first corrections. They are hand-authored by the same author and draw on related templates, so this is not an independent, statistically representative benchmark. Once evaluated they become regression fixtures; future development needs fresh unseen cases.

## Metrics

`evaluate_corpus.py` prints counts and case/category diagnostics, without input text, original identifiers, or candidates. It accepts only a fixed corpus split, not paths to real documents. Output includes the policy and installed component versions. Keep execution inside the project's sandbox.

- Full-span recall requires coverage of every alphanumeric character of an annotated identifier. Punctuation and whitespace do not affect this count. Any uncovered alphanumeric character makes the result partial or missed. This deliberately strict span metric is not a semantic or legal privacy determination.
- Rejected inputs and withheld candidates are reported separately. Neither is counted as a detection success. A miss in a withheld candidate remains a detector miss, even though no candidate is exposed.
- Exposed annotations count partial or missed source spans when processing returns a review candidate. This is potential exposure inside review material, not an authorized external release. Release remains disabled.
- Preserved clinical controls measure over-redaction only on explicitly marked phrases. They do not establish overall precision or prove that all useful clinical information survives.
- A normalization that changes text length aborts evaluation instead of silently applying invalid offsets. Expected and unexpected input rejection/acceptance are distinguished.

## Measured development results

The baseline was measured on the same 16 development records before changing the detectors, using policy `us-text-review-v1` at commit `a1a44bf`. A non-identifying `Mr.` title was excluded from a name annotation before recording this baseline.

| Development measure | Before corrections | After corrections |
| --- | ---: | ---: |
| Fully covered identifier spans | 79 / 94 | 94 / 94 |
| Full-span recall | 84.04% | 100% |
| Partially covered spans | 7 | 0 |
| Completely missed spans | 8 | 0 |
| Exposed annotations in review candidates | 13 | 0 |
| Preserved marked clinical phrases | 16 / 16 | 16 / 16 |

The initial reserved-set evaluation covered 39 / 39 spans, preserved 7 / 7 marked clinical phrases, and rejected the one invisible-character record as expected. Final regression tests verify the same coverage after two additional false-positive corrections.

These percentages describe only this fixed synthetic corpus. They are not an estimate of real-world recall, HIPAA compliance, Expert Determination, or the probability of re-identification.

## Corrections and regressions

Development failures included an uppercase patient surname, an age written with hyphens, labeled MRN/chart/authorization/passport/license/member identifiers, device serial numbers, an employer, obfuscated emails, and an explicit unique-occupation description. Fixes recognize classes of forms rather than literal fixture names or identifiers.

Additional rules handle clinical label variants, role-labeled capitalized names, post-office boxes, spoken/bracketed email separators, several written age forms, and narrow exclusivity descriptions. Unlabeled arbitrary names, identifiers without recognizable structure, encrypted values, OCR corruption, and unrestricted contextual inference remain incomplete.

Negative-control tests found and corrected unnecessary removal of `Insurance reviewed` and a statement about the only symptom being nausea. Delimiter-free clinical identifiers now require a digit; explicitly delimited identifiers may still be alphabetic. Contextual heuristics exclude a limited set of common clinical phrases. These choices have trade-offs: label-free alphabetic IDs and unrecognized contextual identifiers may still escape, and other false positives remain possible.

Regression tests also check gold-offset integrity, split membership, expected input rejection, metric handling of partial detection, blocked candidates not inflating recall, absence of fixture values in evaluation summaries, clinical controls, and offline execution. Existing privacy/release-blocking and Faker tests remain in the suite.

## Reproducing the checks

From the local security toolkit directory, using the installed project dependencies:

```bash
AUDIT_SANDBOX_IMAGE=python:3.12-slim timeout 90s ./bin/run-sandbox \
  /home/lsgustavo/pii-anonymizer-presidio -- \
  env PYTHONPATH=/target/.venv/lib/python3.12/site-packages \
  PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  python evaluate_corpus.py --split all
```

Use the same wrapper with `python -m unittest -v` for the full regression suite. Dependencies and the local English model must already be available; the processing test has no network access. Do not add real records or evaluation outputs to Git. A separate authorized representative-corpus validation and qualified review are still required before any real disclosure.


## HHS-directed regressions

`hhs_cases.py` adds eight separate fictional notes focused on initials and relatives, partial SSNs, short dates, older-age variants, and a potentially identifying role. It contains 17 identifier annotations and eight clinical controls. This defect-driven set was used to develop corrections; it is not a fresh independent holdout. V2 baseline coverage was 5/17, with three partial detections and nine complete misses; V3 covers 17/17 with all eight controls preserved. See `PRIVACY.md` for the corresponding gaps and human-review requirements.

Use `python evaluate_corpus.py --corpus hhs` through the same sandbox wrapper to reproduce this measurement. The existing `--split` option applies only to the original clinical corpus. Corpus names and policy versions distinguish the two sets in output. A clean result in either set still cannot enable release.
