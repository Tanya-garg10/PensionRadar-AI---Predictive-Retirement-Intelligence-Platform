# app.py
import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="PensionRadar AI", page_icon="📡", layout="wide")

st.title("📡 PensionRadar AI")
st.caption("Predictive Retirement Intelligence Platform (PoC)")

# -----------------------------
# Sidebar Inputs
# -----------------------------
st.sidebar.header("Inputs")

age = st.sidebar.number_input("Current Age", min_value=18, max_value=70, value=25, step=1)
ret_age = st.sidebar.number_input("Retirement Age", min_value=30, max_value=80, value=60, step=1)

monthly_income = st.sidebar.number_input("Monthly Income (₹)", min_value=0, value=50000, step=1000)
current_savings = st.sidebar.number_input("Current Savings (₹)", min_value=0, value=300000, step=10000)
monthly_contrib = st.sidebar.number_input("Monthly Savings Contribution (₹)", min_value=0, value=6000, step=500)

monthly_expense_ret = st.sidebar.number_input(
    "Expected Monthly Expense After Retirement (₹)",
    min_value=0,
    value=30000,
    step=1000
)

inflation = st.sidebar.slider("Expected Inflation Rate (%)", 0.0, 12.0, 6.0, 0.1) / 100.0
annual_return = st.sidebar.slider("Expected Annual Return (%)", 0.0, 18.0, 10.0, 0.1) / 100.0

informal_mode = st.sidebar.toggle("Informal Worker Mode (irregular contributions)", value=False)

run = st.sidebar.button("Run Simulation", type="primary")

# -----------------------------
# Helpers
# -----------------------------
def simulate_projection(
    age: int,
    ret_age: int,
    current_savings: float,
    monthly_contrib: float,
    annual_return: float,
    inflation: float,
    monthly_expense_ret: float,
    informal_mode: bool
):
    years_to_ret = max(ret_age - age, 0)
    months_to_ret = years_to_ret * 12

    # Monthly return
    r_m = (1 + annual_return) ** (1 / 12) - 1

    # Simulate corpus growth monthly until retirement
    corpus = float(current_savings)
    corpus_series = []
    contrib_series = []

    rng = np.random.default_rng(7)

    for m in range(months_to_ret + 1):
        corpus_series.append(corpus)

        # Contribution can vary if informal_mode
        if informal_mode:
            # contribution varies 30% to 130%
            factor = float(rng.uniform(0.3, 1.3))
            contrib = monthly_contrib * factor
        else:
            contrib = monthly_contrib

        contrib_series.append(contrib)

        # Apply contribution then growth
        corpus = (corpus + contrib) * (1 + r_m)

    retirement_corpus_nominal = corpus_series[-1]
    retirement_corpus_real = (
        retirement_corpus_nominal / ((1 + inflation) ** years_to_ret)
        if years_to_ret > 0 else retirement_corpus_nominal
    )

    # Post-retirement survival simulation (annual)
    corpus_post = retirement_corpus_nominal
    annual_expense = monthly_expense_ret * 12
    years_survival = 0

    for y in range(0, 80):
        if corpus_post <= 0:
            break
        exp_y = annual_expense * ((1 + inflation) ** y)
        corpus_post = corpus_post * (1 + annual_return) - exp_y
        if corpus_post > 0:
            years_survival += 1
        else:
            break

    # Required corpus for 25 years retirement (simple target PV at retirement time)
    target_years = 25
    req = 0.0
    for y in range(target_years):
        req += (annual_expense * ((1 + inflation) ** y)) / ((1 + annual_return) ** (y + 1))

    gap = req - retirement_corpus_nominal

    # Risk score + PensionScore
    if retirement_corpus_nominal <= 0:
        risk = "HIGH"
        pension_score = 10
        coverage = 0.0
    else:
        coverage = retirement_corpus_nominal / max(req, 1.0)
        if coverage >= 1.10:
            risk = "LOW"
        elif coverage >= 0.85:
            risk = "MEDIUM"
        else:
            risk = "HIGH"
        pension_score = int(np.clip(coverage * 75 + 25, 0, 100))

    # Recommendations
    recs = []
    if risk != "LOW":
        if years_to_ret > 0:
            close_amount = max(gap, 0) * 0.5
            add_monthly = close_amount / max(months_to_ret, 1)
            recs.append(f"Increase monthly savings by ~ ₹{int(max(add_monthly, 0))} to reduce shortfall.")
        recs.append("Consider delaying retirement by 1–3 years to boost corpus and reduce risk.")
        recs.append("Plan an additional income stream post-retirement (part-time/gig) or reduce expenses.")
    else:
        recs.append("You are on track. Maintain contributions and review annually.")
        recs.append("Diversify investments to keep returns stable and inflation-beating.")
        recs.append("Build a healthcare buffer (separate emergency/medical fund).")

    years_axis = np.arange(0, months_to_ret + 1) / 12
    df = pd.DataFrame({
        "Years from Now": years_axis,
        "Projected Corpus (₹)": np.array(corpus_series, dtype=float),
        "Monthly Contribution (₹)": np.array(contrib_series, dtype=float),
    })

    return {
        "years_to_ret": years_to_ret,
        "months_to_ret": months_to_ret,
        "ret_corpus_nominal": retirement_corpus_nominal,
        "ret_corpus_real": retirement_corpus_real,
        "required_corpus": req,
        "gap": gap,
        "years_survival": years_survival,
        "risk": risk,
        "pension_score": pension_score,
        "coverage": coverage,
        "recs": recs,
        "df": df,
    }

