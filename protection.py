import logging
import unicodedata
from collections import Counter
from contextlib import contextmanager
from dataclasses import dataclass, field
from importlib.metadata import PackageNotFoundError, version
from functools import lru_cache
from threading import RLock

import regex
import spacy
from presidio_analyzer import AnalyzerEngine, RecognizerRegistry, RecognizerResult
from presidio_analyzer import predefined_recognizers as predefined
from presidio_analyzer.nlp_engine import NerModelConfiguration, SpacyNlpEngine
from tldextract import TLDExtract

from clinical_patterns import ADDITIONAL_PATTERNS, AGE_PATTERN, HHS_PATTERNS
from property_patterns import PROPERTY_PATTERNS


MAX_TEXT_LENGTH = 100_000
MODEL = "en_core_web_lg"
POLICY_VERSION = "us-text-review-v4"
PROCESSING_LOCK = RLock()
BUILTIN_RECOGNIZERS = (
    "CreditCardRecognizer", "CryptoRecognizer", "DateRecognizer", "IbanRecognizer",
    "IpRecognizer", "MacAddressRecognizer", "MedicalLicenseRecognizer",
    "PhoneRecognizer", "UrlRecognizer", "UuidRecognizer", "UsBankRecognizer",
    "UsLicenseRecognizer", "UsItinRecognizer", "UsPassportRecognizer",
    "UsSsnRecognizer", "UsMbiRecognizer", "UsNpiRecognizer", "AbaRoutingRecognizer",
    "UsHealthInsuranceMemberIdRecognizer", "UsPriorAuthorizationNumberRecognizer",
    "UsClaimNumberRecognizer", "UsPrescriptionNumberRecognizer",
    "UsReferralNumberRecognizer", "UsProviderTaxIdRecognizer",
)
SUPPLEMENTS = (
    ("NUMERIC_IDENTIFIER", r"(?<!\w)[0-9][0-9 .()+/\-]{3,80}[0-9](?!\w)"),
    ("POSTAL_CODE", r"\b[0-9]{5}(?:-[0-9]{4})?\b"),
    ("CALENDAR_YEAR", r"(?<!\d)(?:18|19|20)\d{2}(?!\d)"),
    ("STREET_ADDRESS", r"\b\d{1,6}\s+(?:[\p{L}\d.'-]+\s+){1,7}(?:street|st|avenue|ave|road|rd|lane|ln|drive|dr|boulevard|blvd|court|ct|way|place|pl)\b(?:\.?\s+(?:apt|unit|suite|#)\s*[\w-]+)?"),
    ("LABELED_IDENTIFIER", r"\b(?:mrn|medical\s+record(?:\s+(?:number|no\.?|id))?|patient\s+id|member\s+id|account\s+(?:number|no\.?|id)|device\s+(?:id|serial)|serial\s+(?:number|no\.?)|vin|license\s+plate|certificate\s+(?:number|id)|biometric\s+id)\s*[:#=]\s*[\w./-]{1,64}"),
    ("AGE_OVER_89", AGE_PATTERN),
) + ADDITIONAL_PATTERNS + HHS_PATTERNS + PROPERTY_PATTERNS

COMMON_REQUIREMENTS = (
    "Inspect free text, rare events, indirect identifiers, attachments, and metadata.",
    "Keep the candidate and its review inside an authorized sensitive-data environment.",
)
SAFE_HARBOR_REQUIREMENTS = (
    "Review all eighteen Safe Harbor categories, including relatives, employers, and household members.",
    "Assess actual knowledge that remaining information could identify a person.",
)
AUTOMATION_COVERAGE = tuple(
    (category, "unsupported" if category in {"biometrics", "facial_images"} else "partial")
    for category in (
        "names", "geography", "dates_and_ages", "telephone", "fax", "email",
        "social_security", "medical_records", "health_plan_ids", "accounts",
        "certificates_and_licenses", "vehicles", "devices", "urls", "ip_addresses",
        "biometrics", "facial_images", "other_unique_identifiers",
    )
)

