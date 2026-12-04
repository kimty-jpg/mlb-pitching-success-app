"""2026 projections: the final models applied to every pitcher's 2025 season."""

import plotly.express as px
import streamlit as st

from utils import NAVY, RED, load_csv, load_summary, page_header, style_fig

page_header("2026 projections", "What our models expect next season, based on each pitcher's 2025")

summary = load_summary()
proj = load_csv("projections_2026.csv")

st.markdown(
    f"We refit the best model for each target on all {summary['n_pairs']:,} pairs and applied it to every pitcher with "
    "150+ batters faced in 2025. Treat these as rough expectations: the ERA model's typical miss is more than a run."
)

left, right, third = st.columns(3)
role = left.segmented_control("Role", ["All", "Starters", "Relievers"], default="All")
sort_by = right.selectbox(
    "Sort by",
    [
        "Projected 2026 ERA",
        "Projected 2026 FIP",
        "Projected 2026 K%",
        "Biggest projected ERA drop",
        "Biggest projected ERA rise",
    ],
)
search = third.text_input("Search a pitcher", "")

p = proj.copy()
if role == "Starters":
    p = p[p.role == "SP"]
elif role == "Relievers":
    p = p[p.role == "RP"]
if search:
    p = p[p.name.str.contains(search, case=False)]
p["era_change"] = p.era_2026 - p.era

sort_map = {
    "Projected 2026 ERA": ("era_2026", True),
    "Projected 2026 FIP": ("fip_2026", True),
    "Projected 2026 K%": ("k_pct_2026", False),
    "Biggest projected ERA drop": ("era_change", True),
    "Biggest projected ERA rise": ("era_change", False),
}
col, asc = sort_map[sort_by]
table = p.sort_values(col, ascending=asc)[
    [
        "name",
        "role",
        "age",
        "ip",
        "era",
        "era_2026",
        "fip",
        "fip_2026",
        "k_pct",
        "k_pct_2026",
        "era_change",
    ]
]
st.dataframe(
    table.round(2).rename(
        columns={
            "name": "Pitcher",
            "role": "Role",
            "age": "Age (2025)",
            "ip": "IP (2025)",
            "era": "ERA 2025",
            "era_2026": "ERA 2026 (proj.)",
            "fip": "FIP 2025",
            "fip_2026": "FIP 2026 (proj.)",
            "k_pct": "K% 2025",
            "k_pct_2026": "K% 2026 (proj.)",
            "era_change": "ERA change",
        }
    ),
    hide_index=True,
    width="stretch",
    height=420,
)

fig = px.scatter(
    p,
    x="era",
    y="era_2026",
    color="role",
    hover_name="name",
    opacity=0.6,
    color_discrete_map={"SP": NAVY, "RP": RED},
    labels={"era": "2025 ERA", "era_2026": "Projected 2026 ERA", "role": "Role"},
)
fig.add_shape(type="line", x0=0, y0=0, x1=9, y1=9, line=dict(dash="dash", color="#555"))
fig.update_xaxes(range=[0, 9])
fig.update_yaxes(range=[1.5, 6.5])
fig.update_layout(title="Projections pull extreme ERAs back toward the middle")
st.plotly_chart(style_fig(fig, 440), width="stretch")
st.caption(
    "Pitchers far from the dashed line had a 2025 ERA their underlying skills don't support, so the model "
    "expects them to move toward the average (regression to the mean). Not a judgment of any individual player."
)
