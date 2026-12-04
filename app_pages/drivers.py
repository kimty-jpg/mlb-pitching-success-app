"""What drives success: stability, correlations, regression drivers and the velocity test."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import GRAY, NAVY, RED, load_csv, load_summary, page_header, style_fig

page_header(
    "What drives pitcher success?",
    "Which skills repeat, which go with a low ERA, and does velocity help?",
)

summary = load_summary()
stab = load_csv("stability.csv")

# --- 1. stability ---------------------------------------------------------------
st.markdown("### 1 · Skills repeat from year to year. ERA mostly doesn't.")
view = st.radio(
    "Show",
    ["How well a stat repeats next season", "How well a stat predicts next season's ERA"],
    horizontal=True,
)
col = "r_next_same" if view.startswith("How well a stat repeats") else "r_next_era"
plot = stab.assign(value=stab[col].abs()).sort_values("value")
outcome = plot.metric.isin(["ERA", "FIP", "xERA", "WHIP"])
fig = go.Figure(
    go.Bar(
        x=plot.value,
        y=plot.metric,
        orientation="h",
        marker_color=[RED if o else NAVY for o in outcome],
        text=[f"{v:+.2f}" for v in plot[col]],
        textposition="outside",
    )
)
fig.update_xaxes(range=[0, 1.05], title="Correlation (absolute value)")
fig.update_layout(title=view + f" ({summary['n_pairs']:,} pitcher pairs)")
st.plotly_chart(style_fig(fig, 520), width="stretch")
era_r = stab.set_index("key").loc["era"]
k_r = stab.set_index("key").loc["k_pct"]
st.markdown(
    f"Red bars are run-prevention results; blue bars are underlying skills. ERA's year-to-year correlation is only "
    f"**{era_r.r_next_same:.2f}**, compared with **{k_r.r_next_same:.2f}** for strikeout rate. Switch the view: this "
    f"year's K% (r = {k_r.r_next_era:+.2f}) and xERA predict next year's ERA better than this year's ERA does "
    f"(r = {era_r.r_next_era:+.2f}). **Takeaway:** judge pitchers by the skills they control, not one season of runs "
    "allowed. This supports our hypothesis H3."
)

# --- 2. regression drivers ----------------------------------------------------------
st.markdown("### 2 · What goes with a low ERA?")
drivers = load_csv("drivers.csv")
order = drivers[drivers.role == "SP"].sort_values("coef", key=abs).feature.tolist()
fig = go.Figure()
for role, name, color in [("SP", "Starters", NAVY), ("RP", "Relievers", RED)]:
    d = drivers[drivers.role == role].set_index("feature").loc[order]
    r2 = summary["drivers_fit"][role]["r2"]
    fig.add_trace(
        go.Bar(
            x=d.coef,
            y=d.index,
            orientation="h",
            name=f"{name} (R² = {r2:.2f})",
            marker_color=color,
        )
    )
fig.add_vline(x=0, line_color="#333")
fig.update_layout(
    barmode="group", title="Change in ERA per 1 standard deviation of each skill (same season)"
)
fig.update_xaxes(title="← lowers ERA        raises ERA →")
st.plotly_chart(style_fig(fig, 480), width="stretch")
st.markdown(
    "A multiple linear regression on standardized features, with season effects. **Strikeout rate is the biggest "
    "factor**: one standard deviation more strikeouts goes with roughly 0.6 fewer runs per nine innings. **Barrel "
    "rate** (how often hitters square the ball up) is second and **walk rate** third. Fastball velocity looks small "
    "here because it works *through* strikeouts: harder throwers miss more bats. Together these skills explain "
    f"about {100 * summary['drivers_fit']['SP']['r2']:.0f}% of the differences in ERA among starters and "
    f"{100 * summary['drivers_fit']['RP']['r2']:.0f}% among relievers."
)

with st.expander("Correlation heatmap of the main statistics"):
    corr = load_csv("corr_matrix.csv").set_index("Unnamed: 0")
    corr.index.name = None
    fig = px.imshow(
        corr.round(2),
        text_auto=True,
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        aspect="auto",
    )
    st.plotly_chart(style_fig(fig, 620), width="stretch")

# --- 3. velocity hypothesis test --------------------------------------------------------
st.markdown("### 3 · Does gaining velocity help? (hypothesis test)")
vt = summary["velo_test"]
velo = load_csv("velo_change.csv")
left, right = st.columns([3, 2])
with left:
    stat = st.selectbox(
        "Outcome",
        ["d_era", "d_fip", "d_k"],
        format_func={
            "d_era": "Change in ERA",
            "d_fip": "Change in FIP",
            "d_k": "Change in K% (pts)",
        }.get,
    )
    fig = go.Figure(
        go.Bar(
            x=velo.group + " (n=" + velo.n.astype(str) + ")",
            y=velo[stat],
            marker_color=[RED, GRAY, NAVY],
            text=velo[stat].round(2),
            textposition="outside",
        )
    )
    fig.add_hline(y=0, line_color="#333")
    fig.update_layout(title="Average change the next season, by change in fastball velocity")
    st.plotly_chart(style_fig(fig, 400), width="stretch")
with right:
    t = vt[stat]
    st.metric("Gained 1+ mph", f"{t['gain_mean']:+.2f}")
    st.metric("Everyone else", f"{t['rest_mean']:+.2f}")
    st.markdown(
        f"Welch's t-test: **t = {t['t']:.1f}, p < 0.001** ({vt['n_gain']} gainers vs {vt['n_rest']:,} others)."
    )
st.caption(
    "This is an association, not proof that adding velocity causes improvement. Some gainers are pitchers "
    "returning healthy from injury, and ERA naturally drifts back toward average (regression to the mean)."
)
