from clinical_corpus import case


CASES = (
    case("hhs-initials", "review", """FICTIONAL TRAINING RECORD — identity review.
Patient initials: [[NAME|A. B.]]. Spouse: [[NAME|E. F.]].
[[KEEP|No acute distress]]. Routine follow-up arranged.
"""),
    case("hhs-relatives", "review", """FICTIONAL TRAINING RECORD — family contacts.
Mother: [[NAME|I. Quill]]. Brother: [[NAME|O. Vale]].
[[KEEP|Patient education provided]]. Contact details require privacy review.
"""),
    case("hhs-partial-ssn", "review", """FICTIONAL TRAINING RECORD — registration addendum.
SSN ending in [[SSN_FRAGMENT|4321]]. SSN last four: [[SSN_FRAGMENT|6789]].
SSN: ***-**-[[SSN_FRAGMENT|9999]]. These are deliberately incomplete dummy identifiers.
[[KEEP|Administrative review only]].
"""),
    case("hhs-short-dates", "review", """FICTIONAL TRAINING RECORD — date review.
DOB: [[DATE|5/97]]. Discharged on [[DATE|2/3]]. Born [[DATE|'31]].
Clinical ratio: [[KEEP|5/7]]. Dates in this note refer to the fictional individual.
"""),
    case("hhs-written-age", "review", """FICTIONAL TRAINING RECORD — geriatric review.
Age: [[AGE|ninety-four]]. Another note states [[AGE|94-year-old]].
A separate fictional control says [[KEEP|Age: 89]]. Hydration advice reviewed.
"""),
    case("hhs-implied-age", "review", """FICTIONAL TRAINING RECORD — chart reconciliation.
Intake shorthand [[AGE|92F]]; narrative describes someone [[AGE|in her nineties]].
[[KEEP|No new falls]]. Age references require conservative handling.
"""),
    case("hhs-contextual-role", "review", """FICTIONAL TRAINING RECORD — social history.
The fictional patient is the [[CONTEXTUAL_IDENTIFIER|Executive Vice President of Example State University]].
[[KEEP|Chief complaint is mild nausea]]. Reviewed the current supportive care plan.
"""),
    case("hhs-household", "review", """FICTIONAL TRAINING RECORD — household review.
Household member: [[NAME|Q. R.]]. Family contact: [[NAME|S. T.]].
[[KEEP|Lungs clear at rest]]. No real household or person is represented.
"""),
)
