# Project guidance

Respond in Portuguese and keep explanations concise. Write new code text and simple commit messages in English.

For HIPAA de-identification design, implementation, review, or testing, read [the HIPAA guidance skill](skills/hipaa-deidentification/SKILL.md) and only its relevant references. The skill is technical guidance, not an expert determination or authorization to disclose PHI.

This is a standalone personal prototype. No organization-specific audit toolkit is required. Run examples and tests directly from the project root using the local `.venv` Python. Use fictitious fixtures and bounded local validation, without external API calls, real credentials, production, shared services, or patient/customer data. Preserve release-blocking behavior and do not commit records, candidate outputs, secrets, expert reports, or generated artifacts. Preserve local changes and avoid destructive Git commands.

See `PRIVACY.md` for coverage limits and `CORPUS.md` for synthetic evaluation methodology. Existing user instructions and permissions remain authoritative.
