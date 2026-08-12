"""
Interview Prep Generator
------------------------
A Streamlit app that generates role- and company-specific interview questions
(SQL, Python, case studies, aptitude, behavioral, etc.) using Claude or Gemini.

Run locally:
    pip install -r requirements.txt
    streamlit run app.py
"""

import os
import json
import streamlit as st

# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Interview Prep Generator", page_icon="🎯", layout="centered")

st.title("🎯 Interview Prep Generator")
st.caption("Enter a company + role, pick the skills to focus on, and get tailored practice questions.")

# ---------------------------------------------------------------------------
# Provider + API key handling
# ---------------------------------------------------------------------------
def get_secret(key):
    """Safely check st.secrets without crashing if no secrets.toml exists."""
    try:
        return st.secrets.get(key, None)
    except Exception:
        return None


with st.sidebar:
    st.header("⚙️ Settings")
    provider = st.radio("Choose your AI provider", ["Gemini (Google)", "Claude (Anthropic)"], index=0)

    if provider == "Claude (Anthropic)":
        api_key = os.environ.get("ANTHROPIC_API_KEY") or get_secret("ANTHROPIC_API_KEY")
        if not api_key:
            api_key = st.text_input("Enter your Anthropic API key", type="password", key="anthropic_key")
            st.caption("Get one at console.anthropic.com. Used only for this session, never stored.")
    else:
        api_key = os.environ.get("GEMINI_API_KEY") or get_secret("GEMINI_API_KEY")
        if not api_key:
            api_key = st.text_input("Enter your Gemini API key", type="password", key="gemini_key")
            st.caption("Get one free at aistudio.google.com/apikey. Used only for this session, never stored.")

# ---------------------------------------------------------------------------
# Input form
# ---------------------------------------------------------------------------
with st.form("prep_form"):
    col1, col2 = st.columns(2)
    with col1:
        company = st.text_input("Company name", placeholder="e.g. Uber")
    with col2:
        role = st.text_input("Role", placeholder="e.g. Data Analytics Specialist")

    skills = st.multiselect(
        "Which areas do you want questions on?",
        ["SQL", "Python", "Case Studies / Business Cases", "Aptitude / Quant",
         "Statistics & A/B Testing", "Behavioral / HR", "Excel / Sheets", "Product Sense", "Java"],
        default=["SQL", "Case Studies / Business Cases"],
    )

    col3, col4 = st.columns(2)
    with col3:
        difficulty = st.select_slider(
            "Difficulty", options=["Easy", "Medium", "Hard", "Mixed"], value="Mixed"
        )
    with col4:
        num_questions = st.slider("Number of questions per skill", 2, 10, 5)

    include_answers = st.checkbox("Include model answers / solution approach", value=True)

    submitted = st.form_submit_button("Generate Questions", use_container_width=True)

# ---------------------------------------------------------------------------
# Prompt construction
# ---------------------------------------------------------------------------
def build_prompt(company, role, skills, difficulty, num_questions, include_answers):
    skills_str = ", ".join(skills) if skills else "general analytics"
    answer_instruction = (
        "For each question, also include a concise model answer or a clear solution approach "
        "(for SQL, include working SQL; for case studies, include a short structured answer)."
        if include_answers
        else "Do NOT include answers or solutions — questions only, so the user can practice actively."
    )

    return f"""You are an expert technical interviewer who has prepared candidates for roles at {company or 'top tech companies'}.

Generate realistic, role-specific interview practice questions for the following:
- Company: {company or 'a general top-tier tech company'}
- Role: {role or 'Data Analyst'}
- Focus areas: {skills_str}
- Difficulty: {difficulty}
- Number of questions per focus area: {num_questions}

Requirements:
- Base the style and substance of the questions on how {company or 'this type of company'} actually interviews for this role, if you know it. If you don't have reliable specific knowledge, generate high-quality, realistic questions in that company's general industry style instead, and don't fabricate specific claims about the company's actual process.
- For SQL questions: include a short realistic table schema and a business-relevant question (not generic textbook syntax questions).
- For case studies: mirror real business-analytics style prompts (a metric changed, evaluate a feature, design an experiment, etc.), relevant to what {company or 'this company'} actually does as a business.
- For Python: focus on data manipulation (pandas), not general CS algorithm trivia, unless the role is engineering-focused.
- {answer_instruction}
- Organize output clearly under headers per skill area.
- Keep questions realistic in length and complexity — the kind actually asked in a 45-60 minute interview round, not academic textbook problems.

Output in clean Markdown."""


# ---------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------
def generate_with_claude(api_key, prompt):
    from anthropic import Anthropic
    client = Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
    )
    return "".join(block.text for block in response.content if block.type == "text")


def generate_with_gemini(api_key, prompt):
    from google import genai
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt,
    )
    return response.text


if submitted:
    if not api_key:
        st.error(f"Please provide a {provider} API key in the sidebar to generate questions.")
    elif not role:
        st.error("Please enter a role — company name is optional but role is required.")
    else:
        prompt = build_prompt(company, role, skills, difficulty, num_questions, include_answers)

        with st.spinner(f"Generating {difficulty.lower()} questions for {role} at {company or 'target company'}..."):
            try:
                if provider == "Claude (Anthropic)":
                    result_text = generate_with_claude(api_key, prompt)
                else:
                    result_text = generate_with_gemini(api_key, prompt)

                st.session_state["result"] = result_text
                st.session_state["result_meta"] = f"{role} @ {company or 'General'}"
            except Exception as e:
                st.error(f"Something went wrong calling the API: {e}")

# ---------------------------------------------------------------------------
# Display results
# ---------------------------------------------------------------------------
if "result" in st.session_state:
    st.divider()
    st.subheader(f"📋 Practice set: {st.session_state.get('result_meta', '')}")
    st.markdown(st.session_state["result"])

    st.download_button(
        "⬇️ Download as Markdown",
        data=st.session_state["result"],
        file_name=f"interview_prep_{role or 'questions'}.md".replace(" ", "_"),
        mime="text/markdown",
        use_container_width=True,
    )

st.divider()
st.caption(
    "Tip: run this again with a different focus area (e.g. Python, Statistics) to build a full prep set "
    "over multiple sessions. Save your favorite outputs — this app doesn't store history between runs."
)