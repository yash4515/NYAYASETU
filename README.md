# ⚖️ NyayaSetu AI — Civic & Public Welfare Eligibility + Auto-Appeal Copilot

> **Build 2036 — Applied AI & Agentic Intelligence Track**

NyayaSetu AI is a multi-agent civic-tech copilot that helps Indian citizens understand their welfare scheme eligibility, automatically audits rejection notices, and generates ready-to-submit grievance redressal appeal petitions — all with built-in self-correction, compliance guardrails, and human-in-the-loop escalation.

---

## 🚀 Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

That's it. The app works **instantly in Deterministic Mode** with zero API keys.  
Optionally, toggle to **Live LLM Mode** in the sidebar and enter a Gemini or OpenAI API key for AI-enhanced appeal letter generation.

---

## 🏗️ Multi-Agent Architecture

| Agent | Role | Key Tool Calls |
|-------|------|----------------|
| 🔍 **DocumentAuditorAgent** | Intake & Document Cross-Verification | `extract_and_cross_verify_fields()` |
| ⚖️ **PolicyReasoningAgent** | Scheme Eligibility Evaluation | `query_scheme_policy_db()`, `calculate_approval_probability()` |
| 🛡️ **CriticComplianceAgent** | Adversarial Review & Self-Correction Loop | Rejects weak drafts, forces revision |
| 📄 **AutoAppealExecutorAgent** | Appeal Letter & API Payload Generation | HITL escalation, JSON dispatch payload |

### Self-Correction Feedback Loop
Agent 3 (Critic) reviews Agent 2's output. If compliance issues are found (e.g., missing affidavit, weak clause citations), Agent 3 **rejects the draft** and forces Agent 2 to revise. Both iterations are displayed in the UI.

---

## 📋 Pre-loaded Demo Cases

| # | Citizen | Scheme | Demonstrates |
|---|---------|--------|-------------|
| 1 | Rameshwar Yadav (Farmer, UP) | PM-KISAN | Self-correction loop (22% → 94%) |
| 2 | Fatima Begum (Micro-Entrepreneur, UP) | MSME Micro-Grant | HITL escalation (₹1.5L grant) |
| 3 | Arjun Verma (Employee, MP) | PM-JAY | Genuine ineligibility + alt scheme routing |

---

## 📁 Project Structure

```
├── .streamlit/config.toml  # Light Indian civic-portal theme
├── app.py                  # 3-tab Streamlit UI (Audit & Appeal, Track, Officer/CSC)
├── agents.py               # 4-agent pipeline + orchestrator
├── i18n.py                 # Full English / Hindi UI translations
├── utils.py                # Notice extraction, audio read-aloud, printable HTML & tracking
├── policies.py             # Embedded government welfare policy rulebook
├── sample_cases.py         # 3 pre-loaded demo cases
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

---

## ✨ Key Civic & Operator Features

- **Light Indian e-Governance Theme**: Warm cream & saffron UI inspired by MyScheme and UMANG, with no mandatory citizen login wall.
- **Full Bilingual UI (English / हिंदी)**: Instant language toggle across headings, tabs, KPIs, and appeal outputs.
- **Document / Rejection Notice Extraction**: Upload `.png`, `.jpg`, `.pdf`, or `.txt` notices (or paste text) to auto-extract rejection reasons and mismatches.
- **Audio Read-Aloud ("Listen to Action Plan")**: Browser speech synthesis in English (`en-IN`) and Hindi (`hi-IN`).
- **Track Application & Officer / CSC Dashboard**: Look up Application IDs, attach CSC / Jan Seva Kendra operator details, and review/approve or flag escalated grants.
- **Printable Official Petition**: Downloadable `.html` print-ready petition with checklist and signature/thumbprint block, plus `.txt` export.

---

## 🔐 Schemes Covered

- **PM-KISAN Samman Nidhi** — Small/Marginal Farmer Income Support
- **Ayushman Bharat PM-JAY** — Healthcare Coverage
- **PM Mudra / State MSME Micro-Grant** — Livelihood Support

---

## ⚙️ Modes

- **Instant Deterministic Agent Mode**: Zero-API fallback with full multi-agent pipeline, hardcoded policy logic, and deterministic appeal generation. Works immediately out of the box.
- **Live LLM Mode**: Enter a Google Gemini or OpenAI API key to enhance appeal letter generation with AI. Falls back to deterministic mode if the API call fails.

---

## 📜 License

Built for the Build 2036 Hackathon. MIT License.
