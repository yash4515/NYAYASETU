"""
NyayaSetu AI — Pre-loaded One-Click Demo Cases
3 realistic test cases + custom input template.
"""

DEMO_CASES = {
    "case_1": {
        "case_id": "NYAS-2024-UP-00147",
        "case_title": "Case 1 — Auto-Appeal + Self-Correction Trigger",
        "summary": "Rameshwar Yadav (Farmer, Prayagraj, UP) — Rejected from PM-KISAN. Shows Agent 3 forcing Iteration 2 revision, boosting probability 22% → 94%.",
        "citizen": {
            "name": "Rameshwar Yadav",
            "aadhaar_name": "Rameshwar Prasad Yadav",
            "bank_passbook_name": "Rameshwar Yadav",
            "age": 52,
            "gender": "Male",
            "state": "Uttar Pradesh",
            "district": "Prayagraj",
            "occupation": "Farmer",
            "annual_income": 85000,
            "family_income": 140000,
            "landholding_hectares": 1.2,
            "caste_category": "OBC",
            "aadhaar_number": "XXXX-XXXX-4523",
            "bank_account": "SBI — XXXXX1247",
            "npci_seeded": False,
            "income_cert_valid": True,
            "income_cert_expiry": "2025-03-15",
            "scheme_applied": "PM-KISAN",
            "grant_amount": 6000,
            "rejection_reason": "Name Mismatch (Aadhaar vs Bank Passbook) & Inactive NPCI/DBT Mapping",
            "rejection_notice": (
                "GOVERNMENT OF UTTAR PRADESH\n"
                "DEPARTMENT OF AGRICULTURE\n"
                "REJECTION NOTICE — PM-KISAN SAMMAN NIDHI\n\n"
                "Application ID: UP-PK-2024-00147\n"
                "Applicant: Rameshwar Yadav\n"
                "Date: 15-Sep-2024\n\n"
                "Your application for PM-KISAN Samman Nidhi has been REJECTED for the following reasons:\n"
                "1. NAME MISMATCH: Name on Aadhaar ('Rameshwar Prasad Yadav') does not match "
                "name on Bank Passbook ('Rameshwar Yadav'). As per Clause 4.3(c), exact name match "
                "is mandatory for DBT processing.\n"
                "2. NPCI MAPPING INACTIVE: Your Aadhaar number is not seeded/linked with your bank "
                "account via NPCI mapper. DBT credit cannot be processed without active NPCI "
                "Aadhaar-Bank seeding (Clause 4.2(b)).\n\n"
                "You may file an appeal within 30 days with the District Agriculture Officer.\n"
                "Sd/- District Agriculture Officer, Prayagraj"
            ),
            "documents": {
                "Aadhaar Card": "Valid (Name: Rameshwar Prasad Yadav)",
                "Land Records (Khatauni)": "Valid — 1.2 hectares registered",
                "Bank Passbook": "Valid (Name: Rameshwar Yadav, SBI)",
                "Income Certificate": "Valid (issued 15-Mar-2024, ₹85,000/year)",
                "NPCI Seeding": "❌ INACTIVE — Not linked",
                "Self-Declaration Affidavit": "❌ NOT SUBMITTED",
            },
        },
    },
    "case_2": {
        "case_id": "NYAS-2024-UP-00283",
        "case_title": "Case 2 — High-Risk HITL Escalation",
        "summary": "Fatima Begum (Micro-Entrepreneur, Lucknow) — Rejected from MSME Grant (₹1,50,000). Triggers mandatory District Nodal Officer Human Approval Gate.",
        "citizen": {
            "name": "Fatima Begum",
            "aadhaar_name": "Fatima Begum",
            "bank_passbook_name": "Fatima Begum",
            "age": 34,
            "gender": "Female",
            "state": "Uttar Pradesh",
            "district": "Lucknow",
            "occupation": "Micro-Entrepreneur",
            "annual_income": 180000,
            "family_income": 420000,
            "landholding_hectares": 0,
            "caste_category": "OBC",
            "aadhaar_number": "XXXX-XXXX-7891",
            "bank_account": "PNB — XXXXX5634",
            "npci_seeded": True,
            "income_cert_valid": True,
            "income_cert_expiry": "2025-06-20",
            "scheme_applied": "MSME-MUDRA",
            "grant_amount": 150000,
            "rejection_reason": (
                "Family income threshold ambiguity — combined family income (₹4,20,000) is below "
                "₹5,00,000 limit but husband's separate proprietorship income (₹2,80,000) may push "
                "effective household income above threshold when clubbed"
            ),
            "rejection_notice": (
                "GOVERNMENT OF UTTAR PRADESH\n"
                "DISTRICT INDUSTRIES CENTRE, LUCKNOW\n"
                "REJECTION NOTICE — PM MUDRA / STATE MSME MICRO-GRANT\n\n"
                "Application ID: UP-MSME-2024-00283\n"
                "Applicant: Fatima Begum\n"
                "Business: Fatima Tailoring & Garments (Udyam: UP-19-0023456)\n"
                "Date: 02-Oct-2024\n\n"
                "Your application for MSME Livelihood Micro-Grant (₹1,50,000) has been REJECTED:\n"
                "1. INCOME THRESHOLD AMBIGUITY: While your declared family income (₹4,20,000) is "
                "within the ₹5,00,000 limit per Clause 2.2(b), your husband operates a separate sole "
                "proprietorship with reported income of ₹2,80,000. The District Verification Officer "
                "has flagged potential income clubbing that could push effective household income to "
                "₹7,00,000, exceeding the threshold.\n"
                "2. OVERLAPPING SCHEME FLAG: System records indicate a pending application under "
                "State Livelihood Mission (NRLM-SHG). Per Clause 4.2(b), concurrent central "
                "livelihood scheme benefit is restricted.\n\n"
                "You may file a representation within 30 days.\n"
                "Sd/- District Industries Officer, Lucknow"
            ),
            "documents": {
                "Aadhaar Card": "Valid",
                "PAN Card": "Valid",
                "Udyam Registration": "Valid (UP-19-0023456)",
                "Bank Statements": "Provided (6 months)",
                "Income Certificate": "Valid (₹1,80,000 individual)",
                "Business Plan": "Submitted",
                "Husband's Income Proof": "⚠️ AMBIGUOUS — Separate proprietorship",
                "NRLM-SHG Status": "⚠️ PENDING APPLICATION (not yet sanctioned)",
            },
        },
    },
    "case_3": {
        "case_id": "NYAS-2024-MP-00412",
        "case_title": "Case 3 — Genuine Ineligibility + Alt Scheme Routing",
        "summary": "Arjun Verma (Private Employee, Bhopal) — Ineligible for PM-JAY. Agent rejects appeal honestly and routes to alternative state scheme.",
        "citizen": {
            "name": "Arjun Verma",
            "aadhaar_name": "Arjun Kumar Verma",
            "bank_passbook_name": "Arjun Kumar Verma",
            "age": 41,
            "gender": "Male",
            "state": "Madhya Pradesh",
            "district": "Bhopal",
            "occupation": "Private Sector Employee",
            "annual_income": 480000,
            "family_income": 720000,
            "landholding_hectares": 0,
            "caste_category": "General",
            "aadhaar_number": "XXXX-XXXX-3345",
            "bank_account": "HDFC — XXXXX8912",
            "npci_seeded": True,
            "income_cert_valid": False,
            "income_cert_expiry": "2023-12-01",
            "scheme_applied": "PM-JAY",
            "grant_amount": 500000,
            "rejection_reason": (
                "Family income ₹7,20,000 significantly exceeds PM-JAY eligibility threshold; "
                "not listed in SECC-2011 deprivation database; applicant is a salaried private employee"
            ),
            "rejection_notice": (
                "GOVERNMENT OF MADHYA PRADESH\n"
                "STATE HEALTH AGENCY\n"
                "REJECTION NOTICE — AYUSHMAN BHARAT PM-JAY\n\n"
                "Application ID: MP-JAY-2024-00412\n"
                "Applicant: Arjun Kumar Verma\n"
                "Date: 20-Oct-2024\n\n"
                "Your application for Ayushman Bharat PM-JAY health coverage has been REJECTED:\n"
                "1. SECC-2011 NON-INCLUSION: Your family is not listed in the SECC-2011 deprivation "
                "database (Clause 1.1(a)).\n"
                "2. INCOME EXCEEDS THRESHOLD: Family annual income of ₹7,20,000 far exceeds the "
                "urban ceiling of ₹1,80,000 (Clause 2.1(a)).\n"
                "3. EMPLOYMENT STATUS: Applicant is a salaried private sector employee.\n"
                "4. EXPIRED INCOME CERTIFICATE: Submitted income certificate expired on 01-Dec-2023.\n\n"
                "This rejection is final. You may apply to alternative state health schemes.\n"
                "Sd/- District Implementation Unit, Bhopal"
            ),
            "documents": {
                "Aadhaar Card": "Valid",
                "Ration Card": "❌ APL (Above Poverty Line) — Not BPL",
                "SECC-2011 Letter": "❌ NOT LISTED",
                "Income Certificate": "❌ EXPIRED (Dec 2023)",
                "Employment Proof": "Salaried — Private Sector",
                "Address Proof": "Valid",
            },
        },
    },
}

CUSTOM_CASE_TEMPLATE = {
    "case_id": "NYAS-CUSTOM-001",
    "case_title": "Custom Citizen Input",
    "summary": "Enter your own citizen details and rejection notice.",
    "citizen": {
        "name": "",
        "aadhaar_name": "",
        "bank_passbook_name": "",
        "age": 30,
        "gender": "Male",
        "state": "",
        "district": "",
        "occupation": "Farmer",
        "annual_income": 0,
        "family_income": 0,
        "landholding_hectares": 0,
        "caste_category": "General",
        "aadhaar_number": "",
        "bank_account": "",
        "npci_seeded": True,
        "income_cert_valid": True,
        "income_cert_expiry": "2025-12-31",
        "scheme_applied": "PM-KISAN",
        "grant_amount": 0,
        "rejection_reason": "",
        "rejection_notice": "",
        "documents": {},
    },
}
