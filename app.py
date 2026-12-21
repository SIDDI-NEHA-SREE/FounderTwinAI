import os, json, math
from datetime import datetime, date
import streamlit as st
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()
st.set_page_config(page_title="FounderTwin AI", page_icon="🚀", layout="wide")

SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip()
SUPABASE_KEY = os.getenv("SUPABASE_ANON_KEY", "").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
supabase: Client | None = None
if SUPABASE_URL and SUPABASE_KEY:
    try:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as e:
        st.error(f"Supabase connection setup failed: {e}")

def init_state():
    for key, value in {
        "user": None, "profile": None, "businesses": [], "selected_business": None,
        "auth_mode": "Sign in", "otp_sent": False, "auth_phone": ""
    }.items():
        if key not in st.session_state:
            st.session_state[key] = value
init_state()

def db_ready():
    return supabase is not None

def fetch_profile(user_id):
    try:
        result = supabase.table("profiles").select("*").eq("id", user_id).maybe_single().execute()
        return result.data
    except Exception:
        return None

def save_profile(user_id, phone, name, location, language, founder_type):
    payload = {"id": user_id, "phone": phone, "full_name": name, "location": location,
               "preferred_language": language, "founder_type": founder_type}
    supabase.table("profiles").upsert(payload).execute()
    st.session_state.profile = payload

def load_businesses():
    user = st.session_state.user
    if not user:
        return []
    try:
        return supabase.table("businesses").select("*").eq("user_id", user.id).order("created_at", desc=True).execute().data or []
    except Exception as e:
        st.warning(f"Could not load businesses: {e}")
        return []

def save_business(payload):
    try:
        result = supabase.table("businesses").insert(payload).execute()
        st.success("Business idea saved to Supabase.")
        st.session_state.businesses = load_businesses()
        return result.data[0] if result.data else None
    except Exception as e:
        st.error(f"Could not save business: {e}")
        return None

def save_record(table, payload, success_msg="Saved"):
    try:
        supabase.table(table).insert(payload).execute()
        st.success(success_msg)
    except Exception as e:
        st.error(f"Save failed: {e}")

def ai_text(prompt, system_prompt="You are FounderTwin AI, a careful entrepreneurship advisor. Be practical, clear, and transparent. Never invent verified market facts, suppliers, government schemes, legal requirements, or exact costs. Label assumptions and recommend checking official sources."):
    if not OPENAI_API_KEY:
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[{"role":"system","content":system_prompt},{"role":"user","content":prompt}],
            temperature=0.3
        )
        return response.choices[0].message.content
    except Exception as e:
        st.warning(f"AI service unavailable; using prototype guidance. Details: {e}")
        return None

def basic_validation(idea, location, budget, audience):
    return f"""## Initial idea assessment (prototype estimate)

**Idea:** {idea}
**Location:** {location}
**Available budget:** ₹{budget:,.0f}
**Target customers:** {audience or 'Not yet specified'}

### Assumptions to test
- Customers have a real need and are willing to pay for this product or service.
- Your proposed price covers materials, packaging, delivery, labour, and overhead.
- You can reach customers repeatedly without spending more on marketing than your margin allows.
- Suppliers can provide consistent quality and quantities at an affordable cost.

### Low-cost validation steps
1. Interview 10–15 potential customers and record their current alternatives and spending.
2. Compare at least three local or online competitors; note price, quality, and customer feedback.
3. Request quotations from two or three suppliers before purchasing stock.
4. Run a small sample, preorder, or trial sale before committing most of your budget.

### Risks to examine
- Unverified demand or weak repeat purchases.
- Hidden delivery, packaging, spoilage, or compliance costs.
- A selling price that does not leave enough contribution margin.
- Spending essential household savings before customer demand is demonstrated.

**Prototype limitation:** This assessment is a checklist, not verified market research. Confirm prices, demand, and applicable rules with real sources before investing.
"""

