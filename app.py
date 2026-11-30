"""
NyayaSetu AI — Civic & Public Welfare Eligibility + Auto-Appeal Copilot
Light Indian e-Governance Theme • Bilingual UI • 4-Agent Audit • CSC & Officer Dashboard
"""

import os
import json
import streamlit as st

from agents import AgentOrchestrator, enhance_with_llm
from sample_cases import DEMO_CASES, CUSTOM_CASE_TEMPLATE
from policies import SCHEME_DATABASE
from i18n import t
from utils import (
    extract_rejection_notice,
    render_audio_read_aloud,
    build_printable_appeal_html,
    build_initial_tracked_records,
)


def _load_local_env() -> None:
    """Load key=value pairs from .env if present (never committed to Git)."""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip())


_load_local_env()
DEFAULT_GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

# ═══════════════════════════════════════════════════════
#  PAGE CONFIG
# ═══════════════════════════════════════════════════════

st.set_page_config(
    page_title="NyayaSetu AI — Civic Welfare & Auto-Appeal Copilot",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════════════
#  WARM INDIAN E-GOVERNANCE CSS (MyScheme / UMANG INSPIRED)
# ═══════════════════════════════════════════════════════

st.markdown(
    """
<style>
/* Base warm cream canvas & charcoal typography */
.stApp { background-color: #FFFDF9; color: #1F2937; }
.block-container { padding-top: 1.1rem; padding-bottom: 2.5rem; max-width: 1220px; }
h1, h2, h3, h4 {
    font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
    color: #1A365D !important;
    letter-spacing: -0.01em;
}
p, li, span, label { color: #1F2937; }

/* Sidebar warm sand/amber styling */
section[data-testid="stSidebar"] {
    background-color: #FFF4E5 !important;
    border-right: 1px solid #E6D5B8 !important;
}

/* Primary Saffron Buttons */
.stButton > button[kind="primary"] {
    background-color: #E65100 !important;
    border-color: #E65100 !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border-radius: 10px !important;
    padding: 0.55rem 1.2rem !important;
}
.stButton > button[kind="primary"]:hover {
    background-color: #CC4700 !important;
    border-color: #CC4700 !important;
}
.stButton > button[kind="primary"] p { color: #FFFFFF !important; }

/* Hero banner */
.hero-banner {
    background: linear-gradient(125deg, #FFF4E5 0%, #FFE8CC 100%);
    border: 1px solid #E6D5B8;
    border-left: 6px solid #E65100;
    border-radius: 16px;
    padding: 1.3rem 1.6rem;
    margin-bottom: 1rem;
    box-shadow: 0 3px 12px rgba(230, 81, 0, 0.08);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
}
.hero-title { font-size: 1.6rem; font-weight: 800; color: #1A365D; margin: 0; line-height: 1.25; }
.hero-sub { font-size: 0.94rem; color: #374151; margin-top: 0.35rem; max-width: 780px; line-height: 1.5; }
.hero-pill {
    background: #1A365D;
    color: #FFFFFF !important;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
    white-space: nowrap;
}

/* KPI Cards */
.kpi-card {
    background: #FFF4E5;
    border: 1px solid #E6D5B8;
    border-top: 4px solid #E65100;
    border-radius: 14px;
    padding: 0.85rem 0.9rem;
    text-align: center;
    box-shadow: 0 2px 8px rgba(180, 120, 40, 0.06);
    margin-bottom: 0.5rem;
}
.kpi-card .kpi-num { font-size: 1.55rem; font-weight: 800; color: #1A365D; line-height: 1.2; }
.kpi-card .kpi-lab { font-size: 0.8rem; color: #4B5563; font-weight: 600; margin-top: 0.2rem; }

/* Section Card */
.civic-card {
    background: #FFF4E5;
    border: 1px solid #E6D5B8;
    border-radius: 14px;
    padding: 1.15rem 1.3rem;
    margin-bottom: 1rem;
}
.citizen-name { font-size: 1.2rem; font-weight: 800; color: #1A365D; margin-bottom: 0.3rem; }
.citizen-meta { font-size: 0.92rem; color: #374151; line-height: 1.6; }

/* Agent trace card */
.agent-card {
    background: #FFFFFF;
    border: 1px solid #E6D5B8;
    border-radius: 12px;
    padding: 0.9rem 1.1rem;
    margin: 0.5rem 0;
    border-left: 5px solid #1A365D;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
}
.agent-card.card-completed { border-left-color: #15803D; }
.agent-card.card-rejected  { border-left-color: #DC2626; background: #FEF2F2; border-color: #FECACA; }
.agent-card.card-escalated { border-left-color: #D97706; background: #FFFBEB; border-color: #FDE68A; }

/* Badges */
.badge {
    display: inline-block; padding: 3px 10px; border-radius: 999px;
    font-size: 0.72rem; font-weight: 700; color: #FFFFFF !important;
    letter-spacing: 0.3px; vertical-align: middle; margin-left: 8px;
}
.badge-completed { background: #15803D; }
.badge-running   { background: #1D4ED8; }
.badge-rejected  { background: #DC2626; }
.badge-escalated { background: #D97706; }
.badge-pending   { background: #6B7280; }

/* Score bar */
.score-track {
    height: 24px; border-radius: 999px; background: #E5E7EB;
    overflow: hidden; margin: 6px 0;
}
.score-fill {
    height: 100%; border-radius: 999px; display: flex;
    align-items: center; justify-content: center;
    color: #FFFFFF !important; font-weight: 700; font-size: 0.8rem;
}

/* Tool call box */
.tool-box {
    background: #FFFDF9; border: 1px solid #E6D5B8;
    border-radius: 10px; padding: 0.7rem 0.9rem; margin: 0.4rem 0;
    font-family: 'Cascadia Code', 'JetBrains Mono', monospace;
    font-size: 0.82rem; color: #1F2937;
}

/* Verdict summary */
.verdict-box { border-radius: 14px; padding: 1.05rem 1.25rem; margin-bottom: 0.9rem; font-size: 0.95rem; }
.verdict-approve  { background: #ECFDF5; border: 1px solid #86EFAC; color: #065F46; }
.verdict-escalate { background: #FFFBEB; border: 1px solid #FCD34D; color: #92400E; }
.verdict-reject   { background: #FEF2F2; border: 1px solid #FCA5A5; color: #991B1B; }

/* HITL banner */
.hitl-banner {
    background: #FEF3C7; border: 2px solid #D97706; border-radius: 14px;
    padding: 1rem 1.2rem; margin: 0.75rem 0; color: #78350F;
}

/* Appeal box */
.appeal-box {
    background: #FFFFFF; border: 1px solid #E6D5B8;
    border-radius: 12px; padding: 1.3rem;
    font-family: Georgia, 'Noto Serif', serif;
    font-size: 0.9rem; white-space: pre-wrap;
    max-height: 460px; overflow-y: auto;
    line-height: 1.65; color: #1F2937;
}

/* Alt scheme card */
.alt-card {
    background: #FFF4E5; border: 1px solid #E6D5B8;
    border-left: 4px solid #1A365D;
    border-radius: 12px; padding: 0.95rem 1.1rem; margin: 0.45rem 0;
}
</style>
""",
    unsafe_allow_html=True,
)


# ═══════════════════════════════════════════════════════
#  SESSION STATE INIT
# ═══════════════════════════════════════════════════════

if "tracked_apps" not in st.session_state:
    st.session_state["tracked_apps"] = build_initial_tracked_records()
if "extracted_notice" not in st.session_state:
    st.session_state["extracted_notice"] = None


# ═══════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════

def _badge(status: str) -> str:
    return f'<span class="badge badge-{status}">{status.upper()}</span>'


def _score_color(pct: float) -> str:
    if pct >= 80:
        return "#15803D"
    if pct >= 50:
        return "#D97706"
    if pct >= 20:
        return "#DC2626"
    return "#991B1B"


def _score_bar(pct: float, label: str = "") -> str:
    color = _score_color(pct)
    w = max(pct, 12)
    txt = f"{label}{pct:.0f}%" if label else f"{pct:.0f}%"
    return (
        f'<div class="score-track">'
        f'<div class="score-fill" style="width:{w}%;background:{color}">{txt}</div>'
        f"</div>"
    )


def _kpi(value, label):
    return (
        f'<div class="kpi-card">'
        f'<div class="kpi-num">{value}</div>'
        f'<div class="kpi-lab">{label}</div>'
        f"</div>"
    )


def _register_session_result(result, case_data, csc_info):
    """Save a completed audit into session tracking & officer queue."""
    app_id = result.action_payload.get("case_reference", result.case_id)
    c = result.citizen
    missing = [
        f"{k}: {v}"
        for k, v in c.get("documents", {}).items()
        if "❌" in v or "⚠️" in v or "INACTIVE" in v.upper() or "NOT SUBMITTED" in v.upper()
    ]
    if not missing:
        discs = result.agent_traces[0].output.get("discrepancies", []) if result.agent_traces else []
        missing = discs or ["All submitted documents verified"]

    if result.final_verdict == "APPROVE_WITH_CORRECTIONS":
        st_label = f"Appeal Ready ({result.approval_probability_after:.0f}% Confidence)"
        off_dec = "Pending Dispatch"
    elif result.final_verdict == "ESCALATE_TO_OFFICER":
        st_label = "Escalated to District Nodal Officer (HITL Gate)"
        off_dec = "Pending Officer Review"
    else:
        st_label = "Ineligible — Routed to Alternative Schemes"
        off_dec = "Closed (No False Appeal)"

    st.session_state["tracked_apps"][app_id] = {
        "app_id": app_id,
        "case_key": case_data.get("case_id", "custom"),
        "citizen_name": c.get("name", "Citizen"),
        "district_state": f"{c.get('district','')}, {c.get('state','')}",
        "scheme": c.get("scheme_applied", ""),
        "grant_amount": c.get("grant_amount", 0),
        "status": st_label,
        "hitl_escalated": result.hitl_flag,
        "officer_decision": off_dec,
        "officer_remarks": "",
        "missing_docs": missing,
        "next_steps": [
            "Review attached corrective documents / affidavits.",
            f"Submit petition to {result.action_payload.get('dispatch',{}).get('target_portal','CPGRAMS')}.",
        ],
        "appeal_preview": result.appeal_letter[:700] + ("..." if len(result.appeal_letter) > 700 else ""),
        "csc_operator": csc_info if csc_info.get("enabled") else None,
    }


# ═══════════════════════════════════════════════════════
#  TOP LANGUAGE BAR & SIDEBAR
# ═══════════════════════════════════════════════════════

top_l, top_r = st.columns([4, 1.2])
with top_r:
    ui_lang_choice = st.radio(
        "Language / भाषा",
        ["English", "हिंदी"],
        horizontal=True,
        label_visibility="collapsed",
    )
lang_code = "hi" if ui_lang_choice == "हिंदी" else "en"

with st.sidebar:
    st.markdown("## ⚖️ NyayaSetu AI")
    st.caption("MyScheme & UMANG-Inspired Civic Welfare Copilot")
    st.divider()

    # AI Engine Mode (No API key prompt!)
    st.markdown(f"### {t('sidebar_mode', lang_code)}")
    mode = st.radio(
        "Select mode",
        [
            "🧠 Live LLM Mode (Gemini AI)",
            "⚡ Instant Deterministic Mode",
        ],
        index=0,
        label_visibility="collapsed",
    )
    is_llm = "Live LLM" in mode
    if is_llm and DEFAULT_GEMINI_API_KEY:
        st.success("🟢 Gemini AI Ready (Auto-Fallback Active)")
    elif is_llm:
        st.info("⚡ Running Deterministic Fallback (No env key)")
    else:
        st.info("⚡ Instant Deterministic Mode (Zero-API)")

    st.divider()

    # Case selector
    st.markdown(f"### {t('sidebar_case', lang_code)}")
    case_labels = {
        "case_1": "🌾 Rameshwar Yadav — PM-KISAN",
        "case_2": "🧵 Fatima Begum — MSME Grant",
        "case_3": "🏥 Arjun Verma — PM-JAY",
        "custom": "✏️ Custom Citizen Input",
    }
    selected = st.radio(
        "Pick a case",
        list(case_labels.keys()),
        format_func=lambda k: case_labels[k],
        label_visibility="collapsed",
    )
    if selected != "custom":
        st.info(DEMO_CASES[selected]["summary"], icon="ℹ️")

    st.divider()

    # CSC / Jan Seva Kendra Operator Mode
    st.markdown(f"### {t('sidebar_csc', lang_code)}")
    csc_enabled = st.toggle(t("csc_toggle", lang_code), value=False)
    csc_info = {"enabled": csc_enabled, "operator_name": "", "csc_id": "", "center_location": ""}
    if csc_enabled:
        csc_info["operator_name"] = st.text_input(t("csc_name", lang_code), value="Suresh Kumar (VLE)")
        csc_info["csc_id"] = st.text_input(t("csc_id", lang_code), value="CSC-UP-PRY-4092")
        csc_info["center_location"] = st.text_input(t("csc_center", lang_code), value="Phulpur Jan Seva Kendra, Prayagraj")

    st.divider()
    st.caption("Built for **Build 2036** · Applied AI & Agentic Intelligence")

# ═══════════════════════════════════════════════════════
#  HERO HEADER & RESPONSIVE KPI STRIP
# ═══════════════════════════════════════════════════════

st.markdown(
    f"""
<div class="hero-banner">
  <div>
    <div class="hero-title">⚖️ {t('hero_title', lang_code)}</div>
    <div class="hero-sub">{t('hero_sub', lang_code)}</div>
  </div>
  <div class="hero-pill">🇮🇳 {t('hero_pill', lang_code)}</div>
</div>
""",
    unsafe_allow_html=True,
)

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(_kpi(len(SCHEME_DATABASE), t("kpi_schemes", lang_code)), unsafe_allow_html=True)
with k2:
    st.markdown(_kpi("4", t("kpi_agents", lang_code)), unsafe_allow_html=True)
with k3:
    st.markdown(_kpi("87%", t("kpi_recovery", lang_code)), unsafe_allow_html=True)
with k4:
    st.markdown(_kpi("Active ✓", t("kpi_hitl", lang_code)), unsafe_allow_html=True)

st.markdown("")

# ═══════════════════════════════════════════════════════
#  3 MAIN TABS
# ═══════════════════════════════════════════════════════

tab_audit, tab_track, tab_officer = st.tabs([
    t("tab_audit", lang_code),
    t("tab_track", lang_code),
    t("tab_officer", lang_code),
])


# ───────────────────────────────────────────────────────
#  TAB 1: AUDIT & APPEAL (NO LOGIN WALL, CLEAN STEPPED FLOW)
# ───────────────────────────────────────────────────────
with tab_audit:
    if selected == "custom":
        case_data = json.loads(json.dumps(CUSTOM_CASE_TEMPLATE))
    else:
        case_data = json.loads(json.dumps(DEMO_CASES[selected]))
    citizen = case_data["citizen"]

    # ── STEP 1: CITIZEN PROFILE & DOCUMENT UPLOAD ──
    st.markdown(f"### 👤 {t('step_1', lang_code)}")

    if selected == "custom":
        r1c1, r1c2, r1c3 = st.columns(3)
        with r1c1:
            citizen["name"] = st.text_input("Full Name", value=citizen["name"], placeholder="e.g., Sita Devi")
        with r1c2:
            citizen["aadhaar_name"] = st.text_input("Name on Aadhaar", value=citizen["aadhaar_name"])
        with r1c3:
            citizen["bank_passbook_name"] = st.text_input("Name on Bank Passbook", value=citizen["bank_passbook_name"])

        r2c1, r2c2, r2c3, r2c4 = st.columns(4)
        with r2c1:
            citizen["age"] = st.number_input("Age", 18, 100, int(citizen["age"]))
        with r2c2:
            citizen["gender"] = st.selectbox("Gender", ["Male", "Female", "Other"])
        with r2c3:
            citizen["state"] = st.text_input("State", value=citizen["state"], placeholder="Uttar Pradesh")
        with r2c4:
            citizen["district"] = st.text_input("District", value=citizen["district"], placeholder="Varanasi")

        r3c1, r3c2, r3c3, r3c4 = st.columns(4)
        with r3c1:
            citizen["occupation"] = st.selectbox(
                "Occupation",
                ["Farmer", "Micro-Entrepreneur", "Self-Employed", "Small Business Owner",
                 "Artisan", "Street Vendor", "Private Sector Employee", "Other"],
            )
        with r3c2:
            citizen["annual_income"] = st.number_input("Annual Income (₹)", 0, 10000000, int(citizen["annual_income"]))
        with r3c3:
            citizen["family_income"] = st.number_input("Family Income (₹)", 0, 10000000, int(citizen["family_income"]))
        with r3c4:
            citizen["landholding_hectares"] = st.number_input("Landholding (ha)", 0.0, 100.0, float(citizen["landholding_hectares"]), 0.1)

        r4c1, r4c2, r4c3, r4c4 = st.columns(4)
        with r4c1:
            citizen["scheme_applied"] = st.selectbox("Scheme Applied", list(SCHEME_DATABASE.keys()))
        with r4c2:
            citizen["grant_amount"] = st.number_input("Grant Amount (₹)", 0, 10000000, int(citizen["grant_amount"]))
        with r4c3:
            citizen["npci_seeded"] = st.checkbox("NPCI Aadhaar-Bank Linked?", citizen["npci_seeded"])
        with r4c4:
            citizen["income_cert_valid"] = st.checkbox("Income Certificate Valid?", citizen["income_cert_valid"])

        citizen["rejection_reason"] = st.text_area("Rejection Reason", value=citizen["rejection_reason"], height=75)
        citizen["rejection_notice"] = st.text_area("Rejection Notice Text", value=citizen["rejection_notice"], height=100)
    else:
        st.markdown(
            f'<div class="civic-card">'
            f'<div class="citizen-name">{citizen["name"]} '
            f'<span style="font-weight:500;color:#4B5563;">({citizen["age"]} yrs · {citizen["gender"]} · {citizen["caste_category"]})</span></div>'
            f'<div class="citizen-meta">'
            f'📍 <strong>Location:</strong> {citizen["district"]}, {citizen["state"]} &nbsp;|&nbsp; '
            f'💼 <strong>Occupation:</strong> {citizen["occupation"]} &nbsp;|&nbsp; '
            f'🏞️ <strong>Landholding:</strong> {citizen["landholding_hectares"]} ha<br/>'
            f'🏛️ <strong>Scheme:</strong> {citizen["scheme_applied"]} &nbsp;|&nbsp; '
            f'💰 <strong>Grant / Benefit:</strong> ₹{citizen["grant_amount"]:,.0f} &nbsp;|&nbsp; '
            f'💵 <strong>Individual / Family Income:</strong> ₹{citizen["annual_income"]:,.0f} / ₹{citizen["family_income"]:,.0f}'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.warning(f"**Reported Rejection Reason:** {citizen['rejection_reason']}")

        d_col1, d_col2 = st.columns([1.2, 1])
        with d_col1:
            with st.expander("📄 View Official Rejection Notice", expanded=False):
                st.code(citizen["rejection_notice"], language=None)
        with d_col2:
            with st.expander("🗂️ Document Verification Checklist", expanded=True):
                for dname, dstatus in citizen.get("documents", {}).items():
                    if "❌" in dstatus:
                        st.markdown(f"- ❌ **{dname}**: {dstatus}")
                    elif "⚠️" in dstatus:
                        st.markdown(f"- ⚠️ **{dname}**: {dstatus}")
                    else:
                        st.markdown(f"- ✅ **{dname}**: {dstatus}")

    # ── DOCUMENT / REJECTION NOTICE UPLOAD & EXTRACTION ──
    with st.expander(t("upload_title", lang_code), expanded=(selected == "custom")):
        st.caption(t("upload_help", lang_code))
        up_file = st.file_uploader(
            "Upload rejection notice (PNG, JPG, PDF, TXT)",
            type=["png", "jpg", "jpeg", "pdf", "txt"],
            label_visibility="collapsed",
        )
        pasted_extract_text = st.text_area(
            "Or paste notice text here for AI extraction",
            value="",
            height=80,
            placeholder="Paste rejection notice text or upload a file above...",
        )
        if st.button(t("extract_btn", lang_code)):
            if up_file or pasted_extract_text.strip():
                with st.spinner("Extracting fields from notice..."):
                    ext = extract_rejection_notice(
                        file_bytes=up_file.getvalue() if up_file else None,
                        file_name=up_file.name if up_file else "",
                        mime_type=up_file.type if up_file else "",
                        raw_text=pasted_extract_text,
                        use_llm=is_llm,
                        api_key=DEFAULT_GEMINI_API_KEY,
                    )
                st.session_state["extracted_notice"] = ext
            else:
                st.warning("Please upload a file or paste notice text first.")

        ext_res = st.session_state.get("extracted_notice")
        if ext_res:
            st.success(f"Extracted via **{ext_res.get('source', 'Extractor')}**")
            ec1, ec2, ec3 = st.columns(3)
            ec1.markdown(f"**Applicant:** {ext_res.get('citizen_name') or 'Not detected'}")
            ec2.markdown(f"**Scheme:** {ext_res.get('scheme_applied') or 'Not detected'}")
            ec3.markdown(f"**App ID:** {ext_res.get('application_id') or 'Not detected'}")
            st.markdown(f"**Extracted Reason:** {ext_res.get('rejection_reason', '')}")
            if ext_res.get("discrepancies"):
                st.markdown("**Detected Discrepancies:** " + " · ".join(ext_res["discrepancies"]))
            # Apply extracted info to custom case automatically
            if selected == "custom":
                if ext_res.get("citizen_name"):
                    citizen["name"] = ext_res["citizen_name"]
                if ext_res.get("rejection_reason"):
                    citizen["rejection_reason"] = ext_res["rejection_reason"]
                if ext_res.get("extracted_text"):
                    citizen["rejection_notice"] = ext_res["extracted_text"]

    if csc_enabled:
        st.info(
            f"🏪 **CSC Operator Mode Active:** {csc_info['operator_name']} "
            f"(ID: `{csc_info['csc_id']}`, {csc_info['center_location']}) — details will be attached to the appeal."
        )

    run_btn = st.button(t("run_btn", lang_code), type="primary", use_container_width=True)

    # ── RUN 4-AGENT PIPELINE ──
    if run_btn:
        st.session_state["pipeline_result"] = None
        orchestrator = AgentOrchestrator()

        with st.status("Running 4-Agent Verification & Self-Correction Pipeline…", expanded=True) as status_area:
            trace_placeholder = st.empty()
            log_lines: list = []

            def progress_cb(agent_num, status, msg):
                icons = {1: "🔍", 2: "⚖️", 3: "🛡️", 4: "📄"}
                icon = icons.get(agent_num, "•")
                log_lines.append(f"{icon} **Agent {agent_num}** [{status.upper()}] — {msg}")
                trace_placeholder.markdown("\n\n".join(log_lines))

            result = orchestrator.run_pipeline(case_data, progress_callback=progress_cb)

            if is_llm and DEFAULT_GEMINI_API_KEY:
                log_lines.append("🧠 **Live Gemini AI** — Polishing official appeal petition…")
                trace_placeholder.markdown("\n\n".join(log_lines))
                result = enhance_with_llm(result, DEFAULT_GEMINI_API_KEY, "google")
                if result.llm_enhanced:
                    log_lines.append(f"✨ **Live Gemini AI** — Enhanced with `{result.llm_model_used}` ✓")
                else:
                    log_lines.append("⚡ **Deterministic Fallback** — Used verified legal template ✓")
                trace_placeholder.markdown("\n\n".join(log_lines))

            # Append CSC Operator stamp if enabled
            if csc_enabled:
                csc_footer = (
                    f"\n\n--- CSC / JAN SEVA KENDRA ASSISTED SUBMISSION ---\n"
                    f"Operator: {csc_info['operator_name']} | CSC ID: {csc_info['csc_id']}\n"
                    f"Center: {csc_info['center_location']}\n"
                )
                result.appeal_letter += csc_footer
                result.action_payload["csc_operator"] = csc_info

            status_area.update(label="4-Agent Audit & Appeal Complete ✓", state="complete", expanded=False)

        _register_session_result(result, case_data, csc_info)
        st.session_state["pipeline_result"] = result

    # ── DISPLAY STEP 2 & STEP 3 ──
    result = st.session_state.get("pipeline_result")
    if result and result.completed:
        st.divider()
        st.markdown(f"### 🧩 {t('step_2', lang_code)}")

        for trace in result.agent_traces:
            css_cls = f"card-{trace.status}"
            iter_tag = (
                f" · Iteration {trace.iteration}"
                if trace.iteration > 1 or trace.agent_name == "CriticComplianceAgent"
                else ""
            )
            st.markdown(
                f'<div class="agent-card {css_cls}">'
                f"<strong>{trace.agent_icon} {trace.agent_role}{iter_tag}</strong>"
                f"{_badge(trace.status)}"
                f"</div>",
                unsafe_allow_html=True,
            )
            with st.expander(f"Inspect {trace.agent_name}{iter_tag}", expanded=(trace.status == "rejected")):
                st.markdown(f"**Reasoning:** {trace.reasoning}")
                st.markdown(f"**Confidence:** {trace.confidence:.0f}%")
                st.markdown(_score_bar(trace.confidence), unsafe_allow_html=True)

                if trace.tool_calls:
                    st.markdown("**Tool Calls Executed:**")
                    for tc in trace.tool_calls:
                        st.markdown(
                            f'<div class="tool-box">'
                            f"<strong>🔧 {tc.tool_name}</strong><br/>"
                            f"<em>Input:</em> {tc.input_summary}<br/>"
                            f"<em>Output:</em> {tc.output_summary}<br/>"
                            f"<em>Duration:</em> {tc.duration_ms}ms · Status: {tc.status}"
                            f"</div>",
                            unsafe_allow_html=True,
                        )
                if trace.findings:
                    st.markdown("**Key Findings:**")
                    for f_item in trace.findings:
                        st.markdown(f"- {f_item}")
                if trace.critique_notes:
                    st.error("**Critique Notes (Sent back to Agent 2 for Revision):**")
                    for cn in trace.critique_notes:
                        st.markdown(f"- 📝 {cn}")

        st.divider()
        st.markdown(f"### 📊 {t('step_3', lang_code)}")

        verdict = result.final_verdict
        if verdict == "APPROVE_WITH_CORRECTIONS":
            st.markdown(
                '<div class="verdict-box verdict-approve">'
                "<strong>✅ Good News — Your Appeal Is Strong!</strong><br/>"
                f"You meet the core eligibility criteria. Submitting the corrective documents raises your approval chance to "
                f"<strong>{result.approval_probability_after:.0f}%</strong>."
                "</div>",
                unsafe_allow_html=True,
            )
            spoken_summary = (
                f"Good news {result.citizen.get('name','')}. Your appeal for {result.citizen.get('scheme_applied','')} is strong, "
                f"with an approval probability of {result.approval_probability_after:.0f} percent. "
                "Please attach your self-declaration affidavit and NPCI bank seeding receipt, then submit your appeal."
            )
            spoken_hi = (
                f"शुभ समाचार {result.citizen.get('name','')}। आपकी अपील मजबूत है और स्वीकृति की संभावना "
                f"{result.approval_probability_after:.0f} प्रतिशत है। कृपया स्व-घोषणा शपथ पत्र और एनपीसीआई बैंक रसीद संलग्न करें।"
            )
        elif verdict == "ESCALATE_TO_OFFICER":
            st.markdown(
                '<div class="verdict-box verdict-escalate">'
                "<strong>🟡 Needs District Nodal Officer Review Before Filing</strong><br/>"
                "High grant value or income threshold ambiguity triggered the Human-in-the-Loop safeguard."
                "</div>",
                unsafe_allow_html=True,
            )
            spoken_summary = (
                f"Attention {result.citizen.get('name','')}. Your application for {result.citizen.get('scheme_applied','')} "
                f"requires District Nodal Officer review because of grant value or income verification rules. "
                "An officer can review and approve your appeal in the Officer Dashboard."
            )
            spoken_hi = (
                f"ध्यान दें {result.citizen.get('name','')}। आपके आवेदन की समीक्षा जिला नोडल अधिकारी द्वारा की जाएगी।"
            )
        else:
            st.markdown(
                '<div class="verdict-box verdict-reject">'
                "<strong>🔴 Not Eligible for This Scheme — False Appeal Prevented</strong><br/>"
                "Filing an appeal here would be rejected automatically. See the recommended alternative schemes below."
                "</div>",
                unsafe_allow_html=True,
            )
            spoken_summary = (
                f"Hello {result.citizen.get('name','')}. You are not eligible for {result.citizen.get('scheme_applied','')} "
                "under current policy rules, so we did not file a false appeal. Please check the recommended alternative schemes."
            )
            spoken_hi = (
                f"नमस्ते {result.citizen.get('name','')}। वर्तमान नियमों के अनुसार आप इस योजना के पात्र नहीं हैं। कृपया नीचे दी गई वैकल्पिक योजनाएं देखें।"
            )

        # Before vs After Score Meter
        sc1, sc2 = st.columns(2)
        with sc1:
            st.markdown(f"**Approval Chance Before Corrections:** {result.approval_probability_before:.0f}%")
            st.markdown(_score_bar(result.approval_probability_before, "Before "), unsafe_allow_html=True)
        with sc2:
            st.markdown(f"**Approval Chance After Corrections:** {result.approval_probability_after:.0f}%")
            st.markdown(_score_bar(result.approval_probability_after, "After "), unsafe_allow_html=True)

        if result.approval_probability_after > result.approval_probability_before:
            delta = result.approval_probability_after - result.approval_probability_before
            st.success(f"⬆️ **+{delta:.0f}% boost** after Critic self-correction added missing affidavit & NPCI timeline.")

        # Audio Read-Aloud ("Listen to Action Plan")
        st.markdown(f"#### {t('listen_title', lang_code)}")
        st.caption(t("listen_desc", lang_code))
        if lang_code == "hi":
            render_audio_read_aloud(spoken_hi, "hi-IN", "🔊 कार्य योजना सुनें (हिंदी)")
        else:
            render_audio_read_aloud(spoken_summary, "en-IN", "🔊 Listen to Action Plan (English)")

        # HITL Banner & Dispatch Buttons
        if result.hitl_flag:
            st.markdown(
                '<div class="hitl-banner">'
                "<strong>🚨 Human-in-the-Loop Approval Gate</strong><br/>"
                "Safeguard triggered — requires officer sign-off before portal dispatch:"
                "</div>",
                unsafe_allow_html=True,
            )
            for r in result.hitl_reasons:
                st.warning(f"⚠️ {r}")

            h1, h2 = st.columns(2)
            with h1:
                if st.button("✅ Approve & Dispatch to Portal", type="primary", use_container_width=True):
                    st.success("✅ **DISPATCHED** — Appeal petition sent to CPGRAMS / State DBT Portal.")
                    st.balloons()
            with h2:
                if st.button("🔴 Escalate to Officer", use_container_width=True):
                    st.info("📤 **ESCALATED** — Forwarded to District Nodal Officer. View in **Officer / CSC Dashboard** tab.")
        elif verdict != "REJECT_INELIGIBLE_ROUTE_ALTERNATIVE":
            if st.button("✅ Approve & Dispatch to Portal", type="primary", use_container_width=True):
                st.success("✅ **DISPATCHED** — Appeal petition sent to CPGRAMS / State DBT Portal.")
                st.balloons()

        st.divider()

        # Bilingual Appeal Letter + Printable HTML & TXT Downloads
        hl, hr = st.columns([1.4, 1])
        with hl:
            letter_lang = st.radio("Appeal Letter Language", ["English", "हिंदी (Hindi Summary)"], horizontal=True)
        with hr:
            st.caption(
                f"✨ Enhanced by **{result.llm_model_used}**" if result.llm_enhanced
                else "⚡ Verified Deterministic Legal Template"
            )

        letter_text = result.appeal_letter if letter_lang == "English" else result.appeal_letter_hindi_summary
        st.markdown(f'<div class="appeal-box">{letter_text}</div>', unsafe_allow_html=True)

        dl1, dl2 = st.columns(2)
        with dl1:
            st.download_button(
                t("download_txt", lang_code),
                letter_text,
                file_name=f"NyayaSetu_Appeal_{result.case_id}.txt",
                mime="text/plain",
                use_container_width=True,
            )
        with dl2:
            printable_html = build_printable_appeal_html(result, csc_info)
            st.download_button(
                t("download_html", lang_code),
                printable_html,
                file_name=f"NyayaSetu_Official_Petition_{result.case_id}.html",
                mime="text/html",
                use_container_width=True,
            )

        if result.alternative_schemes:
            st.divider()
            st.markdown("#### 🔄 Recommended Alternative Schemes")
            for alt in result.alternative_schemes:
                st.markdown(
                    f'<div class="alt-card">'
                    f"<strong>{alt['scheme_name']}</strong><br/>"
                    f"{alt['description']}<br/>"
                    f"<em>Eligibility:</em> {alt['eligibility_hint']}<br/>"
                    f"<em>Benefit:</em> {alt['benefit']} &nbsp;|&nbsp; "
                    f"<em>How to apply:</em> {alt['how_to_apply']}"
                    f"</div>",
                    unsafe_allow_html=True,
                )

        with st.expander("📦 Machine-Readable Civic API Action Payload (JSON)", expanded=False):
            st.json(result.action_payload)


# ───────────────────────────────────────────────────────
#  TAB 2: TRACK APPLICATION
# ───────────────────────────────────────────────────────
with tab_track:
    st.markdown(f"### {t('track_title', lang_code)}")
    st.caption(t("track_sub", lang_code))

    tracked = st.session_state["tracked_apps"]
    available_ids = list(tracked.keys())

    tc1, tc2 = st.columns([2, 1])
    with tc1:
        lookup_id = st.text_input("Application / Reference ID", value=available_ids[0] if available_ids else "")
    with tc2:
        quick_pick = st.selectbox("Or select a recent ID", available_ids)

    active_id = lookup_id.strip() if lookup_id.strip() in tracked else quick_pick

    if active_id in tracked:
        rec = tracked[active_id]
        st.markdown(
            f'<div class="civic-card">'
            f'<div class="citizen-name">Application ID: {rec["app_id"]} — {rec["citizen_name"]}</div>'
            f'<div class="citizen-meta">'
            f'📍 {rec["district_state"]} &nbsp;|&nbsp; 🏛️ <strong>{rec["scheme"]}</strong> &nbsp;|&nbsp; '
            f'💰 ₹{rec["grant_amount"]:,.0f}<br/>'
            f'📌 <strong>Current Status:</strong> {rec["status"]}<br/>'
            f'👮 <strong>Officer / Portal Status:</strong> {rec["officer_decision"]}'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        col_m, col_n = st.columns(2)
        with col_m:
            st.markdown("#### 📋 Missing / Flagged Document Checklist")
            for doc in rec.get("missing_docs", []):
                st.markdown(f"- ⚠️ {doc}")
        with col_n:
            st.markdown("#### 🧭 Recommended Next Steps")
            for idx, step in enumerate(rec.get("next_steps", []), 1):
                st.markdown(f"{idx}. {step}")

        if rec.get("officer_remarks"):
            st.info(f"**Officer Remarks:** {rec['officer_remarks']}")
    else:
        st.warning("No matching Application ID found in this session.")


# ───────────────────────────────────────────────────────
#  TAB 3: DISTRICT OFFICER / CSC OPERATOR DASHBOARD
# ───────────────────────────────────────────────────────
with tab_officer:
    st.markdown(f"### {t('officer_title', lang_code)}")
    st.caption(t("officer_sub", lang_code))

    records = list(st.session_state["tracked_apps"].values())
    total_cases = len(records)
    escalated_count = sum(1 for r in records if r.get("hitl_escalated"))
    pending_count = sum(1 for r in records if "Pending" in r.get("officer_decision", ""))
    total_grant = sum(r.get("grant_amount", 0) for r in records)

    oc1, oc2, oc3, oc4 = st.columns(4)
    oc1.markdown(_kpi(total_cases, "Total Audited Cases"), unsafe_allow_html=True)
    oc2.markdown(_kpi(escalated_count, "HITL Escalated Cases"), unsafe_allow_html=True)
    oc3.markdown(_kpi(pending_count, "Pending Officer Reviews"), unsafe_allow_html=True)
    oc4.markdown(_kpi(f"₹{total_grant:,.0f}", "Total Grant Value"), unsafe_allow_html=True)

    st.markdown("")
    f1, f2, f3 = st.columns(3)
    with f1:
        scheme_filter = st.selectbox("Filter by Scheme", ["All"] + list(SCHEME_DATABASE.keys()))
    with f2:
        esc_filter = st.selectbox("Filter by Escalation", ["All", "Escalated Only", "Non-Escalated"])
    with f3:
        status_filter = st.selectbox("Filter by Review Status", ["All", "Pending", "Approved", "Revision Requested", "Closed"])

    filtered = []
    for r in records:
        if scheme_filter != "All" and r["scheme"] != scheme_filter:
            continue
        if esc_filter == "Escalated Only" and not r.get("hitl_escalated"):
            continue
        if esc_filter == "Non-Escalated" and r.get("hitl_escalated"):
            continue
        if status_filter != "All" and status_filter.lower() not in r.get("officer_decision", "").lower():
            continue
        filtered.append(r)

    if not filtered:
        st.info("No cases match the selected filters.")
    else:
        for rec in filtered:
            aid = rec["app_id"]
            esc_tag = "🚨 HITL ESCALATED" if rec.get("hitl_escalated") else "Standard"
            with st.expander(f"{aid} · {rec['citizen_name']} ({rec['scheme']} · ₹{rec['grant_amount']:,.0f}) — {rec['officer_decision']} [{esc_tag}]", expanded=rec.get("hitl_escalated", False)):
                st.markdown(f"**District / State:** {rec['district_state']}  |  **Audit Status:** {rec['status']}")
                st.markdown("**AI-Drafted Appeal Summary:**")
                st.text(rec.get("appeal_preview", ""))

                remarks = st.text_input(
                    "Officer Remarks",
                    value=rec.get("officer_remarks", ""),
                    key=f"rem_{aid}",
                    placeholder="Add verification notes or revision instructions...",
                )
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("✅ Approve Appeal", key=f"app_{aid}", type="primary", use_container_width=True):
                        st.session_state["tracked_apps"][aid]["officer_decision"] = "Approved by Officer"
                        st.session_state["tracked_apps"][aid]["officer_remarks"] = remarks
                        st.success(f"Approved {aid} for portal dispatch!")
                        st.rerun()
                with b2:
                    if st.button("🚩 Request Revision / Flag", key=f"rev_{aid}", use_container_width=True):
                        st.session_state["tracked_apps"][aid]["officer_decision"] = "Revision Requested"
                        st.session_state["tracked_apps"][aid]["officer_remarks"] = remarks
                        st.warning(f"Flagged {aid} for revision.")
                        st.rerun()
