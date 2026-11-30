"""
NyayaSetu AI — Modular Utilities
- Rejection Notice / Document Extraction (LLM + Deterministic fallback)
- Browser Speech Synthesis ("Listen to Action Plan")
- Printable Official Appeal Petition HTML Generator
- Application Tracking & Officer Dashboard Seed Data
"""

import re
import json
import html
from datetime import datetime
from typing import Dict, List, Optional, Any
import streamlit.components.v1 as components


# ═══════════════════════════════════════════════════════════════
#  1. DOCUMENT / REJECTION NOTICE EXTRACTION
# ═══════════════════════════════════════════════════════════════

def extract_rejection_notice(
    file_bytes: Optional[bytes] = None,
    file_name: str = "",
    mime_type: str = "",
    raw_text: str = "",
    use_llm: bool = False,
    api_key: str = "",
) -> Dict[str, Any]:
    """
    Extract citizen name, scheme, rejection reason, and discrepancies
    from an uploaded file (image/PDF/txt) or pasted text.
    Uses Gemini when use_llm=True and api_key is available, with deterministic fallback.
    """
    decoded_text = raw_text.strip()
    if file_bytes and not decoded_text:
        if mime_type.startswith("text/") or file_name.lower().endswith(".txt"):
            decoded_text = file_bytes.decode("utf-8", errors="ignore").strip()

    if use_llm and api_key and (file_bytes or decoded_text):
        try:
            from google import genai  # type: ignore
            from google.genai import types  # type: ignore

            client = genai.Client(api_key=api_key)
            prompt = (
                "Extract structured fields from this Indian government welfare rejection notice. "
                "Return ONLY valid JSON with keys: "
                "citizen_name (string), scheme_applied (one of PM-KISAN, PM-JAY, MSME-MUDRA, or empty), "
                "application_id (string), rejection_reason (string), "
                "discrepancies (list of short strings), extracted_text (string summary)."
            )
            contents: List[Any] = [prompt]
            if file_bytes and mime_type and not mime_type.startswith("text/"):
                contents.append(types.Part.from_bytes(data=file_bytes, mime_type=mime_type))
            if decoded_text:
                contents.append(f"\nNotice Text:\n{decoded_text}")

            for model_name in ("gemini-3.8-flash", "gemini-2.5-flash"):
                try:
                    resp = client.models.generate_content(model=model_name, contents=contents)
                    if resp and resp.text:
                        cleaned = resp.text.strip()
                        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.DOTALL)
                        parsed = json.loads(cleaned)
                        parsed["source"] = f"Live Gemini ({model_name})"
                        return parsed
                except Exception:
                    continue
        except Exception:
            pass

    # Deterministic regex/keyword fallback
    text_to_scan = decoded_text or (
        f"[Uploaded file: {file_name}]" if file_name else ""
    )
    lower = text_to_scan.lower()

    scheme = ""
    if "kisan" in lower or "pm-kisan" in lower:
        scheme = "PM-KISAN"
    elif "ayushman" in lower or "pm-jay" in lower or "pmjay" in lower:
        scheme = "PM-JAY"
    elif "mudra" in lower or "msme" in lower or "udyam" in lower:
        scheme = "MSME-MUDRA"

    app_id_match = re.search(r"Application\s*ID\s*[:\-]\s*([A-Z0-9\-]+)", text_to_scan, re.IGNORECASE)
    name_match = re.search(r"Applicant\s*[:\-]\s*([A-Za-z\s\.]+)", text_to_scan, re.IGNORECASE)

    discrepancies: List[str] = []
    if "mismatch" in lower or "name" in lower:
        discrepancies.append("Name mismatch detected between Aadhaar and Bank Passbook")
    if "npci" in lower or "seeding" in lower or "dbt" in lower:
        discrepancies.append("NPCI Aadhaar-Bank seeding inactive / DBT mapping missing")
    if "expired" in lower:
        discrepancies.append("Expired supporting certificate detected")
    if "income" in lower and ("exceed" in lower or "threshold" in lower or "ambiguity" in lower):
        discrepancies.append("Income threshold / clubbing issue flagged")
    if "secc" in lower:
        discrepancies.append("SECC-2011 database non-inclusion")

    reason = "; ".join(discrepancies) if discrepancies else (
        text_to_scan[:240] if text_to_scan else "Rejection notice uploaded — manual review recommended."
    )

    return {
        "citizen_name": name_match.group(1).strip().splitlines()[0] if name_match else "",
        "scheme_applied": scheme,
        "application_id": app_id_match.group(1).strip() if app_id_match else "",
        "rejection_reason": reason,
        "discrepancies": discrepancies,
        "extracted_text": text_to_scan or f"Processed file: {file_name}",
        "source": "Deterministic Extractor (Zero-API Fallback)",
    }


