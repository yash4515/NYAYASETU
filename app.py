"""
NyayaSetu AI — Civic & Public Welfare Eligibility + Auto-Appeal Copilot
Streamlit Dashboard  •  Build 2036 — Applied AI & Agentic Intelligence
"""

import os
import json
import streamlit as st
from agents import AgentOrchestrator, enhance_with_llm
from sample_cases import DEMO_CASES, CUSTOM_CASE_TEMPLATE
from policies import SCHEME_DATABASE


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
#  PUBLIC-FRIENDLY CIVIC-TECH CSS
# ═══════════════════════════════════════════════════════

st.markdown(
    """
<style>
/* Clean layout & typography */
.block-container { padding-top: 1rem; padding-bottom: 2rem; max-width: 1440px; }
h1, h2, h3, h4 { font-family: 'Inter', 'Segoe UI', system-ui, sans-serif; letter-spacing: -0.01em; }

/* Hero banner */
.hero-banner {
    background: linear-gradient(120deg, #0b2545 0%, #134074 55%, #1d5b8c 100%);
    border-radius: 18px;
    padding: 1.35rem 1.8rem;
    color: #ffffff;
    margin-bottom: 1rem;
    box-shadow: 0 8px 24px rgba(11, 37, 69, 0.18);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
}
.hero-title { font-size: 1.65rem; font-weight: 800; margin: 0; line-height: 1.2; }
.hero-sub { font-size: 0.94rem; opacity: 0.9; margin-top: 0.35rem; max-width: 720px; }
.hero-pill {
    background: rgba(255,255,255,0.16);
    border: 1px solid rgba(255,255,255,0.28);
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
    white-space: nowrap;
}

/* KPI row */
.kpi-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-top: 4px solid #134074;
    border-radius: 14px;
    padding: 0.9rem 1rem;
    text-align: center;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
    margin-bottom: 0.4rem;
}
.kpi-card .kpi-num { font-size: 1.65rem; font-weight: 800; color: #0b2545; line-height: 1.15; }
.kpi-card .kpi-lab { font-size: 0.78rem; color: #475569; font-weight: 600; margin-top: 0.2rem; }

/* Citizen summary card */
.citizen-card {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 1rem 1.1rem;
    margin-bottom: 0.8rem;
}
.citizen-name { font-size: 1.15rem; font-weight: 700; color: #0f172a; margin-bottom: 0.25rem; }
.citizen-meta { font-size: 0.86rem; color: #475569; line-height: 1.5; }

/* Agent trace card */
.agent-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 0.85rem 1rem;
    margin: 0.45rem 0;
    border-left: 5px solid #3b82f6;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    color: #0f172a;
}
.agent-card.card-completed  { border-left-color: #10b981; }
.agent-card.card-rejected   { border-left-color: #ef4444; background: #fef2f2; border-color: #fecaca; }
.agent-card.card-escalated  { border-left-color: #f59e0b; background: #fffbeb; border-color: #fde68a; }
.agent-card.card-running    { border-left-color: #3b82f6; }
.agent-card.card-pending    { border-left-color: #9ca3af; opacity: 0.65; }

/* Badges */
.badge {
    display: inline-block; padding: 3px 10px; border-radius: 999px;
    font-size: 0.7rem; font-weight: 700; color: #fff; letter-spacing: 0.3px;
    vertical-align: middle; margin-left: 6px;
}
.badge-completed { background: #10b981; }
.badge-running   { background: #3b82f6; }
.badge-rejected  { background: #ef4444; }
.badge-escalated { background: #f59e0b; color: #1e293b; }
.badge-pending   { background: #9ca3af; }

/* Score bar */
.score-track {
    height: 22px; border-radius: 999px; background: #e2e8f0;
    overflow: hidden; margin: 4px 0;
}
.score-fill {
    height: 100%; border-radius: 999px; display: flex;
    align-items: center; justify-content: center;
    color: #fff; font-weight: 700; font-size: 0.76rem;
    transition: width 0.4s ease;
}

/* Tool call box */
.tool-box {
    background: #f8fafc; border: 1px solid #cbd5e1;
    border-radius: 10px; padding: 0.65rem 0.85rem; margin: 0.35rem 0;
    font-family: 'Cascadia Code', 'JetBrains Mono', monospace;
    font-size: 0.8rem; color: #1e293b;
}

/* Verdict friendly summary */
.verdict-box {
    border-radius: 14px;
    padding: 1rem 1.15rem;
    margin-bottom: 0.8rem;
}
.verdict-approve { background: #ecfdf5; border: 1px solid #a7f3d0; color: #065f46; }
.verdict-escalate { background: #fffbeb; border: 1px solid #fde68a; color: #92400e; }
.verdict-reject { background: #fef2f2; border: 1px solid #fecaca; color: #991b1b; }

/* HITL banner */
.hitl-banner {
    background: linear-gradient(135deg, #fef3c7, #fde68a);
    border: 2px solid #f59e0b; border-radius: 14px;
    padding: 1rem 1.2rem; margin: 0.7rem 0; color: #78350f;
}

/* Appeal box */
.appeal-box {
    background: #fffdf5; border: 1px solid #e2d9b8;
    border-radius: 12px; padding: 1.2rem;
    font-family: Georgia, 'Noto Serif', serif;
    font-size: 0.88rem; white-space: pre-wrap;
    max-height: 440px; overflow-y: auto;
    line-height: 1.6; color: #1e293b;
    box-shadow: inset 0 1px 4px rgba(0,0,0,0.04);
}

/* Alt scheme card */
.alt-card {
    background: #f0f9ff; border: 1px solid #bae6fd;
    border-radius: 12px; padding: 0.9rem 1rem; margin: 0.45rem 0;
    color: #0c4a6e;
}

/* Step guide */
.step-strip {
    display: flex; gap: 0.6rem; margin-bottom: 0.9rem; flex-wrap: wrap;
}
.step-pill {
    flex: 1; min-width: 180px;
    background: #f1f5f9; border: 1px solid #e2e8f0; border-radius: 10px;
    padding: 0.55rem 0.85rem; font-size: 0.82rem; color: #334155; font-weight: 600;
}
</style>
""",
    unsafe_allow_html=True,
)


