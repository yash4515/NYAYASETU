"""
NyayaSetu AI — Government Welfare Policy Rulebook
Embedded policy database covering 3 Indian public welfare schemes.
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class EligibilityClause:
    clause_id: str
    description: str
    check_field: str
    condition: str  # less_than_or_equal, equals, required_true, in_list
    threshold: Optional[float] = None
    threshold_str: Optional[str] = None
    severity: str = "mandatory"


@dataclass
class SchemePolicy:
    scheme_id: str
    scheme_name: str
    scheme_name_hindi: str
    ministry: str
    description: str
    benefit_type: str
    max_benefit_amount: float
    target_beneficiary: str
    eligibility_clauses: List[EligibilityClause] = field(default_factory=list)
    required_documents: List[str] = field(default_factory=list)
    appeal_authority: str = ""
    grievance_portal: str = ""
    appeal_deadline_days: int = 30


# ───────────────────── PM-KISAN ─────────────────────
PM_KISAN = SchemePolicy(
    scheme_id="PM-KISAN-2024",
    scheme_name="PM-KISAN Samman Nidhi",
    scheme_name_hindi="पीएम-किसान सम्मान निधि",
    ministry="Ministry of Agriculture & Farmers Welfare",
    description="Direct income support of ₹6,000/year to small and marginal farmer families",
    benefit_type="Direct Benefit Transfer (DBT)",
    max_benefit_amount=6000,
    target_beneficiary="Small and Marginal Farmers",
    eligibility_clauses=[
        EligibilityClause("1.1(a)", "Applicant must be a small/marginal farmer with cultivable landholding", "occupation", "equals", threshold_str="Farmer"),
        EligibilityClause("2.1(a)", "Total cultivable landholding must not exceed 2 hectares", "landholding_hectares", "less_than_or_equal", threshold=2.0),
        EligibilityClause("3.1(a)", "Annual family income must not exceed ₹2,00,000 for small farmer category", "family_income", "less_than_or_equal", threshold=200000),
        EligibilityClause("4.1(a)", "Valid Aadhaar card is mandatory for identity verification", "aadhaar_valid", "required_true"),
        EligibilityClause("4.2(b)", "Bank account must be seeded with Aadhaar via NPCI mapper for DBT", "npci_seeded", "required_true"),
        EligibilityClause("4.3(c)", "Name on Aadhaar must match name on Bank Passbook for DBT processing", "name_match_aadhaar_bank", "required_true"),
        EligibilityClause("5.1(a)", "Valid and non-expired Income Certificate from competent authority", "income_cert_valid", "required_true"),
        EligibilityClause("6.1(a)", "Applicant must not hold or have held a constitutional post", "not_constitutional_post", "required_true"),
    ],
    required_documents=[
        "Aadhaar Card (original + photocopy)",
        "Land Ownership Records (Khatauni / 7-12 Extract)",
        "Bank Passbook (front page with IFSC)",
        "Income Certificate (valid, issued within 12 months)",
        "Self-Declaration Affidavit (if name mismatch exists)",
        "NPCI Aadhaar-Bank Seeding Confirmation",
    ],
    appeal_authority="District Agriculture Officer / State Nodal Officer",
    grievance_portal="CPGRAMS / PM-KISAN Helpdesk Portal",
    appeal_deadline_days=30,
)

# ───────────────────── PM-JAY ─────────────────────
PM_JAY = SchemePolicy(
    scheme_id="PM-JAY-2024",
    scheme_name="Ayushman Bharat PM-JAY",
    scheme_name_hindi="आयुष्मान भारत पीएम-जय",
    ministry="Ministry of Health & Family Welfare",
    description="Health insurance coverage of ₹5,00,000 per family per year for secondary and tertiary hospitalization",
    benefit_type="Cashless Health Insurance",
    max_benefit_amount=500000,
    target_beneficiary="Economically Weaker Sections (SECC-2011 listed families)",
    eligibility_clauses=[
        EligibilityClause("1.1(a)", "Family must be listed in SECC-2011 deprivation database or State RSBY list", "secc_listed", "required_true"),
        EligibilityClause("2.1(a)", "Annual family income must fall under defined poverty threshold (≤₹1,80,000 urban / ≤₹1,20,000 rural)", "family_income", "less_than_or_equal", threshold=180000),
        EligibilityClause("2.2(b)", "No member of family should be a government employee (Group A/B)", "not_govt_employee", "required_true"),
        EligibilityClause("3.1(a)", "Valid Aadhaar or Aadhaar Enrollment ID for identity verification", "aadhaar_valid", "required_true"),
        EligibilityClause("3.2(b)", "Valid ration card or equivalent family identification document", "ration_card_valid", "required_true"),
        EligibilityClause("4.1(a)", "Family must not own a motorized four-wheeler vehicle", "no_four_wheeler", "required_true"),
        EligibilityClause("4.2(b)", "Family must not own mechanized agricultural equipment worth > ₹50,000", "no_heavy_agri_equipment", "required_true"),
    ],
    required_documents=[
        "Aadhaar Card (all family members)",
        "Ration Card / BPL Certificate",
        "SECC-2011 Inclusion Letter or AB-PMJAY e-Card",
        "Income Certificate (valid)",
        "Address Proof (Voter ID / Utility Bill)",
        "Hospital Referral Letter (if claiming treatment)",
    ],
    appeal_authority="District Implementation Unit (DIU) / State Health Agency (SHA)",
    grievance_portal="Ayushman Bharat Grievance Portal / CPGRAMS",
    appeal_deadline_days=45,
)

# ───────────────────── PM MUDRA / MSME ─────────────────────
PM_MUDRA_MSME = SchemePolicy(
    scheme_id="MSME-MUDRA-2024",
    scheme_name="PM Mudra Yojana / State MSME Micro-Grant",
    scheme_name_hindi="पीएम मुद्रा योजना / राज्य MSME सूक्ष्म-अनुदान",
    ministry="Ministry of MSME / State Industries Department",
    description="Micro-finance and livelihood support grant up to ₹2,00,000 for micro-entrepreneurs",
    benefit_type="Micro-Grant / Subsidized Loan",
    max_benefit_amount=200000,
    target_beneficiary="Micro-Entrepreneurs, Self-Help Groups, Small Business Owners",
    eligibility_clauses=[
        EligibilityClause("1.1(a)", "Applicant must be a micro-entrepreneur or self-employed individual", "occupation", "in_list", threshold_str="Micro-Entrepreneur,Self-Employed,Small Business Owner,Artisan,Street Vendor"),
        EligibilityClause("2.1(a)", "Individual annual income must not exceed ₹3,00,000", "annual_income", "less_than_or_equal", threshold=300000),
        EligibilityClause("2.2(b)", "Combined family income must not exceed ₹5,00,000 for Shishu/Kishore category", "family_income", "less_than_or_equal", threshold=500000),
        EligibilityClause("3.1(a)", "Valid Aadhaar card mandatory", "aadhaar_valid", "required_true"),
        EligibilityClause("3.2(b)", "Business registration or Udyam Registration Certificate required", "business_registration", "required_true"),
        EligibilityClause("4.1(a)", "No existing default on any bank loan > ₹50,000", "no_loan_default", "required_true"),
        EligibilityClause("4.2(b)", "Must not be beneficiary of overlapping central livelihood scheme in same FY", "no_overlapping_scheme", "required_true"),
        EligibilityClause("5.1(a)", "Bank account in applicant's name with valid KYC", "bank_kyc_valid", "required_true"),
    ],
    required_documents=[
        "Aadhaar Card",
        "PAN Card",
        "Udyam Registration / Business Certificate",
        "Bank Statements (last 6 months)",
        "Income Certificate / Self-Declaration of Income",
        "Business Plan / Proposal (for Kishore/Tarun category)",
        "Quotation for machinery/equipment (if applicable)",
        "Caste Certificate (if claiming SC/ST/OBC reservation benefit)",
    ],
    appeal_authority="District Industries Centre (DIC) / District Nodal Officer",
    grievance_portal="CPGRAMS / State MSME Portal / Udyami Helpline",
    appeal_deadline_days=30,
)

# ─────────────────────  SCHEME DATABASE  ─────────────────────

SCHEME_DATABASE = {
    "PM-KISAN": PM_KISAN,
    "PM-JAY": PM_JAY,
    "MSME-MUDRA": PM_MUDRA_MSME,
}

# ─────────────────────  ALTERNATIVE SCHEMES  ─────────────────────

ALTERNATIVE_SCHEMES = {
    "PM-JAY": [
        {
            "scheme_name": "Rashtriya Swasthya Bima Yojana (RSBY) / State Health Card",
            "description": "State-level health insurance for unorganized workers and BPL families not covered under SECC-2011",
            "eligibility_hint": "Unorganized worker families with income ≤₹2,40,000 and valid BPL/worker ID",
            "benefit": "Up to ₹30,000 per family for hospitalization",
            "how_to_apply": "Contact District Labour Office or State Health Department",
        },
        {
            "scheme_name": "Janani Suraksha Yojana (JSY)",
            "description": "Maternal healthcare support for pregnant women in BPL families",
            "eligibility_hint": "Pregnant women from BPL families, age 19+",
            "benefit": "₹1,400 (rural) / ₹1,000 (urban) per delivery",
            "how_to_apply": "Register at nearest Primary Health Centre (PHC)",
        },
    ],
    "PM-KISAN": [
        {
            "scheme_name": "Kisan Credit Card (KCC) Scheme",
            "description": "Short-term crop loan at subsidized interest rates",
            "eligibility_hint": "All farmers including tenant farmers and sharecroppers",
            "benefit": "Crop loan up to ₹3,00,000 at 4% interest (with subsidy)",
            "how_to_apply": "Apply at nearest bank branch or through CSC",
        },
    ],
    "MSME-MUDRA": [
        {
            "scheme_name": "PM SVANidhi (Street Vendor Scheme)",
            "description": "Working capital loan for street vendors",
            "eligibility_hint": "Street vendors with vending certificate/ID",
            "benefit": "Up to ₹50,000 working capital loan",
            "how_to_apply": "Apply through PM SVANidhi portal or nearest bank",
        },
    ],
}