# ═══════════════════════════════════════════════════════════════
#  2. AUDIO READ-ALOUD ("LISTEN TO ACTION PLAN")
# ═══════════════════════════════════════════════════════════════

def render_audio_read_aloud(speech_text: str, lang_code: str = "en-IN", button_label: str = "🔊 Play Audio Summary") -> None:
    """Render an interactive browser Web Speech API player for citizens."""
    safe_text = json.dumps(speech_text)
    safe_lang = json.dumps(lang_code)
    safe_btn = html.escape(button_label)

    widget_html = f"""
    <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;
                background:#FFF4E5;border:1px solid #E6D5B8;border-radius:12px;padding:10px 14px;
                font-family:system-ui,sans-serif;">
      <button id="playBtn" onclick="speakActionPlan()"
              style="background:#E65100;color:#fff;border:none;border-radius:8px;
                     padding:8px 16px;font-weight:700;font-size:13px;cursor:pointer;">
        {safe_btn}
      </button>
      <button onclick="stopSpeech()"
              style="background:#fff;color:#1A365D;border:1px solid #CBD5E1;border-radius:8px;
                     padding:8px 14px;font-weight:600;font-size:13px;cursor:pointer;">
        ⏹ Stop
      </button>
      <span id="speechStatus" style="font-size:12px;color:#475569;">
        Ready — uses browser voice synthesis ({html.escape(lang_code)})
      </span>
    </div>
    <script>
      function speakActionPlan() {{
        const status = document.getElementById('speechStatus');
        if (!('speechSynthesis' in window)) {{
          status.innerText = 'Voice playback not supported in this browser.';
          return;
        }}
        window.speechSynthesis.cancel();
        const msg = new SpeechSynthesisUtterance({safe_text});
        msg.lang = {safe_lang};
        msg.rate = 0.95;
        msg.onstart = () => {{ status.innerText = '🔊 Speaking action plan...'; }};
        msg.onend = () => {{ status.innerText = '✅ Finished playback.'; }};
        msg.onerror = () => {{ status.innerText = '⚠️ Audio unavailable on this device.'; }};
        window.speechSynthesis.speak(msg);
      }}
      function stopSpeech() {{
        if ('speechSynthesis' in window) {{
          window.speechSynthesis.cancel();
        }}
        document.getElementById('speechStatus').innerText = '⏹ Stopped.';
      }}
    </script>
    """
    components.html(widget_html, height=68)


# ═══════════════════════════════════════════════════════════════
#  3. PRINTABLE OFFICIAL APPEAL PETITION (HTML)
# ═══════════════════════════════════════════════════════════════