def finance_calc(startup, monthly_fixed, unit_cost, selling_price, monthly_units):
    revenue = selling_price * monthly_units
    variable = unit_cost * monthly_units
    profit = revenue - variable - monthly_fixed
    margin = ((selling_price-unit_cost)/selling_price*100) if selling_price > 0 else 0
    contribution = selling_price-unit_cost
    breakeven = math.ceil(monthly_fixed/contribution) if contribution > 0 else None
    return {"startup_cost":startup, "monthly_fixed":monthly_fixed, "monthly_revenue":revenue,
            "monthly_variable_cost":variable, "monthly_profit_estimate":profit,
            "unit_contribution":contribution, "contribution_margin_percent":margin,
            "break_even_units":breakeven}

def require_login():
    if not st.session_state.user:
        st.info("Sign in with your phone number to use and save FounderTwin.")
        return False
    return True

st.title("🚀 FounderTwin AI")
st.caption("Validate smartly • Risk less • Grow confidently | Prototype")

if not db_ready():
    st.warning("Supabase is not configured yet. Add SUPABASE_URL and SUPABASE_ANON_KEY in your .env file. Authentication and cloud storage will be unavailable until configured.")

with st.sidebar:
    st.header("Account")
    if st.session_state.user:
        st.success(f"Signed in: {st.session_state.user.phone or st.session_state.user.email}")
        if st.button("Sign out"):
            try:
                supabase.auth.sign_out()
            except Exception:
                pass
            st.session_state.user = None
            st.session_state.profile = None
            st.session_state.businesses = []
            st.rerun()
    else:
        st.radio("Authentication", ["Sign in", "Create account"], key="auth_mode")
        phone = st.text_input("Mobile number (include country code)", placeholder="+919876543210", key="auth_phone")
        if st.button("Send OTP", type="primary", disabled=not db_ready()):
            try:
                supabase.auth.sign_in_with_otp({"phone": phone})
                st.session_state.otp_sent = True
                st.success("OTP sent. Check your SMS.")
            except Exception as e:
                st.error(f"OTP request failed: {e}")
        if st.session_state.otp_sent:
            otp = st.text_input("SMS OTP", max_chars=8)
            if st.button("Verify OTP and sign in", disabled=not db_ready()):
                try:
                    auth = supabase.auth.verify_otp({"phone": st.session_state.auth_phone, "token": otp, "type":"sms"})
                    st.session_state.user = auth.user
                    st.session_state.profile = fetch_profile(auth.user.id)
                    st.session_state.businesses = load_businesses()
                    st.session_state.otp_sent = False
                    st.success("Phone verified.")
                    st.rerun()
                except Exception as e:
                    st.error(f"OTP verification failed: {e}")
        st.caption("Supabase Phone Auth must be enabled and an SMS provider configured. OTP is handled by Supabase.")

if st.session_state.user and st.session_state.profile is None:
    st.subheader("Complete your founder profile")
    with st.form("profile_form"):
        name = st.text_input("Full name")
        location = st.text_input("City / district / state", placeholder="e.g. Warangal, Telangana")
        language = st.selectbox("Preferred language", ["English", "Telugu", "Hindi", "Urdu", "Tamil", "Kannada", "Marathi", "Bengali"])
        founder_type = st.selectbox("Founder stage", ["Exploring an idea", "Preparing to launch", "Existing micro-business", "Growing business"])
        if st.form_submit_button("Save profile"):
            try:
                save_profile(st.session_state.user.id, st.session_state.user.phone, name, location, language, founder_type)
                st.rerun()
            except Exception as e:
                st.error(f"Profile save failed: {e}")

