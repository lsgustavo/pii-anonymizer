from clinical_corpus import case


CASES = (
    case("condo-resident-01", "development", """FICTIONAL CONDOMINIUM RECORD — resident registration.
Resident: [[NAME|Arden Willow]]. Unit: [[UNIT|12B]]. Tower: [[BUILDING|North]].
Contact [[EMAIL|arden.willow@example.com]]; telephone [[PHONE|202-555-0107]].
Mailing address [[ADDRESS|80 Example Street]], [[LOCATION|Boston]], ZIP [[ZIP|02139]].
[[KEEP|Registration documents reviewed]]. No actual resident or property is represented.
"""),
    case("condo-visitor-02", "development", """FICTIONAL CONDOMINIUM RECORD — visitor log.
Visitor: [[NAME|Mira Hawthorn]]. Host: [[NAME|Jonas Willow]]. Unit: [[UNIT|12B]].
Visitor pass: [[ACCESS_ID|DEMO-VIS-A71]]. Driver's license number: [[LICENSE|DEMO-DL-X81]].
Vehicle plate: [[PLATE|DEMO-PL7]]. Visit date [[DATE|2026-12-04]].
[[KEEP|Visitor check-in completed]]. All access identifiers are nonfunctional test values.
"""),
    case("condo-billing-03", "development", """FICTIONAL CONDOMINIUM RECORD — account reconciliation.
Owner: [[NAME|Nora Bramble]]. Apartment: [[UNIT|8C]]. Account number: [[ACCOUNT|DEMO-ACC-218]].
Invoice ID: [[BILLING_ID|DEMO-INV-27]]. Email [[EMAIL|nora.bramble@example.net]].
Test payment card [[CARD|4111 1111 1111 1111]].
[[KEEP|Payment reconciliation completed]]. No actual payment or bank connection exists.
"""),
    case("condo-maintenance-04", "development", """FICTIONAL CONDOMINIUM RECORD — maintenance request.
Tenant: [[NAME|Esme Alderwood]]. Unit: [[UNIT|4A]]. Ticket ID: [[TICKET_ID|DEMO-MNT-92]].
Callback [[PHONE|(202) 555-0138]]. Intercom code: [[ACCESS_CODE|DEMO-IC-31]].
[[KEEP|Kitchen faucet inspected]]. The repair description is a benign operational control.
"""),
    case("condo-access-05", "development", """FICTIONAL CONDOMINIUM RECORD — access credential replacement.
Resident: [[NAME|Luca Fern]]. Badge ID: [[ACCESS_ID|DEMO-BADGE-53]].
Fob number: [[ACCESS_ID|DEMO-FOB-16]]. Gate PIN: [[ACCESS_CODE|0000]].
Parking space: [[PARKING|P-17]]. Storage locker: [[LOCKER|L-09]].
[[KEEP|Credential replacement logged]]. Dummy credentials cannot operate any real access system.
"""),
    case("condo-parking-06", "development", """FICTIONAL CONDOMINIUM RECORD — parking permit.
Owner: [[NAME|Orla Rowan]]. Parking space: [[PARKING|G-42]].
Permit number: [[PERMIT_ID|DEMO-PER-64]]. License plate: [[PLATE|DEMO-ZX9]].
VIN: [[VEHICLE|DEMO0000000000003]]. Phone [[PHONE|202-555-0144]].
[[KEEP|Garage ventilation inspected]]. No real vehicle or permit is represented.
"""),
    case("condo-incident-07", "development", """FICTIONAL CONDOMINIUM RECORD — incident follow-up.
Reporter: [[NAME|Elio Wren]]. Unit: [[UNIT|17D]].
Authorized contact: [[NAME|Thea Wren]]. Phone [[PHONE|202-555-0159]].
Email [[EMAIL|elio dot wren at example dot org]].
[[KEEP|Hallway lighting restored]]. An operational incident was resolved without injury.
"""),
    case("condo-contractor-08", "development", """FICTIONAL CONDOMINIUM RECORD — contractor authorization.
Contractor: [[NAME|Iona Ash]]. Contractor ID: [[ACCESS_ID|DEMO-CTR-49]].
Employer: [[EMPLOYER|Example Lift Services]]. Mobile [[PHONE|202-555-0164]].
Access code: [[ACCESS_CODE|DEMO-ACCESS-22]].
[[KEEP|Elevator inspection scheduled]]. The employer and contractor are fictional.
"""),
    case("condo-holdout-delivery-09", "holdout", """FICTIONAL CONDOMINIUM RECORD — delivery authorization.
Recipient: [[NAME|Sylvie Quill]]. Suite: [[UNIT|21E]].
Entry code: [[ACCESS_CODE|DEMO-ENTRY-14]]. Visitor ID: [[ACCESS_ID|DEMO-DEL-88]].
Contact [[EMAIL|sylvie[at]example[dot]com]].
[[KEEP|Delivery authorization recorded]]. No parcel or access service was contacted.
"""),
    case("condo-holdout-lease-10", "holdout", """FICTIONAL CONDOMINIUM RECORD — lease update.
Tenant: [[NAME|Maren Finch]]. Apt: [[UNIT|6F]]. Tower: [[BUILDING|East]].
Resident ID: [[RESIDENT_ID|DEMO-RES-74]]. SSN last four: [[SSN_FRAGMENT|0000]].
Contact [[PHONE|+1 (202) 555-0186]].
[[KEEP|Lease paperwork reviewed]]. Only intentionally invalid dummy document fragments are used.
"""),
    case("condo-holdout-booking-11", "holdout", """FICTIONAL CONDOMINIUM RECORD — community room booking.
Resident: [[NAME|Ansel Linden]]. Unit: [[UNIT|11G]].
Reservation number: [[RESERVATION_ID|DEMO-BOOK-61]]. Date [[DATE|December 10, 2026]].
Email [[EMAIL|ansel.linden@example.org]].
[[KEEP|Community room cleaning completed]]. This is not a real reservation.
"""),
    case("condo-holdout-support-12", "holdout", """FICTIONAL CONDOMINIUM RECORD — portal support.
Owner: [[NAME|Dorian Moss]]. Ledger ID: [[BILLING_ID|DEMO-LED-35]].
Keycard number: [[ACCESS_ID|DEMO-KEY-91]]. Portal IP [[IP|192.0.2.41]].
Portal URL [[URL|https://example.net/condo/demo-owner]].
[[KEEP|Portal support request resolved]]. No production account or live endpoint exists.
"""),
)
