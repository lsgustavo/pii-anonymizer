# Fictional condominium test records

`condominium_corpus.py` contains 12 records authored from scratch for this prototype, with 69 identifier annotations and 12 benign operational controls. No resident list, customer document, property export, real credential, or external service was used. Every record is explicitly marked fictional.

The records are English-language plain text, matching the current local model. They are not Portuguese-language or Brazilian-document validation. Phone numbers use the fictional 202-555-01xx range, emails use example domains, identifiers use dummy/test values, and access credentials are intentionally nonfunctional.

## Scenarios and annotated information

| Scenario | Examples of annotated values |
| --- | --- |
| Resident registration | Name, unit, tower, address, email, telephone |
| Visitor log | Visitor/host names, unit, pass, document, plate, date |
| Billing | Owner, unit, account/invoice identifiers, test card, email |
| Maintenance | Tenant, unit, ticket, callback and intercom code |
| Access replacement | Resident, badge/fob identifiers, dummy PIN, parking and locker |
| Parking | Owner, parking allocation, permit, plate and fictional VIN |
| Incident follow-up | Reporter/contact names, unit, phone, obfuscated email |
| Contractor authorization | Contractor/employer, identifier, contact and dummy access code |
| Delivery | Recipient, unit, dummy entry code, visitor ID and obfuscated email |
| Lease update | Tenant, unit/tower, resident ID, dummy SSN fragment and phone |
| Room booking | Resident, unit, reservation identifier, date and email |
| Portal support | Owner, ledger/keycard IDs, documentation IP and example URL |

Markers and offsets reuse the existing annotation helper. Gold annotations are not passed to the detector. Operational controls such as completed inspections or repairs check for unwanted removal of useful information. Annotating units/access identifiers is a conservative project privacy choice for these linked records, not a claim that every unit number is legally sensitive in every context.

## Evaluation and changes

The initial eight-record development split had 29/48 fully covered identifier spans, three partial detections, and 16 complete misses. Fourteen annotated fragments remained exposed inside review candidates. Bounded rules for explicit property identifiers, units/parking/lockers, and building/tower labels increased coverage to 48/48, preserving all eight operational controls.

The first evaluation of the four reserved records covered 20/21 spans. A recipient's name was only partially recognized. A generic role-labeled property-name fallback fixed that escape, yielding 21/21 on these now-known regression records. Because that result informed a correction, the reserved set is no longer an untouched holdout; a future independent evaluation needs new records.

Final regressions cover 69/69 annotated spans and preserve 12/12 marked operational phrases, without rejecting or withholding a record. This small synthetic set does not measure real-world recall, general precision, authorization decisions, or legal compliance. Unknown labels, unlabelled identifiers, unusual names, contextual identification, and arbitrary prose still require review.

The evaluator uses `method="privacy_review"` for this corpus. It performs the same conservative technical scrub without selecting HIPAA-specific review requirements. This is not a determination of which laws apply to a condominium or its data. Default clinical/HHS behavior and the prohibition on automatic release are preserved. The technical category inventory remains an incomplete detection-assistance matrix, not a legal applicability decision.

Evaluator counters previously named `clinical_controls` and `clinical_controls_preserved` are now `content_controls` and `content_controls_preserved` for all corpora. The metric still measures only explicitly marked benign text and is not overall precision.

## Running the tests

From the configured local toolkit directory, with dependencies already available:

```bash
AUDIT_SANDBOX_IMAGE=python:3.12-slim timeout 90s ./bin/run-sandbox \
  /home/lsgustavo/pii-anonymizer-presidio -- \
  env PYTHONPATH=/target/.venv/lib/python3.12/site-packages \
  PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  python evaluate_corpus.py --corpus condominium
```

The same wrapper accepts `--split development` or `--split holdout` after the corpus selector. Use `python -m unittest -v` through that wrapper for all clinical, HHS, and condominium regressions. Output reports counts/case categories without original values or candidates. Do not add real condominium records, credential exports, or evaluation outputs to Git.
