"""Approach page: a plain-language summary of the analysis and modeling steps."""

import streamlit as st

from utils import load_summary, page_header

page_header("Our approach", "From describing the data to forecasting next season")
summary = load_summary()

st.markdown("We answered the question in four steps, each building on the one before.")

c1, c2 = st.columns(2)
with c1:
    with st.container(border=True):
        st.markdown("#### 1 · Clean and prepare")
        st.markdown(
            "Converted innings like `194.2` (194⅔) to decimals, recomputed ERA from earned runs, and added "
            "**FIP** (a run estimate from strikeouts, walks and home runs only), "
            "**WHIP**, **K%**, **BB%** and **K-BB%**. "
            "Labeled each pitcher a **starter** or **reliever**. Kept seasons with 100+ batters faced."
        )
    with st.container(border=True):
        st.markdown("#### 3 · What goes with success?")
        st.markdown(
            "**Multiple linear regression** of ERA on standardized skills (so the coefficients are comparable), "
            "fit separately for starters and relievers with season effects. Plus a **Welch t-test**: do pitchers who "
            "gain 1+ mph improve more than everyone else?"
        )
with c2:
    with st.container(border=True):
        st.markdown("#### 2 · Explore how pitching changed")
        st.markdown(
            "League trends from 2015 to 2025 (velocity, pitch mix, strikeouts), weighted by pitches or batters "
            "faced. Then **year-to-year correlations**: if a pitcher is good at something this year, is he still good "
            "next year?"
        )
    with st.container(border=True):
        st.markdown("#### 4 · Predict next season (machine learning)")
        st.markdown(
            f"Built {summary['n_pairs']:,} *this year → next year* pairs. Compared **Ridge regression**, "
            "**Random forest** and **Gradient boosting** on three feature sets (*Traditional*, *Statcast*, *Both*) "
            "against two baselines (*league average*, *same as last year*)."
        )

st.markdown("### Why we evaluated the models this way")
st.markdown(f"""
- **Time-based split.** Train on seasons {summary['train_years']}, test on {summary['test_years']}
  ({summary['n_train']:,} training pairs, {summary['n_test']:,} test pairs). Testing on *later* seasons mimics a real
  forecast and avoids leaking the future into the past.
- **Grouped cross-validation by pitcher** for tuning, so the same pitcher never appears in both a training and
  validation fold.
- **Metrics:** RMSE and MAE (average error in the target's units, lower is better) and R²
  (share of variation explained).
- **Three targets:** next-season **ERA** (what teams care about), **FIP** (less luck), and **K%** (a pure skill).
- **Permutation importance** on the test set shows which features each model relies on.
- **Pitcher archetypes:** k-means clustering (k = 4) on velocity, pitch mix, strikeout, walk, zone and hard-hit
  rates groups pitchers into styles. The archetypes are shown in the Pitcher explorer.
""")

st.markdown("### Glossary")
st.markdown(
    "**ERA** earned runs per 9 innings · **FIP** fielding-independent pitching, an ERA-scale estimate from K, BB, HBP "
    "and HR · **xERA** Statcast's expected ERA from contact quality · **WHIP** walks + hits per inning · "
    "**Whiff rate** misses per swing · **Chase rate** swings at pitches outside the zone · "
    "**Barrel** a ball hit at the "
    "ideal speed and angle for extra bases · **xwOBA** expected offensive value of contact allowed."
)
