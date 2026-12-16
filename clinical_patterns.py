AGE_WORDS = (
    r"(?:ninety(?:[ -](?:one|two|three|four|five|six|seven|eight|nine))?"
    r"|one[ -]hundred(?:[ -]and)?(?:[ -](?:one|two|three|four|five|six|seven|eight|nine|"
    r"ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
    r"twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)){0,2})"
)
AGE_PATTERN = (
    r"\b(?:age[d]?[ \t]*[:=]?[ \t]*(?:9\d|1\d{2})\b|"
    rf"(?:9\d|1\d{{2}}|{AGE_WORDS})[ -]*(?:years?[ -]*old|yrs?[ -]*old|y[./]?[ \t]*o\.?))\b"
)
ID_LABEL = (
    r"(?:mrn|medical[ \t]+record(?:[ \t]+(?:number|no\.?|id))?|"
    r"chart(?:[ \t]+(?:number|no\.?|id))?|"
    r"(?:patient|subscriber|member|policy|health[ \t]+plan[ \t]+member)[ \t]+(?:id|number|no\.?)|"
    r"insurance(?:[ \t]+(?:member|policy))?(?:[ \t]+(?:id|number|no\.?))?|"
    r"(?:account|claim|prior[ \t]+authorization|authorization|prescription|referral|"
    r"passport|driver'?s?[ \t]+licen[cs]e|medical[ \t]+license|birth[ \t]+certificate|"
    r"certificate|tax|biometric)(?:[ \t]+(?:number|no\.?|id|identifier))?|"
    r"(?:device[ \t]+)?serial(?:[ \t]+(?:number|no\.?|id))?|device[ \t]+id|"
    r"vehicle[ \t]+identification[ \t]+number|vin|(?:license[ \t]+)?plate(?:[ \t]+number)?)"
)
EMAIL_ATOM = r"[a-z0-9!#$%&'*+/=?^_`{|}~-]+"
EMAIL_DOT = r"(?:\.(?=[a-z0-9])|[ \t]*(?:\[dot\]|\(dot\)|\bdot\b)[ \t]*)"
EMAIL_AT = r"[ \t]*(?:@|\[at\]|\(at\)|\bat\b)[ \t]*"
NAME_WORD = r"(?-i:\p{Lu})[\p{L}'’-]*"
ADDITIONAL_PATTERNS = (
    (
        "CLINICAL_IDENTIFIER",
        rf"\b{ID_LABEL}(?:[ \t]*[:#=][ \t]*[a-z0-9][a-z0-9._/-]{{0,63}}\b|"
        r"[ \t]+(?=[a-z0-9._/-]{0,63}[0-9])[a-z0-9][a-z0-9._/-]{0,63}\b)",
    ),
    (
        "OBFUSCATED_EMAIL",
        rf"\b{EMAIL_ATOM}(?:{EMAIL_DOT}{EMAIL_ATOM}){{0,8}}{EMAIL_AT}"
        rf"{EMAIL_ATOM}(?:{EMAIL_DOT}{EMAIL_ATOM}){{1,6}}\b",
    ),
    (
        "LABELED_PERSON",
        r"\b(?:patient|caller|parent|guardian|emergency[ \t]+contact|caregiver|"
        r"spouse|daughter|son|physician|attending)(?:[ \t]*:[ \t]*|[ \t]+)"
        rf"(?:(?:mr|mrs|ms|dr)\.?[ \t]+)?{NAME_WORD}(?:[ \t]+{NAME_WORD}){{0,5}}\b",
    ),
    ("POST_OFFICE_BOX", r"\bP\.?[ \t]*O\.?[ \t]*Box[ \t]+[a-z0-9-]{1,12}\b"),
    ("LABELED_EMPLOYER", r"\b(?:employer|workplace)[ \t]*:[ \t]*[^.;\n]{1,120}"),
    (
        "CONTEXTUAL_IDENTIFIER",
        r"\b(?:the[ \t]+)?(?:only|sole)[ \t]+"
        r"(?!(?:symptom|issue|complaint|finding|concern|side[ \t]+effect|treatment|"
        r"medication|dose|pain|change|problem)\b)"
        r"(?=[^.!?\n]{1,180}\b(?:in|within|across)\b)"
        r"[^.!?\n]{1,180}",
    ),
)
