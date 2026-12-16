import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Annotation:
    category: str
    start: int
    end: int


@dataclass(frozen=True)
class ClinicalCase:
    case_id: str
    split: str
    text: str
    annotations: tuple
    controls: tuple


def case(case_id, split, marked_text):
    parts, annotations, controls = [], [], []
    cursor = 0
    for match in re.finditer(r"\[\[([A-Z_]+)\|(.*?)\]\]", marked_text, re.DOTALL):
        parts.append(marked_text[cursor:match.start()])
        start = sum(map(len, parts))
        parts.append(match.group(2))
        entry = Annotation(match.group(1), start, start + len(match.group(2)))
        (controls if entry.category == "KEEP" else annotations).append(entry)
        cursor = match.end()
    parts.append(marked_text[cursor:])
    return ClinicalCase(case_id, split, "".join(parts), tuple(annotations), tuple(controls))


EXPECTED_REJECTIONS = frozenset({"holdout-privacy-24"})

CASES = (
    case("primary-01", "development", """FICTIONAL TRAINING RECORD — primary care.
Patient: [[NAME|Elena Marlowe]]. DOB: [[DATE|03/14/1982]]. MRN: [[RECORD_ID|DEMO-AX17]].
Lives at [[ADDRESS|123 Example Street Apt 4]], [[LOCATION|Boston]], MA [[ZIP|02139]].
Phone: [[PHONE|202-555-0147]]. Email: [[EMAIL|elena.marlowe@example.com]].
Reports intermittent wheeze after exercise. [[KEEP|Lungs clear at rest]]. Continue the existing inhaler and arrange a routine review.
"""),
    case("cardiology-02", "development", """FICTIONAL TRAINING RECORD — cardiology follow-up.
Mr. [[NAME|Rowan Quill]] attended with his spouse, [[NAME|Mira Quill]].
Contact phone [[PHONE|(202) 555-0118]]; fax [[FAX|202.555.0122]].
Medicare beneficiary identifier: [[MEDICARE|1EG4-TE5-MK73]].
Visit date [[DATE|March 14, 2026]]. [[KEEP|No chest pain or syncope]]. Medication reconciliation completed; no changes today.
"""),
    case("geriatrics-03", "development", """FICTIONAL TRAINING RECORD — home assessment.
[[NAME|Hazel Wren]] is [[AGE|ninety-five-year-old]] and lives with a caregiver.
Date of birth: [[DATE|1930-02-09]]. Home [[ADDRESS|88 Fiction Avenue Unit 3]].
Medical record number [[RECORD_ID|DEMO-GER-A7]]; daughter phone [[PHONE|+1 (202) 555-0133]].
[[KEEP|Uses a walker indoors]]. Reviewed fall prevention and hydration; no injury reported.
"""),
    case("triage-04", "development", """FICTIONAL TRAINING RECORD — telephone triage.
Caller: [[NAME|Tessa Vale]]. Callback recorded as [[PHONE|202 555 0152 ext 42]].
Email dictated as [[EMAIL|tessa dot vale at example dot com]].
Chart no. [[RECORD_ID|DEMO-TRI-82]]. [[KEEP|No fever, dyspnea, or chest pain]].
Symptoms improved after rest. Provided routine follow-up instructions and return precautions.
"""),
    case("oncology-05", "development", """FICTIONAL TRAINING RECORD — infusion review.
Patient [[NAME|Nolan Ashwick]], account number: [[ACCOUNT|DEMO-ACCT-19]].
Insurance member ID [[INSURANCE|DEMOINS83472]]; prior authorization number [[AUTHORIZATION|PA-DEMO-8321]].
Employer: [[EMPLOYER|Example Orchard Works]]. Email [[EMAIL|nolan.ashwick@example.org]].
[[KEEP|Mild nausea without vomiting]]. Tolerating oral fluids; nursing team reviewed supportive care.
"""),
    case("emergency-06", "development", """FICTIONAL TRAINING RECORD — emergency department.
Patient [[NAME|Amara Fenn]], SSN: [[SSN|000-00-0000]], arrived after a low-speed collision.
Driver's license number: [[LICENSE|DEMO-DL-447]]. Vehicle VIN: [[VEHICLE|DEMO0000000000001]].
License plate: [[PLATE|DEMO-XY7]]. Residence [[ADDRESS|24 Sample Road]], ZIP [[ZIP|10001-0001]].
[[KEEP|Alert and oriented; no focal weakness]]. Discharged with return precautions.
"""),
    case("device-07", "development", """FICTIONAL TRAINING RECORD — device clinic.
Patient [[NAME|Owen Briar]]. Pacemaker serial number [[DEVICE|DEMO-PM-A71]].
Device MAC [[MAC|02:00:5e:10:00:00]]; session UUID [[UUID|123e4567-e89b-42d3-a456-426614174000]].
Portal IP [[IP|192.0.2.10]]; referral URL [[URL|https://example.org/patient/demo-briar]].
[[KEEP|Device interrogation stable]]. No symptoms during the visit.
"""),
    case("behavioral-08", "development", """FICTIONAL TRAINING RECORD — counseling review.
Patient [[NAME|Lina Thorne]] prefers messages at [[EMAIL|lina[at]example[dot]net]].
Emergency contact [[NAME|Arlo Thorne]], telephone [[PHONE|202-555-0180]].
She describes herself as [[CONTEXTUAL_IDENTIFIER|the only lighthouse lens conservator in her county]].
[[KEEP|Sleep is improving]]. No medication changes were made; follow-up was arranged.
"""),
    case("pediatrics-09", "development", """FICTIONAL TRAINING RECORD — pediatric visit.
Patient: [[NAME|Noah Finch]]. Parent: [[NAME|Leila Finch]].
DOB [[DATE|7 Feb 2018]]; birth certificate number: [[CERTIFICATE|DEMO-BIRTH-A6]].
Guardian email [[EMAIL|leila.finch@example.com]]; telephone [[PHONE|202-555-0191]].
[[KEEP|Normal appetite and activity]]. Examination reassuring; discussed age-appropriate care.
"""),
    case("billing-10", "development", """FICTIONAL TRAINING RECORD — billing addendum.
Patient [[NAME|Iris Moss]]. Claim number: [[CLAIM|CLM123456789]].
Test credit card [[CARD|4111 1111 1111 1111]], routing number [[ROUTING|000000000]],
bank account number [[ACCOUNT|000000000000]]. Tax ID: [[TAX_ID|00-0000000]].
[[KEEP|Administrative follow-up only]]. No clinical assessment or medication changes occurred.
"""),
    case("travel-11", "development", """FICTIONAL TRAINING RECORD — travel consultation.
Patient [[NAME|Soren Reed]]. Passport no. [[PASSPORT|DEMO-PASS-A9]].
Departure [[DATE|12/05/2026]]; return [[DATE|12/19/2026]].
Residence [[ADDRESS|7 Fiction Lane]], [[LOCATION|Seattle]], ZIP [[ZIP|98101]].
[[KEEP|No acute illness]]. Reviewed routine travel precautions and medication supply.
"""),
    case("ocr-12", "development", """FICTIONAL TRAINING RECORD — transcribed referral.
PATIENT: [[NAME|CELIA DUSK]]. MRN [[RECORD_ID|DEMO/OCR/81]].
SSN: [[SSN|０００-００-００００]]. Call [[PHONE|２０２-５５５-０１６６]].
Discharge [[DATE|2026/06/09]]. [[KEEP|Walking independently]].
The referring team requests a routine review; the scan itself is not included in this text-only fixture.
"""),
    case("age-13", "development", """FICTIONAL TRAINING RECORD — rehabilitation.
Patient [[NAME|Edwin Lark]], [[AGE|92 y.o.]], attended with a caregiver.
Appointment [[DATE|09-Aug-2026]]. Patient ID: [[RECORD_ID|DEMO-REH-A4]].
Contact [[EMAIL|edwin.lark@example.net]]. [[KEEP|Balance improving with therapy]].
Continue supervised exercises; no new falls reported.
"""),
    case("geography-14", "development", """FICTIONAL TRAINING RECORD — community visit.
Patient [[NAME|Ada Vireo]]. Mailing address [[ADDRESS|PO Box 42]], [[LOCATION|Portland]], ZIP [[ZIP|97201]].
Home coordinates: [[GEOLOCATION|45.5000, -122.6000]]. Fax [[FAX|+1 202 555 0172]].
[[KEEP|Skin intact without erythema]]. Dressing changed and care instructions reviewed.
"""),
    case("contact-15", "development", """FICTIONAL TRAINING RECORD — case management.
Patient [[NAME|Milo Fenwick]]. Mobile: [[PHONE|202-555-0109 x204]].
Patient contact [[EMAIL|milo (at) example (dot) com]]. Subscriber ID: [[INSURANCE|DEMO-SUB-A8]].
Prescription number: [[PRESCRIPTION|RX-DEMO-83]].
[[KEEP|Medication list reconciled]]. Transport to the next appointment was discussed.
"""),
    case("orthopedics-16", "development", """FICTIONAL TRAINING RECORD — orthopedic follow-up.
Patient [[NAME|Freya Bellwether]], chart number [[RECORD_ID|DEMO-ORTH-A3]].
Implant serial: [[DEVICE|DEMO-IMP-712]]. Certificate ID: [[CERTIFICATE|DEMO-CERT-61]].
Date of surgery [[DATE|April 2nd, 2026]]. Phone [[PHONE|202-555-0128]].
[[KEEP|Incision clean and dry]]. Continue the prescribed rehabilitation plan.
"""),
    case("holdout-primary-17", "holdout", """FICTIONAL TRAINING RECORD — internal medicine.
Patient: [[NAME|Maeve Starling]]. Medical record no. [[RECORD_ID|DEMO-HO-X9]].
DOB: [[DATE|11-Nov-1974]]. Address [[ADDRESS|61 Example Boulevard Suite 8]].
Call [[PHONE|(202) 555-0176 ext. 91]] or [[EMAIL|maeve[at]example[dot]org]].
[[KEEP|No abdominal tenderness]]. Appetite improving; maintain the current care plan.
"""),
    case("holdout-geriatric-18", "holdout", """FICTIONAL TRAINING RECORD — geriatric consultation.
Patient [[NAME|Orin Alder]] is [[AGE|one hundred and two years old]].
Postal address [[ADDRESS|P.O. Box 73]], ZIP [[ZIP|30301]].
Insurance policy ID [[INSURANCE|DEMO-HO-POL8]]. Email [[EMAIL|orin.alder@example.org]].
[[KEEP|No recent falls]]. Caregiver assistance remains available at home.
"""),
    case("holdout-device-19", "holdout", """FICTIONAL TRAINING RECORD — sleep clinic.
Patient [[NAME|Nadia Kestrel]]. CPAP serial no. [[DEVICE|DEMO-HO-CP81]].
Member number [[INSURANCE|DEMO-HO-M99]]. Portal [[URL|https://example.net/demo/nadia]].
IP [[IP|2001:db8::17]]. [[KEEP|Reports improved sleep quality]].
Reviewed device comfort and the scheduled follow-up plan.
"""),
    case("holdout-trauma-20", "holdout", """FICTIONAL TRAINING RECORD — injury review.
Patient [[NAME|Theo Bracken]]. Driver licence no. [[LICENSE|DEMO-HO-L91]].
Vehicle identification number: [[VEHICLE|DEMO0000000000002]]. Plate number [[PLATE|DEMO-HO-P7]].
Emergency contact [[NAME|Esme Bracken]], telephone [[PHONE|+1-202-555-0182]].
[[KEEP|No loss of consciousness]]. Examination and safety advice documented.
"""),
    case("holdout-contact-21", "holdout", """FICTIONAL TRAINING RECORD — virtual visit.
Patient [[NAME|Ansel Rook]]. Email [[EMAIL|ansel dot rook at example dot net]].
Cell [[PHONE|202 555 0114 extension 8]]. Chart # [[RECORD_ID|DEMO-HO-V17]].
He is [[CONTEXTUAL_IDENTIFIER|the sole antique planetarium clock restorer in the district]].
[[KEEP|Symptoms remain stable]]. No change in the existing management plan.
"""),
    case("holdout-admission-22", "holdout", """FICTIONAL TRAINING RECORD — admission note.
Patient [[NAME|Zara Linden]], [[AGE|93 yrs old]].
DOB [[DATE|02.08.1931]]; MRN: [[RECORD_ID|DEMO-HO-A82]].
Health plan member number: [[INSURANCE|DEMO-HO-H11]].
Contact [[EMAIL|zara.linden@example.com]]. [[KEEP|Hydration improving]].
Routine monitoring was arranged following the fictional admission.
"""),
    case("holdout-biometric-23", "holdout", """FICTIONAL TRAINING RECORD — registration review.
Patient [[NAME|Silas Morrow]]. Biometric identifier: [[BIOMETRIC_ID|DEMO-HO-BIO3]].
Medical license number [[LICENSE|DEMO-HO-MED1]]; account no. [[ACCOUNT|DEMO-HO-AC41]].
Visit [[DATE|2026-10-12]]. [[KEEP|Administrative documentation reviewed]].
No actual image, voice sample, or biometric template is part of this fixture.
"""),
    case("holdout-privacy-24", "holdout", """FICTIONAL TRAINING RECORD — referral coordination.
Patient [[NAME|Alina\u200b Wisp]]. MRN [[RECORD_ID|DEMO-HO-Z01]].
Telephone [[PHONE|202-555-0101]]; appointment [[DATE|May 4, 2026]].
[[KEEP|Routine referral requested]]. This fixture intentionally includes an invisible control character and should be rejected without producing a candidate.
"""),
)