# -----------------------------
# Main
# -----------------------------
if run:
    if ret_age <= age:
        st.error("Retirement age must be greater than current age.")
        st.stop()

    out = simulate_projection(
        age=int(age),
        ret_age=int(ret_age),
        current_savings=float(current_savings),
        monthly_contrib=float(monthly_contrib),
        annual_return=float(annual_return),
        inflation=float(inflation),
        monthly_expense_ret=float(monthly_expense_ret),
        informal_mode=bool(informal_mode),
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Years to Retirement", f"{out['years_to_ret']} yrs")
    c2.metric("PensionScore", f"{out['pension_score']}/100")
    c3.metric("Risk Level", out["risk"])
    c4.metric("Savings Survival (post-retirement)", f"{out['years_survival']} yrs")

    st.divider()

    left, right = st.columns([1.2, 1])

    with left:
        st.subheader("📈 Projected Corpus Growth")

        df_plot = out["df"].copy()

        # SAFETY: ensure at least 2 points so plot never looks blank
        if len(df_plot) < 2:
            df_plot = pd.DataFrame({
                "Years from Now": [0, 1],
                "Projected Corpus (₹)": [
                    float(out["ret_corpus_nominal"]),
                    float(out["ret_corpus_nominal"]) * (1 + float(annual_return))
                ]
            })

        fig = px.line(
            df_plot,
            x="Years from Now",
            y="Projected Corpus (₹)",
            markers=True
        )
        fig.update_layout(
            xaxis_title="Years from Now",
            yaxis_title="Projected Corpus (₹)",
            template="plotly_white"
        )

        # Add required corpus reference line (very useful for demo)
        fig.add_hline(
            y=float(out["required_corpus"]),
            line_dash="dash",
            annotation_text="Required Corpus (25y target)",
            annotation_position="top left"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("🧾 Key Numbers")
        st.write(
            {
                "Retirement Corpus (Nominal ₹)": int(out["ret_corpus_nominal"]),
                "Retirement Corpus (Today Value ₹)": int(out["ret_corpus_real"]),
                "Required Corpus (25y target ₹)": int(out["required_corpus"]),
                "Estimated Gap (₹)": int(out["gap"]) if out["gap"] > 0 else 0,
                "Coverage Ratio (Corpus/Required)": round(float(out["coverage"]), 2),
            }
        )

    with right:
        st.subheader("✅ Personalized Recommendations")
        for i, r in enumerate(out["recs"], 1):
            st.write(f"**{i}.** {r}")

        st.subheader("🧠 How it works (PoC)")
        st.caption(
            "This prototype uses compound-growth projection for savings, "
            "inflation-adjusted expense growth, and a coverage ratio to classify risk."
        )

        with st.expander("Workflow"):
            st.write(
                "User Inputs → Projection Engine → Inflation/Longevity Simulation → "
                "Risk Score → Recommendations → Dashboard"
            )

else:
    st.info("Fill inputs on the left and click **Run Simulation** to generate results.")
