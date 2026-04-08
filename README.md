# 📡 PensionRadar AI

Predictive Retirement Intelligence Platform — Proof of Concept

## What it does

PensionRadar AI lets users simulate their retirement corpus growth based on personal financial inputs. It projects savings over time, estimates retirement readiness, and gives personalized recommendations.

## Features

- Corpus growth projection with monthly compounding
- Inflation-adjusted retirement expense simulation
- Post-retirement savings survival estimate
- PensionScore (0–100) and risk classification (LOW / MEDIUM / HIGH)
- Informal worker mode with irregular contribution simulation
- Interactive Plotly chart with required corpus reference line

## Tech Stack

- [Streamlit](https://streamlit.io/) — UI
- [NumPy](https://numpy.org/) / [Pandas](https://pandas.pydata.org/) — computation
- [Plotly](https://plotly.com/python/) — charts

## Setup

```bash
pip install streamlit numpy pandas plotly
```

## Run

```bash
streamlit run app.py
```

## Inputs

| Input | Description |
|---|---|
| Current Age | Your age today |
| Retirement Age | Target retirement age |
| Monthly Income | Gross monthly income (₹) |
| Current Savings | Existing savings/investments (₹) |
| Monthly Contribution | Amount saved per month (₹) |
| Monthly Expense (post-retirement) | Expected monthly spend after retiring (₹) |
| Inflation Rate | Expected annual inflation (%) |
| Annual Return | Expected annual investment return (%) |
| Informal Worker Mode | Simulates irregular contributions (±30–130% variance) |

## How it works

```
User Inputs → Projection Engine → Inflation/Longevity Simulation → Risk Score → Recommendations → Dashboard
```

1. Monthly corpus growth is simulated until retirement using compound interest.
2. Post-retirement, annual expenses (inflation-adjusted) are drawn down from the corpus.
3. A required corpus target is computed as the PV of 25 years of inflation-adjusted expenses.
4. Coverage ratio = projected corpus / required corpus → drives risk level and PensionScore.

## 🚀 Future Improvements

- [ ] Multi-asset portfolio allocation (Equity, Debt, Gold)
- [ ] Real-time market data integration
- [ ] Personalized AI-driven investment advice
- [ ] Tax planning and optimization for retirement corpus
- [ ] Multi-currency support for NRIs

---
Made with ❤️ by the PensionRadar AI Team


