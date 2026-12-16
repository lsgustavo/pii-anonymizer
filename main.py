import re

from faker import Faker
from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.predefined_recognizers import EmailRecognizer
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig
from tldextract import TLDExtract


class LocalEmailRecognizer(EmailRecognizer):
    extractor = TLDExtract(suffix_list_urls=(), cache_dir=None)

    def validate_result(self, pattern_text):
        return bool(self.extractor(pattern_text).fqdn)


def create_analyzer():
    analyzer = AnalyzerEngine()
    analyzer.registry.remove_recognizer("EmailRecognizer")
    analyzer.registry.add_recognizer(LocalEmailRecognizer())
    return analyzer


class Substitutions:
    def __init__(self):
        self.generator = Faker("en_US")
        self.values = {}
        self.used = {}

    def replace(self, kind, value):
        key = re.sub(r"\D", "", value) if kind == "PHONE_NUMBER" else value.casefold()
        entries = self.values.setdefault(kind, {})
        used = self.used.setdefault(kind, set())
        if key not in entries:
            for _ in range(100):
                candidate = self.generate(kind, value)
                candidate_key = candidate.casefold()
                if candidate_key != key and candidate_key not in used:
                    entries[key] = candidate
                    used.add(candidate_key)
                    break
            else:
                raise ValueError("Unable to generate a distinct replacement")

        replacement = entries[key]
        if kind == "PHONE_NUMBER":
            digits = iter(replacement)
            return re.sub(r"\d", lambda _: next(digits), value)
        if kind == "PERSON":
            words = iter(replacement.split())
            return re.sub(
                r"[^\W\d_]+",
                lambda match: self.match_case(match.group(), next(words)),
                value,
            )
        return replacement

    def generate(self, kind, value):
        if kind == "PHONE_NUMBER":
            original = re.sub(r"\D", "", value)
            digits = list(self.generator.numerify("#" * len(original)))
            offset = 1 if len(digits) == 11 and original.startswith("1") else 0
            if len(digits) - offset == 10:
                if offset:
                    digits[0] = "1"
                for index in (offset, offset + 3):
                    digits[index] = str(self.generator.random_int(min=2, max=9))
            return "".join(digits)
        if kind == "EMAIL_ADDRESS":
            local = value.rsplit("@", 1)[0]
            local = re.sub(
                r"[A-Za-z0-9]",
                lambda match: (
                    str(self.generator.random_digit())
                    if match.group().isdigit()
                    else self.match_case(match.group(), self.generator.random_letter())
                ),
                local,
            )
            domain = self.generator.safe_email().rsplit("@", 1)[1]
            return f"{local}@{domain}"
        words = re.findall(r"[^\W\d_]+", value)
        titles = {"mr", "mrs", "ms", "dr", "prof", "sir", "jr", "sr"}
        return " ".join(
            word.casefold()
            if word.casefold() in titles
            else (
                re.sub(r"[^\w]", "", self.generator.last_name())
                if index == len(words) - 1
                else re.sub(r"[^\w]", "", self.generator.first_name())
            ).lower()
            for index, word in enumerate(words)
        )

    @staticmethod
    def match_case(source, replacement):
        if source.isupper():
            return replacement.upper()
        if source.islower():
            return replacement.lower()
        return replacement.capitalize()


def transform(text, analyzer=None):
    analyzer = analyzer if analyzer is not None else create_analyzer()
    results = analyzer.analyze(text=text, language="en")
    substitutions = Substitutions()
    operators = {
        kind: OperatorConfig(
            "custom", {"lambda": lambda value, kind=kind: substitutions.replace(kind, value)}
        )
        for kind in ("PERSON", "PHONE_NUMBER", "EMAIL_ADDRESS")
    }
    operators["DEFAULT"] = OperatorConfig("replace", {"new_value": "<REDACTED>"})
    return AnonymizerEngine().anonymize(
        text=text, analyzer_results=results, operators=operators
    ).text


def main():
    text = (
        "His name is Mr. Jones and his phone number is 212-555-5555. "
        "Mr. Jones can also be reached at (212) 555-5555. "
        "His email is jones@example.com; write to jones@example.com."
    )
    print("Transformed text:", transform(text))


if __name__ == "__main__":
    main()
