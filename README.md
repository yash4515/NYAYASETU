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
├── app.py              # Streamlit UI dashboard
├── agents.py           # 4-agent pipeline + orchestrator
├── policies.py         # Embedded government welfare policy rulebook
├── sample_cases.py     # 3 pre-loaded demo cases
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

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