EXPERT_REQUIREMENTS = (
    "A qualified expert must evaluate the actual dataset and anticipated recipients.",
    "Document reasonably available linkage data, assumptions, methods, and measured residual risk.",
    "The expert must justify that identification risk is very small; no universal numeric threshold is supplied here.",
    "Record dataset scope, transformation version, approved uses, and reassessment conditions.",
)


class ProtectionError(RuntimeError):
    pass


class ReviewRequired(ProtectionError):
    pass


class DetectorLogFilter(logging.Filter):
    failed = False

    def filter(self, record):
        if record.levelno >= logging.WARNING:
            self.failed = True
        return False


@contextmanager
def detector_guard():
    with PROCESSING_LOCK:
        logger = logging.getLogger("presidio-analyzer")
        monitor = DetectorLogFilter()
        previous_level, previous_disabled = logger.level, logger.disabled
        logger.setLevel(logging.WARNING)
        logger.disabled = False
        logger.filters.insert(0, monitor)
        try:
            yield
            if monitor.failed:
                raise ProtectionError("A detector warning prevented candidate preparation")
        finally:
            logger.removeFilter(monitor)
            logger.setLevel(previous_level)
            logger.disabled = previous_disabled


class LocalEmailRecognizer(predefined.EmailRecognizer):
    extractor = TLDExtract(suffix_list_urls=(), cache_dir=None)

    def validate_result(self, pattern_text):
        return bool(self.extractor(pattern_text).fqdn)


class OfflineSpacyNlpEngine(SpacyNlpEngine):
    @staticmethod
    def _download_spacy_model_if_needed(model_name):
        if model_name != MODEL or not spacy.util.is_package(model_name):
            raise ProtectionError("Required local language model is unavailable")


@lru_cache(maxsize=1)
def local_engine():
    mapping = {
        "PERSON": "PERSON", "NORP": "NRP", "FAC": "LOCATION",
        "GPE": "LOCATION", "LOC": "LOCATION", "ORG": "ORGANIZATION",
        "DATE": "DATE_TIME", "TIME": "DATE_TIME",
    }
    ignored = {
        "CARDINAL", "EVENT", "LANGUAGE", "LAW", "MONEY", "ORDINAL",
        "PERCENT", "PRODUCT", "QUANTITY", "WORK_OF_ART",
    }
    engine = OfflineSpacyNlpEngine(
        models=[{"lang_code": "en", "model_name": MODEL}],
        ner_model_configuration=NerModelConfiguration(
            model_to_presidio_entity_mapping=mapping, labels_to_ignore=sorted(ignored),
        ),
    )
    engine.load()
    if set(engine.nlp["en"].get_pipe("ner").labels) - (set(mapping) | ignored):
        raise ProtectionError("The local model has unsupported entity labels")
    return engine


def create_analyzer():
    if not spacy.util.is_package(MODEL):
        raise ProtectionError("Required local language model is unavailable")
    engine = local_engine()
    recognizers = [getattr(predefined, name)() for name in BUILTIN_RECOGNIZERS]
    recognizers.append(LocalEmailRecognizer())
    registry = RecognizerRegistry(recognizers=recognizers, supported_languages=["en"])
    registry.add_nlp_recognizer(engine)
    return AnalyzerEngine(
        registry=registry, nlp_engine=engine, supported_languages=["en"],
        log_decision_process=False, default_score_threshold=0.01,
    )