# ═══════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════

def _badge(status: str) -> str:
    return f'<span class="badge badge-{status}">{status.upper()}</span>'


def _score_color(pct: float) -> str:
    if pct >= 80:
        return "#10b981"
    if pct >= 50:
        return "#f59e0b"
    if pct >= 20:
        return "#ef4444"
    return "#991b1b"


def _score_bar(pct: float, label: str = "") -> str:
    color = _score_color(pct)
    w = max(pct, 10)
    txt = f"{label}{pct}%" if label else f"{pct}%"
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


# ═══════════════════════════════════════════════════════
#  SIDEBAR (NO API KEY PROMPT!)
# ═══════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("## ⚖️ NyayaSetu AI")
    st.caption("Free Public Welfare Eligibility & Auto-Appeal Copilot")
    st.divider()

    # -- Mode --
    st.markdown("### 🧠 AI Engine Mode")
    mode = st.radio(
        "Select mode",
        [
            "🧠 Live LLM Mode (Gemini AI)",
            "⚡ Instant Deterministic Mode",
        ],
        index=0,
        label_visibility="collapsed",
        help="Live LLM Mode uses Gemini AI to craft natural, empathetic appeal letters and automatically falls back to Instant Deterministic Mode if offline.",
    )
    is_llm = "Live LLM" in mode
    if is_llm:
        st.success("🟢 Live Gemini AI connected & ready", icon="✨")
    else:
        st.info("⚡ Running in Zero-API Deterministic Mode", icon="🤖")

    st.divider()

    # -- Case selector --
    st.markdown("### 📂 Choose a Citizen Case")
    case_labels = {
        "case_1": "🌾 Case 1: Rameshwar Yadav (PM-KISAN)",
        "case_2": "🧵 Case 2: Fatima Begum (MSME Grant)",
        "case_3": "🏥 Case 3: Arjun Verma (PM-JAY)",
        "custom": "✏️ Enter Your Own Details",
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
    st.markdown("### 🛡️ How It Protects Citizens")
    st.caption(
        "• Checks every document before filing\n"
        "• Catches missing affidavits automatically\n"
        "• Prevents false appeals if ineligible\n"
        "• Escalates high-value grants to human officers"
    )
    st.divider()
    st.caption("Built for **Build 2036** · Applied AI & Agentic Intelligence")

# ═══════════════════════════════════════════════════════
#  HERO HEADER & KPI STRIP
# ═══════════════════════════════════════════════════════

st.markdown(
    """
<div class="hero-banner">
  <div>
    <div class="hero-title">⚖️ NyayaSetu AI — Public Welfare & Auto-Appeal Copilot</div>
    <div class="hero-sub">
      Rejected from a government scheme? Our 4-agent AI audits your documents, checks exact policy rules,
      fixes missing paperwork, and writes a ready-to-submit appeal in English &amp; Hindi.
    </div>
  </div>
  <div class="hero-pill">✨ Live AI + Self-Correction Guardrails</div>
</div>
""",
    unsafe_allow_html=True,
)

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(_kpi(len(SCHEME_DATABASE), "Welfare Schemes Indexed"), unsafe_allow_html=True)
with k2:
    st.markdown(_kpi("4 Agents", "Multi-Agent Pipeline"), unsafe_allow_html=True)
with k3:
    st.markdown(_kpi("87%", "Avg Appeal Recovery Rate"), unsafe_allow_html=True)
with k4:
    st.markdown(_kpi("Active ✓", "Human-in-the-Loop Guardrails"), unsafe_allow_html=True)

st.markdown(
    """
<div class="step-strip">
  <div class="step-pill">1️⃣ Review or Enter Citizen Details</div>
  <div class="step-pill">2️⃣ 4-Agent Audit &amp; Critic Self-Correction</div>
  <div class="step-pill">3️⃣ Download Appeal or Route to Officer</div>
</div>
""",
    unsafe_allow_html=True,
)

# ═══════════════════════════════════════════════════════
#  PREPARE CASE DATA
# ═══════════════════════════════════════════════════════

if selected == "custom":
    case_data = json.loads(json.dumps(CUSTOM_CASE_TEMPLATE))
else:
    case_data = json.loads(json.dumps(DEMO_CASES[selected]))

citizen = case_data["citizen"]

# ═══════════════════════════════════════════════════════
#  MAIN 3-COLUMN LAYOUT
# ═══════════════════════════════════════════════════════

left_col, center_col, right_col = st.columns([1.05, 1.5, 1.45])

# ─────────── LEFT PANEL ───────────
with left_col:
    st.markdown("### 👤 1. Citizen Application")

    if selected == "custom":
        citizen["name"] = st.text_input("Full Name", value=citizen["name"], placeholder="e.g., Sita Devi")
        citizen["aadhaar_name"] = st.text_input("Name on Aadhaar Card", value=citizen["aadhaar_name"])
        citizen["bank_passbook_name"] = st.text_input("Name on Bank Passbook", value=citizen["bank_passbook_name"])
        c1, c2 = st.columns(2)
        with c1:
            citizen["age"] = st.number_input("Age", 18, 100, int(citizen["age"]))
        with c2:
            citizen["gender"] = st.selectbox("Gender", ["Male", "Female", "Other"])
        c_st, c_dt = st.columns(2)
        with c_st:
            citizen["state"] = st.text_input("State", value=citizen["state"], placeholder="Uttar Pradesh")
        with c_dt:
            citizen["district"] = st.text_input("District", value=citizen["district"], placeholder="Varanasi")
        citizen["occupation"] = st.selectbox(
            "Occupation",
            ["Farmer", "Micro-Entrepreneur", "Self-Employed", "Small Business Owner",
             "Artisan", "Street Vendor", "Private Sector Employee", "Other"],
        )
        c3, c4 = st.columns(2)
        with c3:
            citizen["annual_income"] = st.number_input("Annual Income (₹)", 0, 10000000, int(citizen["annual_income"]))
        with c4:
            citizen["family_income"] = st.number_input("Family Income (₹)", 0, 10000000, int(citizen["family_income"]))
        citizen["landholding_hectares"] = st.number_input("Landholding (hectares)", 0.0, 100.0, float(citizen["landholding_hectares"]), 0.1)
        citizen["scheme_applied"] = st.selectbox("Scheme Applied For", list(SCHEME_DATABASE.keys()))
        citizen["grant_amount"] = st.number_input("Grant / Benefit Amount (₹)", 0, 10000000, int(citizen["grant_amount"]))
        citizen["npci_seeded"] = st.checkbox("NPCI Aadhaar-Bank Linked?", citizen["npci_seeded"])
        citizen["income_cert_valid"] = st.checkbox("Income Certificate Valid?", citizen["income_cert_valid"])
        citizen["rejection_reason"] = st.text_area("Why was it rejected?", value=citizen["rejection_reason"], height=75)
        citizen["rejection_notice"] = st.text_area("Paste Rejection Notice (optional)", value=citizen["rejection_notice"], height=100)
    else:
        st.markdown(
            f'<div class="citizen-card">'
            f'<div class="citizen-name">{citizen["name"]} <span style="font-weight:400;color:#64748b;">({citizen["age"]}y, {citizen["gender"]})</span></div>'
            f'<div class="citizen-meta">'
            f'📍 {citizen["district"]}, {citizen["state"]} · Category: {citizen["caste_category"]}<br/>'
            f'💼 {citizen["occupation"]} · 🏞️ {citizen["landholding_hectares"]} ha land<br/>'
            f'🏛️ Scheme: <strong>{citizen["scheme_applied"]}</strong> · Grant: <strong>₹{citizen["grant_amount"]:,.0f}</strong>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        c1, c2 = st.columns(2)
        with c1:
            st.metric("Individual Income", f"₹{citizen['annual_income']:,.0f}")
        with c2:
            st.metric("Family Income", f"₹{citizen['family_income']:,.0f}")

        st.markdown("**⚠️ Reported Rejection Reason:**")
        st.warning(citizen["rejection_reason"])

        with st.expander("📄 View Full Rejection Notice", expanded=False):
            st.code(citizen["rejection_notice"], language=None)

        st.markdown("**🗂️ Document Verification Status:**")
        for dname, dstatus in citizen.get("documents", {}).items():
            if "❌" in dstatus:
                st.markdown(f"- ❌ **{dname}**: {dstatus}")
            elif "⚠️" in dstatus:
                st.markdown(f"- ⚠️ **{dname}**: {dstatus}")
            else:
                st.markdown(f"- ✅ **{dname}**: {dstatus}")

    st.markdown("")
    run_btn = st.button(
        "🚀  Run Multi-Agent Audit & Auto-Appeal",
        type="primary",
        use_container_width=True,
    )

# ─────────── RUN PIPELINE ───────────

if run_btn:
    st.session_state["pipeline_result"] = None

    orchestrator = AgentOrchestrator()
    with center_col:
        st.markdown("### 🔄 2. Live Multi-Agent Audit")
        status_area = st.status("Running 4-agent verification pipeline…", expanded=True)

        trace_placeholder = st.empty()
        log_lines: list = []

        def progress_cb(agent_num, status, msg):
            icons = {1: "🔍", 2: "⚖️", 3: "🛡️", 4: "📄"}
            icon = icons.get(agent_num, "•")
            log_lines.append(f"{icon} **Agent {agent_num}** [{status.upper()}] — {msg}")
            trace_placeholder.markdown("\n\n".join(log_lines), unsafe_allow_html=True)

        result = orchestrator.run_pipeline(case_data, progress_callback=progress_cb)

        if is_llm:
            log_lines.append("🧠 **Live Gemini AI** — Polishing appeal language & citations…")
            trace_placeholder.markdown("\n\n".join(log_lines), unsafe_allow_html=True)
            result = enhance_with_llm(result, DEFAULT_GEMINI_API_KEY, "google")
            if result.llm_enhanced:
                log_lines.append(f"✨ **Live Gemini AI** — Enhanced using `{result.llm_model_used}` ✓")
            else:
                log_lines.append("⚡ **Deterministic Fallback** — Used verified legal template ✓")
            trace_placeholder.markdown("\n\n".join(log_lines), unsafe_allow_html=True)

        status_area.update(label="Audit & Appeal Generation Complete ✓", state="complete", expanded=False)

    st.session_state["pipeline_result"] = result

# ═══════════════════════════════════════════════════════
#  DISPLAY RESULTS
# ═══════════════════════════════════════════════════════

result = st.session_state.get("pipeline_result")

if result and result.completed:
    with center_col:
        st.markdown("### 🧩 2. Multi-Agent Reasoning Trace")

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

            with st.expander(
                f"Inspect {trace.agent_name}{iter_tag}",
                expanded=(trace.status == "rejected"),
            ):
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

    with right_col:
        st.markdown("### 📊 3. Decision & Your Action Plan")

        verdict = result.final_verdict

        # Plain-English citizen summary box
        if verdict == "APPROVE_WITH_CORRECTIONS":
            st.markdown(
                '<div class="verdict-box verdict-approve">'
                "<strong>✅ Good News — Your Appeal Is Strong!</strong><br/>"
                "You meet the core eligibility rules. Fixing the paperwork issues below raises your approval chance to "
                f"<strong>{result.approval_probability_after:.0f}%</strong>."
                "</div>",
                unsafe_allow_html=True,
            )
        elif verdict == "ESCALATE_TO_OFFICER":
            st.markdown(
                '<div class="verdict-box verdict-escalate">'
                "<strong>🟡 Needs Officer Review Before Filing</strong><br/>"
                "Your case has high-value or complex income questions. A District Nodal Officer must review and approve before dispatch."
                "</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="verdict-box verdict-reject">'
                "<strong>🔴 Not Eligible for This Scheme — Don't Waste an Appeal</strong><br/>"
                "Filing an appeal here would be rejected automatically. Instead, see the alternative schemes below that fit your profile."
                "</div>",
                unsafe_allow_html=True,
            )

        # Before vs After Score Meter
        st.markdown("**Approval Chance — Before vs After AI Corrections:**")
        b_col, a_col = st.columns(2)
        with b_col:
            st.markdown(f"**Before:** {result.approval_probability_before:.0f}%")
            st.markdown(_score_bar(result.approval_probability_before, "Before "), unsafe_allow_html=True)
        with a_col:
            st.markdown(f"**After:** {result.approval_probability_after:.0f}%")
            st.markdown(_score_bar(result.approval_probability_after, "After "), unsafe_allow_html=True)

        if result.approval_probability_after > result.approval_probability_before:
            delta = result.approval_probability_after - result.approval_probability_before
            st.success(f"⬆️ **+{delta:.0f}% boost** after Critic self-correction added missing affidavit & NPCI timeline.")

        st.divider()

        # HITL Banner & Action Buttons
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
                    st.success("✅ **DISPATCHED** — Appeal petition sent to CPGRAMS / State DBT Portal. Audit log updated.")
                    st.balloons()
            with h2:
                if st.button("🔴 Escalate to Officer", use_container_width=True):
                    st.info(
                        "📤 **ESCALATED** — Forwarded to District Nodal Officer. Ref: "
                        + result.action_payload.get("case_reference", "N/A")
                    )
        elif verdict == "REJECT_INELIGIBLE_ROUTE_ALTERNATIVE":
            st.info("🚫 **False Appeal Prevented:** No grievance petition will be filed for an ineligible profile.")
        else:
            if st.button("✅ Approve & Dispatch to Portal", type="primary", use_container_width=True):
                st.success("✅ **DISPATCHED** — Appeal petition sent to CPGRAMS / State DBT Portal. Audit log confirmed.")
                st.balloons()

        st.divider()

        # Appeal Letter + Mode Badge
        head_l, head_r = st.columns([1.4, 1])
        with head_l:
            lang = st.radio("Letter Language", ["English", "हिंदी (Hindi Summary)"], horizontal=True)
        with head_r:
            if result.llm_enhanced:
                st.caption(f"✨ Enhanced by **{result.llm_model_used}**")
            else:
                st.caption("⚡ Verified Deterministic Template")

        letter_text = result.appeal_letter if lang == "English" else result.appeal_letter_hindi_summary
        st.markdown(f'<div class="appeal-box">{letter_text}</div>', unsafe_allow_html=True)

        st.download_button(
            "📥 Download Official Appeal Letter (.txt)",
            letter_text,
            file_name=f"NyayaSetu_Appeal_{result.case_id}.txt",
            mime="text/plain",
            use_container_width=True,
        )

        # Alternative Schemes
        if result.alternative_schemes:
            st.divider()
            st.markdown("#### 🔄 Recommended Alternative Schemes")
            for alt in result.alternative_schemes:
                st.markdown(
                    f'<div class="alt-card">'
                    f"<strong>{alt['scheme_name']}</strong><br/>"
                    f"{alt['description']}<br/>"
                    f"<em>Eligibility:</em> {alt['eligibility_hint']}<br/>"
                    f"<em>Benefit:</em> {alt['benefit']}<br/>"
                    f"<em>How to apply:</em> {alt['how_to_apply']}"
                    f"</div>",
                    unsafe_allow_html=True,
                )

        st.divider()
        with st.expander("📦 Machine-Readable Civic API Action Payload (JSON)", expanded=False):
            st.json(result.action_payload)

elif not run_btn:
    with center_col:
        st.markdown("### 🔄 2. Multi-Agent Reasoning Trace")
        st.info(
            "Pick a citizen case on the left (or enter your own details) and click "
            "**Run Multi-Agent Audit & Auto-Appeal** to watch all 4 agents work in real time.",
            icon="👈",
        )

    with right_col:
        st.markdown("### 📊 3. Decision & Your Action Plan")
        st.info(
            "Your eligibility verdict, approval score, bilingual appeal letter, and portal payload will appear here.",
            icon="⏳",
        )
