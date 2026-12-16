PROPERTY_LABEL = (
    r"(?:resident|owner|tenant|visitor|contractor|badge|fob|keycard|access|gate|"
    r"intercom|entry|permit|reservation|ticket|ledger|invoice)"
    r"[ \t]+(?:id|number|code|pin|pass|token)"
)
PROPERTY_PATTERNS = (
    (
        "PROPERTY_IDENTIFIER",
        rf"\b{PROPERTY_LABEL}(?:[ \t]*[:#=][ \t]*[a-z0-9][a-z0-9._/-]{{0,63}}\b|"
        r"[ \t]+(?=[a-z0-9._/-]{0,63}[0-9])[a-z0-9][a-z0-9._/-]{0,63}\b)",
    ),
    (
        "RESIDENTIAL_UNIT",
        r"\b(?:unit|apartment|apt\.?|suite|parking[ \t]+(?:space|spot)|storage[ \t]+locker)"
        r"(?:[ \t]*[:#=][ \t]*|[ \t]+)[a-z]{0,3}[-/]?[0-9]{1,5}[a-z]?\b",
    ),
    (
        "PROPERTY_BUILDING",
        r"\b(?:building|tower)[ \t]*[:#=][ \t]*[a-z0-9][a-z0-9 -]{0,40}\b",
    ),
)

PROPERTY_PATTERNS += (
    (
        "PROPERTY_PERSON",
        r"\b(?:resident|owner|tenant|visitor|contractor|host|recipient|reporter|complainant|"
        r"authorized[ \t]+contact)[ \t]*:[ \t]*"
        r"(?-i:\p{Lu})[\p{L}'’-]*(?:[ \t]+(?-i:\p{Lu})[\p{L}'’-]*){0,5}\b",
    ),
)
