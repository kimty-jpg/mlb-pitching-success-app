"""Pitcher explorer: look up any pitcher's seasons, archetype and how he compares to the league."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import (
    ARCHETYPES,
    METRIC_LABELS,
    NAVY,
    RED,
    GRAY,
    load_csv,
    load_seasons,
    page_header,
    style_fig,
)

page_header(
    "Pitcher explorer", "Look up any pitcher with 100+ batters faced in a season, 2015–2025"
)

seasons = load_seasons()
trends = load_csv("league_trends.csv")

# Default to the pitcher with the most innings in 2025 so the page opens on someone familiar
names = seasons.groupby("name").ip.sum().sort_values(ascending=False).index.tolist()
default = seasons[seasons.year == 2025].sort_values("ip", ascending=False).name.iloc[0]
pitcher = st.selectbox("Pitcher", sorted(names), index=sorted(names).index(default))
career = seasons[seasons.name == pitcher].sort_values("year")
latest = career.iloc[-1]

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric(f"{int(latest.year)} ERA", f"{latest.era:.2f}")
c2.metric("FIP", f"{latest.fip:.2f}")
c3.metric("K%", f"{latest.k_pct:.1f}%")
c4.metric(
    "Fastball velo", f"{latest.fb_velo:.1f} mph" if latest.fb_velo == latest.fb_velo else "–"
)
c5.metric("Archetype", latest.archetype if isinstance(latest.archetype, str) else "–")
st.caption(
    f"{'Starter' if latest.role == 'SP' else 'Reliever'} · throws {latest.hand} · age {int(latest.age)} in "
    f"{int(latest.year)} · {len(career)} qualifying season(s)"
)

left, right = st.columns(2)
with left:
    metric = st.selectbox(
        "Career trend",
        [
            "era",
            "fip",
            "k_pct",
            "bb_pct",
            "whiff_pct",
            "fb_velo",
            "fb_spin",
            "hard_hit_pct",
            "barrel_pct",
        ],
        format_func=METRIC_LABELS.get,
    )
    lg = trends[trends.role == latest.role][["year", metric]] if metric in trends else None
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=career.year,
            y=career[metric],
            mode="lines+markers",
            name=pitcher,
            line=dict(color=RED, width=3),
        )
    )
    if lg is not None:
        fig.add_trace(
            go.Scatter(
                x=lg.year,
                y=lg[metric],
                mode="lines",
                name="League average (same role)",
                line=dict(color=GRAY, dash="dash"),
            )
        )
    fig.update_layout(title=f"{METRIC_LABELS[metric]} by season")
    st.plotly_chart(style_fig(fig, 380), width="stretch")
with right:
    mix_cols = {
        "pct_4seam": "4-seam",
        "pct_sinker": "Sinker",
        "pct_cutter": "Cutter",
        "pct_slider": "Slider",
        "pct_sweeper": "Sweeper",
        "pct_curve": "Curve",
        "pct_change": "Changeup",
        "pct_splitter": "Splitter",
    }
    mix = career.set_index("year")[list(mix_cols)].rename(columns=mix_cols).reset_index()
    mix = mix.melt(id_vars="year", var_name="pitch", value_name="pct")
    fig = px.bar(
        mix,
        x="year",
        y="pct",
        color="pitch",
        title="Pitch mix by season (%)",
        labels={"year": "", "pct": "% of pitches", "pitch": ""},
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    st.plotly_chart(style_fig(fig, 380), width="stretch")

# --- percentile comparison ------------------------------------------------------------------
st.markdown(
    f"### How {pitcher}'s {int(latest.year)} compares with other {'starters' if latest.role == 'SP' else 'relievers'}"
)
peers = seasons[(seasons.year == latest.year) & (seasons.role == latest.role)]
better_low = {
    "era",
    "fip",
    "bb_pct",
    "hard_hit_pct",
    "barrel_pct",
    "xwoba",
}  # lower is better for these
rows = []
for m in [
    "k_pct",
    "whiff_pct",
    "chase_pct",
    "bb_pct",
    "hard_hit_pct",
    "barrel_pct",
    "fb_velo",
    "era",
    "fip",
]:
    if latest[m] != latest[m]:  # skip missing values
        continue
    pct = (peers[m] < latest[m]).mean() * 100
    rows.append(
        {"stat": METRIC_LABELS.get(m, m), "percentile": 100 - pct if m in better_low else pct}
    )
pr = pd.DataFrame(rows)
fig = go.Figure(
    go.Bar(
        x=pr.percentile,
        y=pr.stat,
        orientation="h",
        marker_color=[RED if v >= 50 else NAVY for v in pr.percentile],
        text=pr.percentile.round(0).astype(int),
        textposition="outside",
    )
)
fig.add_vline(x=50, line_dash="dash", line_color="#555")
fig.update_xaxes(range=[0, 108], title="Percentile (higher = better)")
fig.update_layout(title=f"Percentile rank among {len(peers)} {latest.role}s in {int(latest.year)}")
st.plotly_chart(style_fig(fig, 420), width="stretch")

with st.expander("All seasons for this pitcher"):
    cols = [
        "year",
        "role",
        "age",
        "ip",
        "era",
        "fip",
        "xera",
        "whip",
        "k_pct",
        "bb_pct",
        "whiff_pct",
        "fb_velo",
        "archetype",
    ]
    st.dataframe(career[cols].round(2), hide_index=True, width="stretch")

# --- archetypes ---------------------------------------------------------------------------------
st.markdown("### Pitcher archetypes (k-means clustering)")
prof = load_csv("archetype_profiles.csv")
prof["archetype"] = prof.cluster.map(ARCHETYPES)
show = prof[
    [
        "archetype",
        "n",
        "fb_velo",
        "pct_fastball",
        "pct_breaking",
        "pct_offspeed",
        "k_pct",
        "bb_pct",
        "hard_hit_pct",
        "era",
    ]
].round(1)
st.dataframe(
    show.rename(
        columns={
            "archetype": "Archetype",
            "n": "Seasons",
            "fb_velo": "FB velo",
            "pct_fastball": "FB %",
            "pct_breaking": "Breaking %",
            "pct_offspeed": "Offspeed %",
            "k_pct": "K%",
            "bb_pct": "BB%",
            "hard_hit_pct": "Hard-hit %",
            "era": "Avg ERA",
        }
    ),
    hide_index=True,
    width="stretch",
)
st.caption(
    "Four styles found by grouping pitcher-seasons with similar velocity, pitch mix, strikeout, walk, zone and "
    "hard-contact rates. Power breaking-ball arms have the lowest ERA; contact-prone mixers the highest."
)
