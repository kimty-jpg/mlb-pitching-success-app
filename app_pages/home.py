"""Overview page: title, team, problem statement and the headline findings."""

import streamlit as st

from utils import TEAM, TITLE, load_csv, load_summary, page_header

page_header(TITLE, f"{TEAM} · DS 201 Principles of Data Science · Lafayette College · Fall 2026")

summary = load_summary()
stability = load_csv("stability.csv").set_index("key")
results = load_csv("model_results.csv")
era = results[results.target == "ERA"]
best_era = era[era.feature_set != "-"].sort_values("rmse").iloc[0]
naive_era = era[era.model == "Baseline: same as last year"].iloc[0]

st.markdown("### The question")
st.markdown(
    "MLB teams spend hundreds of millions of dollars on pitching, and **ERA** (earned runs allowed per nine "
    "innings) is still the number most people use to judge a pitcher. But ERA also depends on the defense, the "
    "ballpark and luck on balls in play. Since 2015, Statcast has tracked every pitch, so we can measure the "
    "skills a pitcher actually controls.\n\n"
    "**Which pitch and season statistics are most strongly associated with pitcher success, and how well can "
    "they predict a pitcher's performance in the following season?**"
)

st.markdown("### Key findings")
c1, c2, c3, c4 = st.columns(4)
c1.metric(
    "Pitcher-seasons analyzed",
    f"{summary['n_sample']:,}",
    f"{summary['n_pitchers']:,} pitchers, 2015–2025",
    delta_color="off",
)
c2.metric(
    "Year-to-year repeatability",
    f"K% {stability.loc['k_pct', 'r_next_same']:.2f}",
    f"vs ERA {stability.loc['era', 'r_next_same']:.2f}",
    delta_color="off",
)
c3.metric(
    "Best next-season ERA model",
    f"{best_era.rmse:.2f} runs error",
    f"{100 * (1 - best_era.rmse / naive_era.rmse):.0f}% less than 'same as last year'",
)
c4.metric(
    "Velocity gainers (+1 mph)",
    f"{summary['velo_test']['d_era']['gain_mean']:+.2f} ERA",
    "change the next season",
    delta_color="inverse",
)

st.markdown(f"""
1. **The game changed.** Fastballs got faster (the share of pitchers averaging 95+ mph roughly doubled) and
   pitchers threw fewer of them, swapping in sliders and sweepers.
2. **ERA is a noisy signal.** Strikeout and whiff rates repeat from one season to the next (r ≈ 0.7); ERA barely
   does (r = {stability.loc['era', 'r_next_same']:.2f}). A pitcher's K% this year predicts his ERA next year
   *better than his ERA does*.
3. **What goes with a low ERA:** missing bats (K%) and avoiding barrels, then limiting walks. Velocity matters
   mostly *through* strikeouts.
4. **Tracking data predicts better than box-score stats.** Models built on Statcast features beat traditional
   stats for every target we tried (ERA, FIP, K%), but next-season ERA is still hard: the best model explains
   about {100 * best_era.r2:.0f}% of the variation.
""")

st.info(
    "**How to use this app:** start with *Data, limits & ethics* and *Our approach*, then read the three Results "
    "pages. Use the *Pitcher explorer* to look up any pitcher, and *2026 projections* to see what the model "
    "expects next season.",
    icon=":material/explore:",
)
