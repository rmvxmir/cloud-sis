"""
app.py — AI Ticket Triage Assistant.
Primary flow: paste request → analyze. Everything else is optional/secondary.
"""

import os
import streamlit as st
from dotenv import load_dotenv
from triage_engine import TriageEngine

load_dotenv()

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Ticket Triage Assistant",
    page_icon="🎫",
    layout="centered",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .stApp { background: linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 50%, #16213e 100%); }

    .portal-title {
        font-size: 1.9rem; font-weight: 700; text-align: center;
        background: linear-gradient(90deg, #a78bfa, #60a5fa);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        margin-bottom: 0.25rem;
    }
    .portal-sub {
        text-align: center; color: #64748b; font-size: 0.88rem; margin-bottom: 1.8rem;
    }

    /* Sample pill buttons */
    .sample-label {
        color: #475569; font-size: 0.8rem; margin-bottom: 0.4rem; margin-top: 0.6rem;
    }

    /* Routing verdict */
    .verdict-block {
        border-radius: 12px; padding: 1.1rem 1.4rem; margin-bottom: 1rem;
    }
    .verdict-automate  { background:#052e16; border:1px solid #16a34a; }
    .verdict-human     { background:#1e1b4b; border:1px solid #6366f1; }
    .verdict-clarify   { background:#431407; border:1px solid #ea580c; }

    .verdict-icon   { font-size: 1.5rem; }
    .verdict-label  { font-size: 1.05rem; font-weight: 700; color: #e2e8f0; margin: 0; }
    .verdict-reason { font-size: 0.85rem; color: #94a3b8; margin-top: 0.2rem; }

    /* Status lines */
    .status-ok   { color: #4ade80; font-weight: 600; font-size: 0.9rem; }
    .status-warn { color: #fb923c; font-weight: 600; font-size: 0.9rem; }
    .status-item { color: #94a3b8; font-size: 0.85rem; margin-top: 0.2rem; }

    /* Reply box */
    .reply-box {
        background: rgba(167,139,250,0.07);
        border-left: 3px solid #a78bfa;
        border-radius: 8px;
        padding: 1rem 1.3rem;
        color: #e2e8f0;
        font-size: 0.93rem;
        line-height: 1.7;
    }

    /* Type chip */
    .type-chip {
        display: inline-block; padding: 3px 12px; border-radius: 10px;
        background: #1e293b; color: #7dd3fc;
        border: 1px solid #0ea5e9;
        font-size: 0.8rem; font-weight: 500;
    }

    /* Muted detail card */
    .detail-card {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 9px; padding: 0.7rem 1rem; margin-bottom: 0.6rem;
    }

    div[data-testid="stTextArea"] textarea {
        background: rgba(255,255,255,0.04) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        color: #e2e8f0 !important;
        border-radius: 10px !important;
        font-size: 0.93rem !important;
        min-height: 160px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown('<div class="portal-title">Infrastructure Request Portal</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="portal-sub">'
    'Describe your request — the system will classify, validate, and route it automatically.'
    '</div>',
    unsafe_allow_html=True,
)

# ── API key (only shown when not in env) ─────────────────────────────────────
api_key = os.getenv("GEMINI_API_KEY", "")
if not api_key:
    api_key = st.text_input("API Key", type="password", placeholder="Gemini API key…")
    st.divider()

# ── Primary form: text area only ────────────────────────────────────────────
ticket_input = st.text_area(
    "Your request",
    height=175,
    placeholder=(
        "Describe your request in plain language."
    ),
    label_visibility="collapsed",
)

# ── Advanced override (collapsed, de-emphasised) ──────────────────────────────
with st.expander("Advanced options"):
    st.caption("Optional. Leave as is to let the system detect the request type automatically.")
    override_type = st.radio(
        "Override request type",
        ["Auto-detect", "access_request", "config_change_request", "new_employee_onboarding"],
        index=0,
        horizontal=True,
        label_visibility="collapsed",
    )

st.markdown("")  # breathing room
analyze_btn = st.button("Analyze Request", use_container_width=True, type="primary")

# ── Logic ─────────────────────────────────────────────────────────────────────
if analyze_btn:
    active_text = ticket_input.strip()

    if not api_key:
        st.error("Please enter your API key above.")
        st.stop()
    if not active_text:
        st.warning("Please describe your request before submitting.")
        st.stop()

    with st.spinner("Analyzing your request…"):
        try:
            # Prepend override hint only when explicitly selected
            ticket_to_send = active_text
            if override_type != "Auto-detect":
                ticket_to_send = (
                    f"[Request type override: {override_type}]\n\n{active_text}"
                )

            engine = TriageEngine(api_key=api_key)
            result, cost = engine.run(ticket_to_send)

        except RuntimeError as e:
            st.error(f"Could not reach the AI service. Please try again. ({e})")
            st.stop()
        except Exception as e:
            st.error(f"Something went wrong. ({e})")
            st.stop()

    st.divider()

    # ── Verdict block ─────────────────────────────────────────────────────────
    decision_meta = {
        "AUTOMATE": ("verdict-automate", "✅", "Eligible for automatic processing"),
        "HUMAN_REVIEW": ("verdict-human", "👤", "Routed for human review"),
        "NEEDS_CLARIFICATION": ("verdict-clarify", "💬", "More information needed"),
    }
    css_cls, icon, label = decision_meta.get(
        result.routing_decision, ("verdict-human", "👤", result.routing_decision)
    )

    st.markdown(
        f"""
        <div class="verdict-block {css_cls}">
            <span class="verdict-icon">{icon}</span>
            <p class="verdict-label">{label}</p>
            <p class="verdict-reason">{result.routing_rationale}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Detected type ─────────────────────────────────────────────────────────
    st.markdown(
        f'Detected as: <span class="type-chip">'
        f'{result.request_type.replace("_", " ").title()}</span>',
        unsafe_allow_html=True,
    )

    st.divider()

    # ── Completeness & Clarity ────────────────────────────────────────────────
    cc1, cc2 = st.columns(2)

    with cc1:
        st.markdown("**Completeness**")
        if result.completeness.is_complete:
            st.markdown('<span class="status-ok">● All required fields present</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="status-warn">● Missing information</span>', unsafe_allow_html=True)
            for f in result.completeness.missing_fields:
                st.markdown(f'<div class="status-item">– {f.replace("_", " ").title()}</div>', unsafe_allow_html=True)

    with cc2:
        st.markdown("**Clarity**")
        if result.ambiguity.is_ambiguous:
            st.markdown('<span class="status-warn">● Ambiguous points found</span>', unsafe_allow_html=True)
            for p in result.ambiguity.ambiguous_points:
                st.markdown(f'<div class="status-item">– {p}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="status-ok">● Request is clear</span>', unsafe_allow_html=True)

    st.divider()

    # ── Suggested response ────────────────────────────────────────────────────
    st.markdown("**Suggested response to submitter**")
    st.markdown(f'<div class="reply-box">{result.generated_reply}</div>', unsafe_allow_html=True)

    st.divider()

    # ── Secondary detail (collapsed) ──────────────────────────────────────────
    with st.expander("Extracted request details"):
        fields = {k: v for k, v in result.extracted_fields.model_dump().items() if v is not None}
        if fields:
            for key, val in fields.items():
                st.markdown(
                    f'<div class="detail-card">'
                    f'<span style="color:#64748b;font-size:0.76rem;">{key.replace("_"," ").title()}</span><br>'
                    f'<span style="color:#e2e8f0;">{val}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No structured fields could be extracted.")

    with st.expander("Full JSON output"):
        st.json(result.model_dump())

    with st.expander("API usage"):
        st.markdown(
            f"Tokens used: **{cost['total_tokens']}** "
            f"(prompt: {cost['prompt_tokens']}, completion: {cost['completion_tokens']})  \n"
            f"Estimated cost: **${cost['estimated_cost_usd']:.6f}**"
        )
