# FounderTwin AI Prototype

A Streamlit prototype for FounderTwin AI: a risk-aware, multilingual AI co-founder that helps entrepreneurs validate ideas, plan finances, record real-world evidence, manage a roadmap, and save relevant mentors/schemes/opportunities.

## Current prototype features

- Phone number + SMS OTP authentication through Supabase Auth
- Founder profile: name, location, language, and business stage
- Create and save business ideas to Supabase
- Basic idea validation and affordable experiment checklist
- Optional OpenAI-powered validation advice (set API key in `.env`)
- Financial calculator: revenue, variable costs, estimated profit, contribution margin, and break-even units
- Business Evidence Passport for customer interviews, supplier quotations, competitor observations, and trials
- Action roadmap with due dates, priority, and task completion
- Save mentor, incubator, scheme, supplier, customer, and funding opportunities
- Supabase database tables protected with Row Level Security (RLS)

## Setup

### 1. Install Python

Use Python 3.10 or newer. Recommended: Python 3.11 or 3.12.

### 2. Create a Supabase project

1. Create a project at https://supabase.com/
2. Open **Project Settings → API** and copy the Project URL and anon/public key.
3. Open **Authentication → Providers → Phone** and enable phone authentication.
4. Configure an SMS provider in Supabase Auth. Phone OTP may incur provider charges; check Supabase/provider limits and pricing.
5. Open **SQL Editor**, paste the contents of `schema.sql`, and run it.
6. Never put the Supabase service-role key in this app or commit secrets to GitHub.

### 3. Configure environment

Copy `.env.example` to `.env`, then fill in:

```env
SUPABASE_URL=https://YOUR_PROJECT.supabase.co
SUPABASE_ANON_KEY=YOUR_SUPABASE_ANON_PUBLIC_KEY
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
```

The OpenAI API key is optional. Without it, the app provides a basic validation checklist. AI API usage may have separate costs.

### 4. Install and run

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Prototype notes / limitations

- This is a functional starter prototype, not a production-ready financial, legal, or business advisory service.
- AI-generated advice is not verified market research. Check local prices, demand, regulations, and official scheme eligibility before spending money.
- Live supplier, competitor, mentor, government scheme, GST/licensing, and market-data discovery is not integrated yet. The app currently lets founders save opportunities and source links they have verified.
- Finance outputs are simple deterministic estimates and do not account for every tax, seasonality, financing, or working-capital factor.
- Phone OTP depends on Supabase phone provider configuration, country support, quotas, and SMS delivery. Use country code, e.g. `+91...`.
- Supabase RLS policies protect user-owned records. Keep the anon/public key in the app; never expose the service-role key.
- For deployment, configure Streamlit secrets or environment variables securely and review auth/session handling.

## Suggested next milestones

1. Add multilingual voice input and speech output.
2. Add sourced local-market search and official government scheme retrieval.
3. Build dedicated market, compliance, mentor, and operations agents.
4. Add scenario comparisons and cash reserve / affordable-loss budgeting.
5. Export business plans and pitch decks to PDF/DOCX.
6. Add a business digital twin dashboard using actual sales, expenses, and evidence over time.
