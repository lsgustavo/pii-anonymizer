import re
from collections import Counter
from dataclasses import dataclass, field
from importlib.metadata import version

from main import Substitutions
from identity_links import AmbiguousIdentity, IdentityLinks
from protection import (
    ProtectionError, ReviewResult, collect_results, component_versions,
    create_analyzer, detector_guard, normalize_text,
)


LABEL_TYPES = {
    "PROPERTY_PERSON": "PERSON", "LABELED_PERSON": "PERSON",
    "PROPERTY_IDENTIFIER": "IDENTIFIER", "RESIDENTIAL_UNIT": "UNIT",
    "PROPERTY_BUILDING": "BUILDING",
}
DIRECT_TYPES = ("EMAIL_ADDRESS", "OBFUSCATED_EMAIL", "PHONE_NUMBER", "PERSON")


def fingerprint(value):
    return "".join(char for char in value.casefold() if char.isalnum())


class ReplacementSession:
    def __init__(self):
        self.core = Substitutions()
        self.values = {}
        self.originals = set()
        self.used = set()

    def replace(self, kind, source, *, identity=None):
        canonical = source.casefold() if kind == "IDENTIFIER" else fingerprint(source)
        if kind == "PHONE_NUMBER" and len(canonical) == 11 and canonical.startswith("1"):
            canonical = canonical[1:]
        key = (kind, identity if identity is not None else canonical)
        source_mark = canonical if kind == "PHONE_NUMBER" else fingerprint(source)
        self.originals.add(source)
        if key not in self.values:
            for _ in range(100):
                candidate = self.generate(kind, source)
                mark = (kind, fingerprint(candidate))
                if fingerprint(candidate) != source_mark and mark not in self.used:
                    self.values[key] = candidate
                    self.used.add(mark)
                    break
            else:
                raise ProtectionError("Replacement space exhausted")
        value = self.values[key]
        if kind == "PHONE_NUMBER":
            prefix = "1" if len(re.sub(r"\D", "", source)) == 11 else ""
            digits = iter(prefix + value)
            return re.sub(r"\d", lambda _: next(digits), source)
        return value

    def generate(self, kind, source):
        fake = self.core.generator
        if kind == "PERSON":
            words = iter(self.core.generate("PERSON", source).split())
            return re.sub(
                r"[^\W\d_]+",
                lambda match: self.core.match_case(match.group(), next(words)),
                source,
            )
        if kind == "EMAIL_ADDRESS":
            return fake.safe_email()
        if kind == "PHONE_NUMBER":
            digits = re.sub(r"\D", "", source)
            if len(digits) not in (10, 11) or (len(digits) == 11 and not digits.startswith("1")):
                raise ProtectionError("Unsupported phone layout for synthetic replacement")
            return "20255501" + f"{fake.random_int(0, 99):02d}"
        if kind == "BUILDING":
            return fake.last_name()
        return "".join(
            str(fake.random_digit()) if char.isdigit()
            else self.core.match_case(char, fake.random_letter()) if char.isalpha()
            else char
            for char in source
        )


@dataclass(frozen=True)
class ReplacementReview:
    review: ReviewResult = field(repr=False)
    replacement_counts: tuple
    known_source_matches: int
    ambiguity_count: int = 0

    @property
    def candidate_text(self):
        return self.review.candidate_text

    @property
    def status(self):
        return self.review.status

    def release(self):
        return self.review.release()

    def summary(self):
        result = self.review.summary()
        result.update({
            "transformation": "fictional_replacements_for_review",
            "replacement_counts": dict(self.replacement_counts),
            "known_source_matches": self.known_source_matches,
            "identity_ambiguities": self.ambiguity_count,
            "identity_scope": "one_document",
            "generated_identifiers_expected": True,
            "independent_privacy_validation_completed": False,
            "full_residual_scan_performed": False,
        })
        return result


def replacement_for(text, start, end, results, session, links):
    source = text[start:end]
    exact = {item.entity_type for item in results if item.start == start and item.end == end}
    for entity, kind in LABEL_TYPES.items():
        if entity not in exact:
            continue
        match = re.fullmatch(r"(.*?[:#=]\s*)(\S(?:.*\S)?)", source)
        if match:
            value = (
                links.person(session, start + match.start(2), end, match[2])
                if kind == "PERSON" else session.replace(kind, match[2])
            )
            return match[1] + value, kind
        session.originals.add(source)
        return "[REDACTED]", "FALLBACK_REDACTION"
    for kind in DIRECT_TYPES:
        if kind in exact:
            canonical = "EMAIL_ADDRESS" if kind == "OBFUSCATED_EMAIL" else kind
            if canonical == "EMAIL_ADDRESS":
                return links.email(session, source), canonical
            if canonical == "PERSON":
                return links.person(session, start, end, source), canonical
            return session.replace(canonical, source), canonical
    session.originals.add(source)
    return "[REDACTED]", "FALLBACK_REDACTION"


def prepare_replacements(text, analyzer=None):
    text = normalize_text(text)
    failed = False
    try:
        with detector_guard():
            analyzer = analyzer if analyzer is not None else create_analyzer()
            if analyzer.log_decision_process:
                raise ProtectionError("Decision tracing must be disabled")
            results = collect_results(text, analyzer)
            links = IdentityLinks(text, results)
            groups = []
            for item in sorted(results, key=lambda entry: (entry.start, entry.end)):
                if groups and item.start < groups[-1][1]:
                    groups[-1] = (groups[-1][0], max(groups[-1][1], item.end))
                else:
                    groups.append((item.start, item.end))
            session = ReplacementSession()
            parts, counts, cursor = [], Counter(), 0
            for start, end in groups:
                replacement, kind = replacement_for(text, start, end, results, session, links)
                parts.extend((text[cursor:start], replacement))
                counts[kind] += 1
                cursor = end
            parts.append(text[cursor:])
            candidate = "".join(parts)
            normalized_candidate = fingerprint(candidate)
            matches = sum(
                bool(re.search(r"(?<!\w)" + re.escape(value) + r"(?!\w)", candidate, re.IGNORECASE))
                if len(fingerprint(value)) < 3 else fingerprint(value) in normalized_candidate
                for value in session.originals
            )
            review = ReviewResult(
                candidate_text="[WITHHELD]" if matches else candidate,
                entity_counts=tuple(sorted(Counter(item.entity_type for item in results).items())),
                method="privacy_review",
                supported_entities=tuple(sorted(analyzer.get_supported_entities(language="en"))),
                residual_counts=(("KNOWN_SOURCE_VALUE", matches),) if matches else (),
                components=component_versions() + (("Faker", version("Faker")),),
                status="blocked_known_source_values" if matches else "requires_review",
            )
    except AmbiguousIdentity:
        review = ReviewResult(
            candidate_text="[WITHHELD]", entity_counts=(), method="privacy_review",
            supported_entities=(), residual_counts=(), components=(),
            status="blocked_ambiguous_identity",
        )
        return ReplacementReview(review, (), 0, ambiguity_count=1)
    except Exception:
        failed = True
    if failed:
        raise ProtectionError("Replacement preparation failed; no candidate was produced") from None
    return ReplacementReview(review, tuple(sorted(counts.items())), matches)
