"""League trends page: how pitching changed from 2015 to 2025 (interactive)."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import (
    METRIC_LABELS,
    NAVY,
    RED,
    GRAY,
    ROLE_COLORS,
    ROLE_NAMES,
    load_csv,
    page_header,
    style_fig,
)

page_header(
    "How pitching changed, 2015–2025", "League-wide trends for pitchers with 100+ batters faced"
)

trends = load_csv("league_trends.csv")
all_p = trends[trends.role == "All"].set_index("year")

c1, c2, c3 = st.columns(3)
c1.metric(
    "Avg fastball velocity",
    f"{all_p.loc[2025, 'fb_velo']:.1f} mph",
    f"{all_p.loc[2025, 'fb_velo'] - all_p.loc[2015, 'fb_velo']:+.1f} since 2015",
)
c2.metric(
    "Pitchers averaging 95+ mph",
    f"{all_p.loc[2025, 'share_95plus']:.0f}%",
    f"{all_p.loc[2025, 'share_95plus'] - all_p.loc[2015, 'share_95plus']:+.0f} pts since 2015",
)
c3.metric(
    "Fastballs as % of pitches",
    f"{all_p.loc[2025, 'pct_fastball']:.0f}%",
    f"{all_p.loc[2025, 'pct_fastball'] - all_p.loc[2015, 'pct_fastball']:+.0f} pts since 2015",
    delta_color="off",
)

# --- interactive trend chart -------------------------------------------------
st.markdown("### Explore a trend")
metric_options = [
    "fb_velo",
    "share_95plus",
    "k_pct",
    "bb_pct",
    "whiff_pct",
    "era",
    "fb_spin",
    "pct_fastball",
    "pct_breaking",
    "pct_sweeper",
]
left, right = st.columns([1, 3])
with left:
    metric = st.selectbox("Statistic", metric_options, format_func=lambda m: METRIC_LABELS[m])
    roles = st.multiselect(
        "Pitchers", ["SP", "RP", "All"], default=["SP", "RP"], format_func=ROLE_NAMES.get
    )
with right:
    sub = trends[trends.role.isin(roles)].copy()
    sub["role_name"] = sub.role.map(ROLE_NAMES)
    fig = px.line(
        sub,
        x="year",
        y=metric,
        color="role_name",
        markers=True,
        color_discrete_map={ROLE_NAMES[r]: c for r, c in ROLE_COLORS.items()},
        labels={"year": "", metric: METRIC_LABELS[metric]},
        title=f"{METRIC_LABELS[metric]} by season",
    )
    fig.add_vrect(
        x0=2019.5,
        x1=2020.5,
        fillcolor=GRAY,
        opacity=0.15,
        line_width=0,
        annotation_text="60-game season",
        annotation_position="top left",
    )
    st.plotly_chart(style_fig(fig), width="stretch")

# --- pitch mix ----------------------------------------------------------------
st.markdown("### Fewer fastballs, more breaking balls")
fig = go.Figure()
for col, name, color in [
    ("pct_fastball", "Fastballs", NAVY),
    ("pct_breaking", "Breaking balls", RED),
    ("pct_offspeed", "Offspeed", GRAY),
]:
    fig.add_trace(
        go.Scatter(
            x=all_p.index,
            y=all_p[col],
            name=name,
            mode="lines+markers",
            line=dict(color=color, width=3),
        )
    )
fig.update_yaxes(title="% of all pitches", range=[0, 70])
fig.update_layout(title="League pitch mix (pitch-weighted)")
st.plotly_chart(style_fig(fig), width="stretch")

st.markdown(f"""
**What this means.** Average fastball velocity rose about
{all_p.loc[2025, 'fb_velo'] - all_p.loc[2015, 'fb_velo']:.1f} mph,
with most of the jump after 2020, and the share of pitchers averaging 95+ went from
{all_p.loc[2015, 'share_95plus']:.0f}% to {all_p.loc[2025, 'share_95plus']:.0f}%. At the same time pitchers threw fewer
fastballs ({all_p.loc[2015, 'pct_fastball']:.0f}% → {all_p.loc[2025, 'pct_fastball']:.0f}%) and more breaking balls,
especially the sweeper. Strikeout rate peaked around 2020–21 and dipped slightly after the 2023 rule changes.
Because a "good" velocity in 2015 is average today, the regressions on the *What drives success* page include
season effects, and our prediction models are tested only on seasons after the ones they learned from.
""")
