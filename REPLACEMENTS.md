# Fictional replacements for review

`replacement_review.prepare_replacements(text)` prepares a candidate using the default local detectors, including the condominium patterns. It does not approve a dataset, export a Parquet file, or guarantee absence of sensitive information. Test it only with fictitious records in development.

```bash
cd /home/lsgustavo/pii-anonymizer-presidio
source .venv/bin/activate
python - <<'PY'
from replacement_review import prepare_replacements

text = """Resident: Ada Willow. Unit: 12B. Phone: 202-555-0147.
Email: ada.willow@example.com. Gate PIN: 0000.
Resident: Ada Willow. Unit: 12B. Hallway lighting restored."""
result = prepare_replacements(text)
print(result.candidate_text)
print(result.status)
PY
```

## Supported behavior

- Recognized names use Faker names, retaining simple case and punctuation conventions.
- Emails use example domains. They are consistent for repeated email values but are not automatically linked to the generated person's name.
- US ten-digit phones and their `+1` variants use the fictional 202-555-01xx range, preserving the source punctuation. Unsupported layouts and exhausted replacement space cause failure rather than copying the source. This bounded phone pool is not suitable for assigning unique phone numbers to an entire large dataset.
- Explicitly delimited unit, parking, locker, building, and property-identifier fields retain their labels. Unit/identifier values retain basic character shape; building names use fictional generated surnames.
- Repeated normalized values receive the same substitute within one call. A new call starts a new in-memory map. Original maps are not returned, serialized, or written to disk. This does not promise secure memory erasure.
- Unsupported detected categories or ambiguous overlapping spans are removed rather than passed through. Thus some fields can still become `[REDACTED]`; arbitrary documents are not guaranteed fully realistic replacements.
- Known replaced source values are checked against the candidate. Matches withhold the entire candidate. Failure returns no candidate and no source-bearing error message.

Generated names and other replacements intentionally resemble identifiers. A generic PII rescan would flag them as well, so this mode does not claim a clean independent residual scan. Its metadata explicitly records that independent validation is incomplete and that full residual scanning was not performed. Known-value checks cannot find unknown identifiers, encoded variants, missed aliases, or arbitrary identifying context. Unrecognized text may remain unchanged.

The candidate remains sensitive review material. `release()` still raises `ReviewRequired`. Summaries exclude input, candidates, and original-to-substitute mappings. The existing default removal/review pipeline is unchanged.

## Dataset preparation still needed

Before implementing a Parquet adapter, define input and output schemas, selected text/structured columns, entity-linking needs, row IDs, null/nested/binary handling, batch limits, and the intended data use. Do not copy unknown columns or original identifiers into an output by default. Do not use an original identifier as an allegedly anonymous row ID.

Review cross-row consistency separately: the current per-call mapping does not link one resident across records or columns. Blindly applying it to each cell loses relationships; globally retaining a lookup increases linkage and storage risks. Neither strategy is automatically safe.

Construct a separate output from an explicit allowlist of reviewed fields; keep original data, candidate staging, quarantine, and approved output separate. Inspect metadata, statistics, indexes, partition names, filenames, and error logs as well as visible text. Parquet is a storage format, not an anonymization mechanism. Storage/access controls, appropriate authorization, and independent review of actual representative data remain necessary. No real dataset was accessed or exported by this change.

## Validation

Run `python -m unittest -v` in the activated `.venv`. Regressions cover consistent condominium replacements, reserved phone layout/country-code variants, unsupported categories, overlap removal, known-value retention blocking, unsupported phone failure, per-document scope, summaries, and the existing release prohibition. Passing synthetic tests does not approve real data use.

References: [NANPA fictional-number range](https://nanpa.com/numbering/555-line-numbers) and [Apache Arrow Parquet metadata/statistics APIs](https://arrow.apache.org/docs/python/api/formats.html). The latter describes file structures to inspect, not an anonymization guarantee.