if require_login():
    profile = st.session_state.profile or {}
    st.write(f"Welcome, **{profile.get('full_name') or 'Founder'}**")
    tabs = st.tabs(["Business Workspace", "Idea Validation", "Financial Planner", "Evidence Passport", "Action Roadmap", "Mentors & Schemes"])

    with tabs[0]:
        st.subheader("Your business workspace")
        with st.form("new_business"):
            idea_name = st.text_input("Business / idea name")
            idea = st.text_area("Describe your business idea", placeholder="What will you sell, to whom, and what problem will it solve?")
            category = st.text_input("Business category")
            location = st.text_input("Business location", value=profile.get("location",""))
            budget = st.number_input("Available business budget (₹)", min_value=0, value=10000, step=1000)
            audience = st.text_input("Target customers")
            stage = st.selectbox("Stage", ["Idea", "Validation", "Preparing launch", "Operating", "Scaling"])
            submitted = st.form_submit_button("Save business idea", type="primary")
        if submitted:
            if not idea_name or not idea:
                st.error("Please enter a business name and idea.")
            else:
                save_business({"user_id":st.session_state.user.id, "name":idea_name, "idea":idea,
                               "category":category, "location":location, "budget":budget,
                               "target_customers":audience, "stage":stage})
        st.session_state.businesses = load_businesses()
        businesses = st.session_state.businesses
        if businesses:
            choice = st.selectbox("Select a saved business", options=range(len(businesses)),
                                  format_func=lambda i: businesses[i]["name"])
            st.session_state.selected_business = businesses[choice]
            b = businesses[choice]
            st.write(f"**Idea:** {b.get('idea','')}")
            st.write(f"**Stage:** {b.get('stage','')} | **Budget:** ₹{b.get('budget',0):,.0f} | **Location:** {b.get('location','')}")
        else:
            st.info("Save your first idea above to start your FounderTwin journey.")

    selected = st.session_state.selected_business
    if selected:
        b = selected
        with tabs[1]:
            st.subheader("Idea validation and affordable experiments")
            prompt = f"Assess this business idea and create practical, low-cost validation experiments. Clearly distinguish assumptions from verified facts. Idea: {b.get('idea')}; location: {b.get('location')}; budget ₹{b.get('budget')}; customers: {b.get('target_customers')}."
            if st.button("Generate validation assessment"):
                result = ai_text(prompt)
                st.session_state["validation_result"] = result or basic_validation(b.get("idea"), b.get("location"), b.get("budget",0), b.get("target_customers"))
            if st.session_state.get("validation_result"):
                st.markdown(st.session_state["validation_result"])
                if st.button("Save assessment to Evidence Passport"):
                    save_record("evidence", {"user_id":st.session_state.user.id, "business_id":b["id"],
                                            "evidence_type":"idea_validation", "title":"Idea validation assessment",
                                            "content":st.session_state["validation_result"], "source_type":"AI-assisted prototype"},
                                "Assessment saved.")
            st.markdown("#### Record real-world evidence")
            with st.form("evidence_form"):
                etype = st.selectbox("Evidence type", ["Customer interview", "Supplier quotation", "Competitor observation", "Product trial", "Assumption", "Other"])
                title = st.text_input("Title / finding")
                content = st.text_area("What did you learn? Include source, date, and confidence.")
                source = st.text_input("Source or contact (optional)")
                if st.form_submit_button("Save evidence"):
                    if title and content:
                        save_record("evidence", {"user_id":st.session_state.user.id, "business_id":b["id"],
                                                "evidence_type":etype, "title":title, "content":content,
                                                "source_type":source or "Founder-provided"})
        with tabs[2]:
            st.subheader("Financial planner")
            st.caption("Estimates only. Replace assumptions with actual quotations and sales data.")
            with st.form("finance_form"):
                startup = st.number_input("One-time startup costs (₹)", min_value=0, value=5000, step=500)
                fixed = st.number_input("Monthly fixed costs (₹)", min_value=0, value=2000, step=500)
                unit_cost = st.number_input("Variable cost per product / service (₹)", min_value=0.0, value=30.0, step=5.0)
                price = st.number_input("Selling price per unit (₹)", min_value=0.0, value=60.0, step=5.0)
                units = st.number_input("Expected monthly sales (units)", min_value=0, value=100, step=10)
                calculate = st.form_submit_button("Calculate business scenario")
            if calculate:
                result = finance_calc(startup,fixed,unit_cost,price,units)
                st.session_state["finance_result"] = result
            if st.session_state.get("finance_result"):
                r=st.session_state["finance_result"]
                c1,c2,c3=st.columns(3)
                c1.metric("Monthly revenue",f"₹{r['monthly_revenue']:,.0f}")
                c2.metric("Estimated monthly profit",f"₹{r['monthly_profit_estimate']:,.0f}")
                c3.metric("Break-even sales",f"{r['break_even_units']} units" if r["break_even_units"] is not None else "Not feasible")
                st.write(f"Contribution margin: {r['contribution_margin_percent']:.1f}%")
                st.write(f"Startup cost estimate: ₹{r['startup_cost']:,.0f}")
                if st.button("Save financial scenario"):
                    save_record("financial_scenarios", {"user_id":st.session_state.user.id,"business_id":b["id"],
                                                       "inputs":r,"results":r,"scenario_name":"Founder estimate"},
                                "Financial scenario saved.")
        with tabs[3]:
            st.subheader("Business Evidence Passport")
            st.caption("Track assumptions, customer feedback, supplier quotations, tests, and uncertainties.")
            try:
                records=supabase.table("evidence").select("*").eq("user_id",st.session_state.user.id).eq("business_id",b["id"]).order("created_at",desc=True).execute().data or []
                if records:
                    for item in records:
                        with st.expander(f"{item.get('evidence_type','Evidence')}: {item.get('title','')}"):
                            st.write(item.get("content",""))
                            st.caption(f"Source: {item.get('source_type','')} | Added: {item.get('created_at','')}")
                else:
                    st.info("No evidence recorded yet. Add customer interviews, supplier quotes, or experiments in Idea Validation.")
            except Exception as e:
                st.error(f"Could not load evidence: {e}")
        with tabs[4]:
            st.subheader("Your action roadmap")
            with st.form("task_form"):
                task = st.text_input("Next action", placeholder="Interview 10 potential customers")
                due = st.date_input("Target date", value=date.today())
                priority = st.selectbox("Priority", ["High", "Medium", "Low"])
                if st.form_submit_button("Add action"):
                    if task:
                        save_record("tasks", {"user_id":st.session_state.user.id,"business_id":b["id"],
                                             "task":task,"due_date":due.isoformat(),"priority":priority,"status":"pending"},
                                    "Action added to roadmap.")
            try:
                tasks=supabase.table("tasks").select("*").eq("user_id",st.session_state.user.id).eq("business_id",b["id"]).order("due_date").execute().data or []
                for taskrow in tasks:
                    col1,col2,col3=st.columns([5,2,1])
                    col1.write(f"{'✅' if taskrow['status']=='completed' else '⬜'} {taskrow['task']}")
                    col2.caption(f"{taskrow.get('due_date','')} • {taskrow.get('priority','')}")
                    if taskrow["status"]!="completed" and col3.button("Done",key=f"done_{taskrow['id']}"):
                        supabase.table("tasks").update({"status":"completed"}).eq("id",taskrow["id"]).eq("user_id",st.session_state.user.id).execute()
                        st.rerun()
            except Exception as e:
                st.error(f"Could not load tasks: {e}")
        with tabs[5]:
            st.subheader("Mentors, schemes, and local opportunities")
            st.info("This prototype provides a place to save verified opportunities. Live discovery and matching need connected search/data services.")
            with st.form("opportunity_form"):
                kind=st.selectbox("Opportunity type",["Mentor","Incubator","Government scheme","Supplier","Dealer / customer","Funding","Other"])
                name=st.text_input("Name")
                details=st.text_area("Details, eligibility, contact, and why it may be relevant")
                url=st.text_input("Website / official source URL")
                location=st.text_input("City / location")
                if st.form_submit_button("Save opportunity"):
                    if name and details:
                        save_record("opportunities",{"user_id":st.session_state.user.id,"business_id":b["id"],
                                                    "kind":kind,"name":name,"details":details,"source_url":url,"location":location},
                                    "Opportunity saved.")
            try:
                opps=supabase.table("opportunities").select("*").eq("user_id",st.session_state.user.id).eq("business_id",b["id"]).order("created_at",desc=True).execute().data or []
                for op in opps:
                    st.markdown(f"**{op['kind']} — {op['name']}**")
                    st.write(op.get("details",""))
                    if op.get("source_url"): st.markdown(f"[Open source]({op['source_url']})")
                    st.caption(op.get("location",""))
            except Exception as e:
                st.error(f"Could not load opportunities: {e}")
else:
    st.markdown("### Validate smartly. Risk less. Grow confidently.")
    st.write("A practical AI co-founder for underserved entrepreneurs, from first idea to daily business operations.")
