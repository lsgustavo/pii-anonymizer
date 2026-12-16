# Safe Harbor decisions

Source: HHS guidance, sections "The De-identification Standard" and "Guidance on Satisfying the Safe Harbor Method," especially questions 3.1–3.10. Reviewed 2026-12-16.

[Official guidance](https://www.hhs.gov/hipaa/for-professionals/special-topics/de-identification/index.html)

## Category checklist

Evaluate these identifiers of the individual and, as specified by the rule, relatives, employers, and household members. Check narrative mentions as well as structured fields. Detection gaps must remain visible in the coverage assessment.

| Category | Decision that matters for implementation |
| --- | --- |
| Names | Include initials and identifiable derivatives; consider aliases and relationship mentions. Do not universally claim that every provider name must be removed; distinguish the applicable rule from a stricter local removal policy. |
| Geography smaller than a state | Include street, city, county, precinct, ZIP, and equivalent geocodes. State-level information is not categorically excluded by this item, but context still matters. |
| Dates and ages over 89 | Remove date detail more specific than year when directly related to the individual; address explicit and inferred ages over 89 and age-revealing date elements, including years. |
| Telephone numbers | Cover alternate notation, extensions, and dictated forms. |
| Fax numbers | Do not assume one generic phone pattern finds every fax. |
| Email addresses | Include obfuscation and unusual forms; assess remaining identifiers in addresses. |
| Social Security numbers | Masking to the final four digits is not sufficient for Safe Harbor. |
| Medical record numbers | Formats and abbreviations are institution-specific. |
| Health plan beneficiary numbers | Include Medicare and insurer-specific identifiers. |
| Account numbers | Consider bank, billing, and other account identifiers. |
| Certificate/license numbers | Coverage is not limited to one jurisdiction or driver's licenses. |
| Vehicle identifiers/serial numbers | Include license plates and VINs. |
| Device identifiers/serial numbers | Include identifiers outside common network-address formats. |
| URLs | Paths and parameters may themselves identify someone. |
| IP addresses | Include supported address families and representations. |
| Biometric identifiers | Textual references are not a substitute for inspecting actual fingerprint or voice data. |
| Full-face photographs/comparable images | A text-only pipeline cannot verify this category. |
| Other unique identifying numbers, characteristics, or codes | Examine unusual occupations, events, relationships, and rare narrative combinations; consider the permitted re-identification-code provisions separately. |

## Nuances that change a decision

- Safe Harbor also requires the covered entity not to have actual knowledge that remaining information can identify the subject alone or combined with other information. Passing the category checklist does not automate this judgment.
- A ZIP-code exception permits an initial three-digit prefix only under the applicable current publicly available Census population conditions: combined population above 20,000, otherwise `000`. Do not reuse the guidance's historical restricted-prefix list as current evidence. If that evidence is unavailable, the prototype can remove the ZIP entirely.
- Year-only dates may be permitted, but combinations of birth/service years can expose ages over 89. The allowed aggregation is age 90 or older. Generalizing one age field while leaving an age-revealing birth year is insufficient.
- Retaining patient initials or final SSN digits does not satisfy removal of those identifiers. Date shifting or format-preserving replacements alone should not be labeled Safe Harbor.
- Ambiguous contextual geography is not automatically a patient's address. A conservative implementation may remove more than the legal minimum; explain that utility trade-off.
- Review identifiers embedded in free text and document which local abbreviations or derived fields represent identifiers. Regex patterns cannot supply that institutional knowledge.

## Re-identification codes

Under the cited section 164.514(c) provisions, a permitted code must meet derivation and non-disclosure conditions. Do not assume that hashing patient information or retaining a reversible Faker lookup meets those conditions. The HHS guidance separately discusses expert-evaluated PHI-derived codes under Expert Determination. Protect any permitted mechanism and keep it outside released data and this repository.

## Review outcome

Describe the transformation as assistance or a candidate while coverage, actual-knowledge assessment, unsupported media, or review evidence is incomplete. List the concrete gaps. Do not create an automatic "Safe Harbor approved" flag merely because a scanner found nothing.
