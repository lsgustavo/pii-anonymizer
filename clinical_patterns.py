AGE_WORDS = (
    r"(?:ninety(?:[ -](?:one|two|three|four|five|six|seven|eight|nine))?"
    r"|one[ -]hundred(?:[ -]and)?(?:[ -](?:one|two|three|four|five|six|seven|eight|nine|"
    r"ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
    r"twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)){0,2})"
)
AGE_PATTERN = (
    rf"\b(?:age[d]?[ \t]*[:=]?[ \t]*(?:9\d|1\d{{2}}|{AGE_WORDS})\b|"
    rf"(?:9\d|1\d{{2}}|{AGE_WORDS})[ -]*(?:years?[ -]*old|yrs?[ -]*old|y[./]?[ \t]*o\.?)\b|"
    r"in[ \t]+(?:his|her|their)[ \t]+nineties\b|centenarian\b|"
    r"(?:age|patient|intake(?:[ \t]+shorthand)?)[ \t]*[:=]?[ \t]*(?:9\d|1\d{2})[fm]\b)"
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

HHS_PATTERNS = (
    (
        "PATIENT_INITIALS",
        r"\b(?:patient[ \t]+initials|initials|patient|spouse|mother|father|brother|sister|"
        r"household[ \t]+member|family[ \t]+contact)[ \t]*:[ \t]*"
        r"(?:(?-i:\p{Lu})\.[ \t]*){1,5}",
    ),
    (
        "INITIAL_AND_SURNAME",
        rf"\b(?:(?-i:\p{{Lu}})\.[ \t]*){{1,4}}{NAME_WORD}(?:[ \t]+{NAME_WORD}){{0,3}}\b",
    ),
    (
        "PARTIAL_IDENTIFIER",
        r"\b(?:ssn|social[ \t]+security|account|credit[ \t]+card|card)"
        r"(?:[ \t]+(?:number|no\.?))?[ \t]*"
        r"(?:(?:last[ \t]+(?:four|4)(?:[ \t]+digits)?|ending(?:[ \t]+in)?|"
        r"ends[ \t]+in|suffix)[ \t]*[:#=]?[ \t]*|"
        r"[:#=][ \t]*(?:[*x\u2022-]{2,}[ \t-]*)?)[0-9]{1,4}\b",
    ),
    (
        "LABELED_SHORT_DATE",
        r"\b(?:dob|date[ \t]+of[ \t]+birth|birth[ \t]*date|born|admitted|discharged|"
        r"admission[ \t]+date|discharge[ \t]+date|date[ \t]+of[ \t]+service|"
        r"service[ \t]+date|visit[ \t]+date|appointment[ \t]+date)"
        r"(?:[ \t]*[:=][ \t]*|[ \t]+(?:on|is)[ \t]+|[ \t]+)"
        r"(?:[0-9]{1,4}[/.-][0-9]{1,2}(?:[/.-][0-9]{1,4})?|['’][0-9]{2})\b",
    ),
    (
        "CONTEXTUAL_ROLE",
        r"\b(?:executive[ \t]+vice[ \t]+president|chief[ \t]+(?:executive|financial|medical)"
        r"[ \t]+officer|mayor|governor)[ \t]+(?:of|at)[ \t]+[^.!?\n]{1,100}",
    ),
)
