# Project guidance

Respond in Portuguese and keep explanations concise. Write new code text and simple commit messages in English.

For HIPAA de-identification design, implementation, review, or testing, read [the HIPAA guidance skill](skills/hipaa-deidentification/SKILL.md) and only its relevant references. The skill is technical guidance, not an expert determination or authorization to disclose PHI.

Run target code, tests, builds, parsers, browsers, and fixtures only through the configured shared toolkit's `./bin/run-sandbox /absolute/path/to/repository -- <command>`. Use synthetic data and bounded local validation with no network, real credentials, production, shared services, or patient/customer data. Preserve release-blocking behavior and do not commit records, candidate outputs, secrets, expert reports, or generated artifacts. Preserve local changes and avoid destructive Git commands.

See `PRIVACY.md` for coverage limits and `CORPUS.md` for synthetic evaluation methodology. Existing user instructions and permissions remain authoritative.
