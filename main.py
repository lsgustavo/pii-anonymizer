from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine


def main():
    text = "His name is Mr. Jones and his phone number is 212-555-5555"
    analyzer = AnalyzerEngine()
    results = analyzer.analyze(text=text, language="en")
    print("Detected entities:", results)

    anonymizer = AnonymizerEngine()
    anonymized = anonymizer.anonymize(text=text, analyzer_results=results)
    print("Anonymized text:", anonymized.text)


if __name__ == "__main__":
    main()