def build_printable_appeal_html(state, csc_info: Optional[Dict[str, str]] = None) -> str:
    """Generate a clean, print-ready official petition HTML document."""
    c = state.citizen
    payload = state.action_payload or {}
    scheme_name = payload.get("scheme", {}).get("scheme_name", c.get("scheme_applied", ""))
    portal = payload.get("dispatch", {}).get("target_portal", "CPGRAMS / State DBT Portal")
    case_ref = payload.get("case_reference", state.case_id)
    date_str = datetime.now().strftime("%d %B %Y")

    csc_block = ""
    if csc_info and csc_info.get("enabled"):
        csc_block = f"""
        <div class="box">
          <strong>Assisted By — Common Service Centre (CSC / Jan Seva Kendra)</strong><br/>
          Operator Name: {html.escape(csc_info.get('operator_name') or 'N/A')} &nbsp;|&nbsp;
          CSC / VLE ID: {html.escape(csc_info.get('csc_id') or 'N/A')} &nbsp;|&nbsp;
          Center: {html.escape(csc_info.get('center_location') or 'N/A')}
        </div>
        """

    letter_escaped = html.escape(state.appeal_letter or "")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Official Appeal Petition — {html.escape(case_ref)}</title>
<style>
  body {{ font-family: Georgia, 'Times New Roman', serif; color: #1F2937; margin: 36px auto; max-width: 820px; line-height: 1.55; }}
  .header {{ border-bottom: 3px double #1A365D; padding-bottom: 12px; margin-bottom: 18px; display: flex; justify-content: space-between; align-items: flex-end; }}
  .header h1 {{ margin: 0; font-size: 20px; color: #1A365D; }}
  .meta {{ font-size: 13px; color: #475569; text-align: right; }}
  .info-grid {{ width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 14px; }}
  .info-grid td {{ border: 1px solid #CBD5E1; padding: 8px 10px; }}
  .info-grid td.label {{ background: #FFF4E5; font-weight: bold; width: 26%; color: #1A365D; }}
  .box {{ background: #FFFDF9; border: 1px solid #E6D5B8; padding: 10px 14px; margin: 14px 0; font-size: 13px; }}
  .petition-body {{ white-space: pre-wrap; font-size: 14px; background: #fff; border: 1px solid #E2E8F0; padding: 18px; margin-top: 14px; }}
  .sig-row {{ display: flex; justify-content: space-between; margin-top: 42px; font-size: 14px; }}
  .sig-box {{ width: 42%; border-top: 1px solid #334155; padding-top: 8px; text-align: center; }}
  .thumb-box {{ width: 150px; height: 70px; border: 1px dashed #64748B; display: flex; align-items: center; justify-content: center; font-size: 11px; color: #64748B; margin: 0 auto 6px; }}
  @media print {{ body {{ margin: 16px; }} .no-print {{ display: none; }} }}
</style>
</head>
<body>
  <div class="header">
    <div>
      <h1>FORMAL GRIEVANCE REDRESSAL &amp; WELFARE APPEAL PETITION</h1>
      <div style="font-size:13px;color:#E65100;font-weight:bold;">Generated via NyayaSetu AI Civic Copilot</div>
    </div>
    <div class="meta">
      Ref: <strong>{html.escape(case_ref)}</strong><br/>
      Date: {html.escape(date_str)}
    </div>
  </div>

  <table class="info-grid">
    <tr>
      <td class="label">Applicant Name</td><td>{html.escape(c.get('name',''))}</td>
      <td class="label">Scheme</td><td>{html.escape(scheme_name)}</td>
    </tr>
    <tr>
      <td class="label">District / State</td><td>{html.escape(c.get('district',''))}, {html.escape(c.get('state',''))}</td>
      <td class="label">Target Portal</td><td>{html.escape(portal)}</td>
    </tr>
    <tr>
      <td class="label">Aadhaar (Masked)</td><td>{html.escape(c.get('aadhaar_number','N/A'))}</td>
      <td class="label">Grant / Benefit</td><td>₹{c.get('grant_amount', 0):,.0f}</td>
    </tr>
  </table>

  {csc_block}

  <div class="petition-body">{letter_escaped}</div>

  <div class="sig-row">
    <div class="sig-box">
      <div class="thumb-box">Left Thumb Impression (LTI)<br/>(If Applicable)</div>
      <strong>Applicant Signature / Thumbprint</strong><br/>
      {html.escape(c.get('name',''))}
    </div>
    <div class="sig-box" style="padding-top: 78px;">
      <strong>Receiving Officer / CSC Stamp &amp; Date</strong>
    </div>
  </div>
</body>
</html>"""


# ═══════════════════════════════════════════════════════════════
#  4. INITIAL APPLICATION TRACKING & OFFICER QUEUE SEED
# ═══════════════════════════════════════════════════════════════

def build_initial_tracked_records() -> Dict[str, Dict[str, Any]]:
    """Seed the session tracker & officer queue with realistic sample applications."""
    return {
        "UP-PK-2024-00147": {
            "app_id": "UP-PK-2024-00147",
            "case_key": "case_1",
            "citizen_name": "Rameshwar Yadav",
            "district_state": "Prayagraj, Uttar Pradesh",
            "scheme": "PM-KISAN",
            "grant_amount": 6000,
            "status": "Appeal Ready (Self-Corrected · 94% Confidence)",
            "hitl_escalated": False,
            "officer_decision": "Pending Dispatch",
            "officer_remarks": "",
            "missing_docs": [
                "Self-Declaration Affidavit (Name Mismatch: Rameshwar Prasad Yadav vs Rameshwar Yadav)",
                "NPCI Aadhaar-Bank Seeding Confirmation",
            ],
            "next_steps": [
                "Attach notarized Self-Declaration Affidavit (Clause 4.3(c)).",
                "Submit NPCI Aadhaar-seeding form at SBI branch (activates in ~7 working days).",
                "Dispatch auto-appeal to District Agriculture Officer / CPGRAMS.",
            ],
            "appeal_preview": (
                "Formal appeal citing Clause 4.2(b) and Clause 4.3(c) of PM-KISAN Samman Nidhi, "
                "attaching Self-Declaration Affidavit and bank NPCI re-seeding acknowledgment."
            ),
        },
        "UP-MSME-2024-00283": {
            "app_id": "UP-MSME-2024-00283",
            "case_key": "case_2",
            "citizen_name": "Fatima Begum",
            "district_state": "Lucknow, Uttar Pradesh",
            "scheme": "MSME-MUDRA",
            "grant_amount": 150000,
            "status": "Escalated to District Nodal Officer (HITL Gate)",
            "hitl_escalated": True,
            "officer_decision": "Pending Officer Review",
            "officer_remarks": "",
            "missing_docs": [
                "Husband's Separate Proprietorship Income Clarification",
                "NRLM-SHG Non-Sanction / Withdrawal Certificate",
            ],
            "next_steps": [
                "District Nodal Officer verifies whether husband's proprietorship income is clubbed.",
                "Submit proof that NRLM-SHG application is pending and not sanctioned.",
                "Upon officer sign-off, release ₹1,50,000 micro-grant appeal to DIC Lucknow.",
            ],
            "appeal_preview": (
                "Representation to District Industries Centre, Lucknow addressing Clause 2.2(b) "
                "household income threshold and Clause 4.2(b) pending NRLM-SHG clarification."
            ),
        },
        "MP-JAY-2024-00412": {
            "app_id": "MP-JAY-2024-00412",
            "case_key": "case_3",
            "citizen_name": "Arjun Verma",
            "district_state": "Bhopal, Madhya Pradesh",
            "scheme": "PM-JAY",
            "grant_amount": 500000,
            "status": "Ineligible — Routed to Alternative Schemes",
            "hitl_escalated": False,
            "officer_decision": "Closed (No False Appeal)",
            "officer_remarks": "Correctly blocked false appeal; advised State Health Card / RSBY.",
            "missing_docs": [
                "SECC-2011 Inclusion (Not Listed)",
                "Valid BPL Ration Card (Currently APL)",
                "Updated Income Certificate (Previous expired Dec 2023)",
            ],
            "next_steps": [
                "Do not file PM-JAY appeal (would be auto-rejected).",
                "Apply for Rashtriya Swasthya Bima Yojana (RSBY) / State Health Card.",
            ],
            "appeal_preview": (
                "No appeal drafted — citizen is genuinely ineligible under Clause 1.1(a) and Clause 2.1(a). "
                "Routed to alternative state healthcare schemes."
            ),
        },
    }
