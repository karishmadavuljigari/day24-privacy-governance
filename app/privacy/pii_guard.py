
from functools import lru_cache

from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig


# 1. Create the Presidio analyzer using our installed English model.
@lru_cache(maxsize=1)
def get_analyzer():
    configuration = {
        "nlp_engine_name": "spacy",
        "models": [
            {
                "lang_code": "en",
                "model_name": "en_core_web_sm",
            }
        ],
    }

    provider = NlpEngineProvider(nlp_configuration=configuration)
    nlp_engine = provider.create_engine()

    analyzer = AnalyzerEngine(
        nlp_engine=nlp_engine,
        supported_languages=["en"],
    )

    # 2. Add explicit regex recognizers for email addresses.
    email_recognizer = PatternRecognizer(
        supported_entity="EMAIL_ADDRESS",
        patterns=[
            Pattern(
                name="email_pattern",
                regex=r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
                score=0.9,
            )
        ],
    )

    # 3. Add a recognizer for phone-like numbers.
    phone_recognizer = PatternRecognizer(
        supported_entity="PHONE_NUMBER",
        patterns=[
            Pattern(
                name="phone_pattern",
                regex=r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)",
                score=0.95,
            )
        ],
    )

    analyzer.registry.add_recognizer(email_recognizer)
    analyzer.registry.add_recognizer(phone_recognizer)

    return analyzer


# 4. Create the anonymizer.
@lru_cache(maxsize=1)
def get_anonymizer():
    return AnonymizerEngine()


# 5. Detect PII and return entity names without exposing matched values.
def detect_pii(text: str) -> list[str]:
    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    results = get_analyzer().analyze(
        text=text,
        language="en",
    )

    return sorted({result.entity_type for result in results})


# 6. Replace detected PII with safe labels.
def mask_pii(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    results = get_analyzer().analyze(
        text=text,
        language="en",
    )
    phone_results = [
        result for result in results
        if result.entity_type == "PHONE_NUMBER"
    ]

    results = [
        result for result in results
        if result.entity_type == "PHONE_NUMBER"
        or not any(
            result.start < phone.end and result.end > phone.start
            for phone in phone_results
        )
    ]

    operators = {
        entity: OperatorConfig("replace", {"new_value": f"[{entity}]"})
        for entity in {result.entity_type for result in results}
    }

    anonymized = get_anonymizer().anonymize(
        text=text,
        analyzer_results=results,
        operators=operators,
    )

    return anonymized.text
