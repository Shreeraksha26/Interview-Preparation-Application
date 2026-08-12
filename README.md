# Interview Prep Generator

A small Streamlit app: enter a company + role, pick focus areas (SQL, Python, case studies,
aptitude, stats, behavioral, etc.), and get tailored practice questions — with optional
model answers.

This app supports **either Gemini (Google) or Claude (Anthropic)** — pick one in the
sidebar dropdown when the app runs. Gemini has a genuinely free tier, so it's the
easiest way to start with zero cost.

## 1. Get an API key

**Gemini (free tier available):**
Go to https://aistudio.google.com/apikey, sign in with a Google account, and click
"Create API key." No credit card required for the free tier.

**Claude (Anthropic):**
Go to https://console.anthropic.com, sign up/log in, and create an API key under
**Settings → API Keys**. New accounts get some free credits; after that it's pay-as-you-go
(this app is lightweight — a single generation costs a fraction of a cent).

You only need ONE of these — pick whichever you set up.

## 2. Set up locally

```bash
# unzip the folder, cd into it, then:
pip install -r requirements.txt
```

## 3. Add your API key

**Option A — environment variable (quickest for local use):**
```bash
export GEMINI_API_KEY="AI..."               # Mac/Linux, for Gemini
export ANTHROPIC_API_KEY="sk-ant-..."        # Mac/Linux, for Claude
setx GEMINI_API_KEY "AI..."                  # Windows (restart terminal after)
```

**Option B — paste it into the sidebar** when the app runs (it's kept only for that
session, never saved to disk).

**Option C — Streamlit secrets (needed if you deploy to Streamlit Community Cloud):**
Create a file `.streamlit/secrets.toml` in the project folder:
```toml
GEMINI_API_KEY = "AI..."
ANTHROPIC_API_KEY = "sk-ant-..."
```
(only include the one you're using)

## 4. Run it

```bash
streamlit run app.py
```
It'll open automatically at `http://localhost:8501`.

## 5. (Optional) Deploy it for free so you can use it from your phone too

1. Push this folder to a GitHub repo (don't commit your API key — keep it out of the
   repo and only put it in Streamlit Cloud's secrets manager, step below).
2. Go to https://share.streamlit.io, sign in with GitHub, and deploy the repo.
3. In the app's **Settings → Secrets** on Streamlit Cloud, paste whichever key you're using:
   ```toml
   GEMINI_API_KEY = "AI..."
   ```
4. You'll get a public URL you can open from any device.

## Notes

- Gemini uses `gemini-2.5-flash` and Claude uses `claude-sonnet-4-5` by default. You can
  change either in `app.py` inside `generate_with_gemini()` / `generate_with_claude()`.
- Switch providers anytime from the sidebar dropdown — no code changes needed as long as
  you have a key for the one you pick.
- This app doesn't store history between sessions — download the Markdown output if you
  want to keep a set of questions permanently.
- Since it calls a live model, exact question content will vary each time you generate —
  that's actually useful for repeated practice, since you won't just memorize one fixed set.