@dataclass(frozen=True)
class ReviewResult:
    candidate_text: str = field(repr=False)
    entity_counts: tuple
    method: str
    supported_entities: tuple
    residual_counts: tuple
    components: tuple
    policy_version: str = POLICY_VERSION
    status: str = "requires_review"

    def release(self):
        raise ReviewRequired("Automatic release is disabled; qualified review is required")

    def summary(self):
        method_requirements = {
            "safe_harbor": SAFE_HARBOR_REQUIREMENTS,
            "expert_determination": EXPERT_REQUIREMENTS,
            "privacy_review": (),
        }[self.method]
        requirements = COMMON_REQUIREMENTS + method_requirements
        return {
            "status": self.status,
            "requested_method": self.method,
            "compliance_determined": False,
            "policy_version": self.policy_version,
            "entity_counts": dict(self.entity_counts),
            "residual_counts": dict(self.residual_counts),
            "supported_entities": list(self.supported_entities),
            "components": dict(self.components),
            "release_allowed": False,
            "automated_coverage_complete": False,
            "coverage_review": [
                {"category": category, "automation": state, "human_review_required": True}
                for category, state in AUTOMATION_COVERAGE
            ],
            "input_scope": "english_plain_text_only",
            "requirements": list(requirements),
        }


def normalize_text(text):
    if not isinstance(text, str) or not text.strip() or len(text) > MAX_TEXT_LENGTH:
        raise ProtectionError("Input must be nonempty text within the configured length limit")
    text = unicodedata.normalize("NFKC", text)
    if len(text) > MAX_TEXT_LENGTH or any(
        unicodedata.category(char) in {"Cf", "Cs"}
        or (unicodedata.category(char) == "Cc" and char not in "\n\r\t")
        for char in text
    ):
        raise ProtectionError("Unsupported control characters or input size")
    return text


def collect_results(text, analyzer):
    results = list(analyzer.analyze(
        text=text, language="en", score_threshold=0.01, return_decision_process=False,
    ))
    for kind, pattern in SUPPLEMENTS:
        for match in regex.finditer(pattern, text, flags=regex.IGNORECASE, timeout=1):
            results.append(RecognizerResult(kind, match.start(), match.end(), 1.0))
    for result in results:
        if not (0 <= result.start < result.end <= len(text)):
            raise ProtectionError("Detector returned invalid boundaries")
    return results


def redact_results(text, results):
    spans = []
    for result in sorted(results, key=lambda item: (item.start, item.end)):
        if spans and result.start < spans[-1][1]:
            start, end, kinds = spans[-1]
            spans[-1] = (start, max(end, result.end), kinds | {result.entity_type})
        else:
            spans.append((result.start, result.end, {result.entity_type}))
    parts = []
    cursor = 0
    for start, end, kinds in spans:
        parts.append(text[cursor:start])
        parts.append("[AGE_90_PLUS]" if kinds == {"AGE_OVER_89"} else "[REDACTED]")
        cursor = end
    parts.append(text[cursor:])
    return "".join(parts)


def component_versions():
    components = []
    for package in ("presidio-analyzer", "presidio-anonymizer", "spacy", MODEL):
        try:
            components.append((package, version(package)))
        except PackageNotFoundError:
            raise ProtectionError("A required local component is unavailable") from None
    return tuple(components)


def prepare_review(text, analyzer=None, *, method="safe_harbor"):
    if method not in {"safe_harbor", "expert_determination", "privacy_review"}:
        raise ProtectionError("Unsupported review method")
    text = normalize_text(text)
    failed = False
    try:
        with detector_guard():
            analyzer = analyzer if analyzer is not None else create_analyzer()
            if analyzer.log_decision_process:
                raise ProtectionError("Decision tracing must be disabled")
            results = collect_results(text, analyzer)
            candidate = redact_results(text, results)
            residual = collect_results(candidate, analyzer)
            supported = tuple(sorted(analyzer.get_supported_entities(language="en")))
            components = component_versions()
    except Exception:
        failed = True
    if failed:
        raise ProtectionError("Processing failed; no candidate was produced") from None
    counts = tuple(sorted(Counter(item.entity_type for item in results).items()))
    residual_counts = tuple(sorted(Counter(item.entity_type for item in residual).items()))
    return ReviewResult(
        candidate_text=candidate if not residual else "[WITHHELD]",
        entity_counts=counts, method=method, supported_entities=supported,
        residual_counts=residual_counts, components=components,
        status="blocked_residual_identifiers" if residual else "requires_review",
    )
