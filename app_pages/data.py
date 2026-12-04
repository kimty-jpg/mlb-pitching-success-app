"""Data page: source, key characteristics, limitations and ethical considerations."""

import plotly.express as px
import streamlit as st

from utils import NAVY, RED, load_csv, load_seasons, load_summary, page_header, style_fig

page_header(
    "Data, limitations & ethics", "Where the numbers come from, and what they can't tell you"
)

summary = load_summary()
seasons = load_seasons()

st.markdown("### Data source")
st.markdown(
    "All data comes from **[Baseball Savant](https://baseballsavant.mlb.com)**, MLB's public site for "
    "**Statcast** pitch-tracking data. We exported the *custom pitcher leaderboard* for every regular season of "
    "the Statcast era (2015–2025), one row per pitcher per season, with results (ERA, strikeouts, walks), pitch "
    "characteristics (velocity, spin, movement, pitch mix) and contact quality (whiff, chase, hard-hit and "
    "barrel rates)."
)

st.markdown("### Key characteristics")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Raw pitcher-seasons", f"{summary['n_raw']:,}")
c2.metric("After cleaning (100+ batters faced)", f"{summary['n_sample']:,}")
c3.metric("Unique pitchers", f"{summary['n_pitchers']:,}")
c4.metric("Year-to-year pairs (150+ BF both years)", f"{summary['n_pairs']:,}")

col_a, col_b = st.columns([3, 2])
with col_a:
    counts = seasons.groupby(["year", "role"]).size().reset_index(name="pitchers")
    counts["role"] = counts["role"].map({"SP": "Starters", "RP": "Relievers"})
    fig = px.bar(
        counts,
        x="year",
        y="pitchers",
        color="role",
        barmode="stack",
        color_discrete_map={"Starters": NAVY, "Relievers": RED},
        title="Pitcher-seasons in the sample, by year and role",
        labels={"year": "", "pitchers": "Pitcher-seasons"},
    )
    st.plotly_chart(style_fig(fig, 380), width="stretch")
    st.caption("2020 was a 60-game season, so far fewer pitchers reached 100 batters faced.")
with col_b:
    st.markdown("**What each row contains**")
    st.markdown(
        "- **Results:** ERA, FIP, xERA, WHIP, K%, BB%\n"
        "- **Stuff:** fastball velocity & spin, induced vertical break\n"
        "- **Pitch mix:** % four-seamers, sinkers, cutters, sliders, sweepers, curves, changeups, splitters\n"
        "- **Plate discipline:** whiff, chase, zone and first-pitch strike rates\n"
        "- **Contact quality:** hard-hit rate, barrel rate, exit velocity, xwOBA\n"
        "- **Context:** age, handedness, role (starter if half or more of games were starts)"
    )

with st.expander("Preview the cleaned data"):
    cols = [
        "name",
        "year",
        "role",
        "age",
        "ip",
        "era",
        "fip",
        "k_pct",
        "bb_pct",
        "whiff_pct",
        "fb_velo",
        "pct_breaking",
    ]
    st.dataframe(
        seasons[cols].sort_values(["year", "ip"], ascending=False).head(200).round(2),
        width="stretch",
        hide_index=True,
    )

st.markdown("### Limitations")
surv = load_csv("survivorship.csv")
back = surv[surv.returned.str.startswith("Back")].iloc[0]
gone = surv[surv.returned == "Dropped out"].iloc[0]
st.markdown(f"""
- **Survivorship bias.** Our next-season models only see pitchers who pitched enough in *both* years. Of the
  eligible pitcher-seasons, **{int(gone.n):,} pitchers dropped out** (injury, demotion, release). They were worse to
  begin with: median ERA **{gone.era:.2f}** vs **{back.era:.2f}** for those who returned, and a lower strikeout rate
  ({gone.k_pct:.1f}% vs {back.k_pct:.1f}%). Predictions describe pitchers who *kept pitching*, not all pitchers.
- **Rule and equipment changes.** The 2021 sticky-substance crackdown and the 2023 pitch clock and shift ban change
  the baseline mid-dataset. Our test seasons (2023–2025) are all after the pitch clock.
- **ERA is noisy.** It depends on defense, parks and sequencing luck, which caps how well any model can predict it.
  We also model FIP and K%, which depend less on luck.
- **Season-level data only.** We use season averages, not individual pitches, and no injury, park or team-defense data.
- **Sample cutoffs.** Pitchers with fewer than {summary['min_bf']} batters faced in a season are excluded
  ({summary['dropped_low_bf']:,} rows), so mop-up relievers and September call-ups are underrepresented.
""")

st.markdown("### Ethical considerations")
st.markdown("""
- **How the data was collected.** Statcast uses stadium cameras and radar to track every pitch in every MLB
  game. Players are tracked as a condition of employment; they did not individually consent to public release of
  this data, even though it is published openly for fans and researchers.
- **Who is represented.** Only major-league pitchers. Minor-league, college, international and women's baseball
  are absent, so none of these findings should be assumed to generalize to them.
- **Bias in the outcome.** Who gets innings is decided by teams, so the data reflects front-office choices
  (for example, who gets a second chance after a bad year), not just ability.
- **Appropriate use.** Predictions about real people can affect contracts, roster spots and reputations. Our
  models explain only part of next-season performance and should not be used to judge an individual pitcher.
  A drop in velocity is **not** evidence of an injury. We report associations with uncertainty, not causes.
- **Terms of use.** The data is used for education, with credit to MLB Advanced Media / Baseball Savant.
""")
