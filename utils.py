"""Shared helpers for the Streamlit app: data loading, labels and chart styling."""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).parent / "data"

# Colors used across every chart so the app reads as one system
NAVY = "#0C2340"
RED = "#C8102E"
GRAY = "#9AA3AE"
LIGHT = "#E8EBEF"
ROLE_COLORS = {"SP": NAVY, "RP": RED, "All": GRAY}
ROLE_NAMES = {"SP": "Starters", "RP": "Relievers", "All": "All pitchers"}

TEAM = "Tyler Kim & Jack Dawson"
TITLE = "What Makes an MLB Pitcher Successful?"

# Friendly names for the columns people can pick in the app
METRIC_LABELS = {
    "era": "ERA",
    "fip": "FIP",
    "xera": "xERA",
    "whip": "WHIP",
    "k_pct": "Strikeout rate (K%)",
    "bb_pct": "Walk rate (BB%)",
    "k_bb_pct": "K-BB%",
    "whiff_pct": "Whiff rate",
    "chase_pct": "Chase rate",
    "hard_hit_pct": "Hard-hit rate",
    "barrel_pct": "Barrel rate",
    "fb_velo": "Fastball velocity (mph)",
    "fb_spin": "Fastball spin (rpm)",
    "pct_fastball": "Fastball usage %",
    "pct_breaking": "Breaking-ball usage %",
    "pct_offspeed": "Offspeed usage %",
    "pct_sweeper": "Sweeper usage %",
    "share_95plus": "Share of pitchers at 95+ mph (%)",
    "ip": "Innings pitched",
    "age": "Age",
}

# k-means cluster ids -> archetype names, named after inspecting the centroids
ARCHETYPES = {
    0: "Fastball-first",  # ~75% fastballs, average velocity
    1: "Power breaking-ball arm",  # 94.6 mph, 42% breaking balls, 27% K rate
    2: "Contact-prone mixer",  # most hard contact allowed, highest ERA
    3: "Changeup specialist",  # 26% offspeed pitches
}


@st.cache_data
def load_csv(name: str) -> pd.DataFrame:
    """Read one of the pre-computed result tables from ./data (cached across reruns)."""
    return pd.read_csv(DATA_DIR / name)


@st.cache_data
def load_summary() -> dict:
    """Key counts and test statistics written by the analysis pipeline."""
    with open(DATA_DIR / "summary.json") as f:
        return json.load(f)


@st.cache_data
def load_seasons() -> pd.DataFrame:
    """Pitcher-season table joined with each season's archetype label."""
    seasons = load_csv("pitcher_seasons.csv")
    arch = load_csv("archetypes.csv")
    seasons = seasons.merge(arch, on=["player_id", "year"], how="left")
    seasons["archetype"] = seasons["cluster"].map(ARCHETYPES)
    return seasons


def style_fig(fig, height: int = 420):
    """Apply one clean, consistent look to a Plotly figure."""
    fig.update_layout(
        height=height,
        template="plotly_white",
        margin=dict(l=10, r=10, t=60, b=10),
        font=dict(size=14),
        legend=dict(orientation="h", yanchor="top", y=-0.15, x=0, title=None),
        title_font=dict(size=18),
    )
    return fig


def page_header(title: str, subtitle: str = "") -> None:
    """Consistent page heading with the project name and team in the sidebar."""
    st.sidebar.markdown(f"**{TITLE}**  \n{TEAM}  \nDS 201 · Fall 2026")
    st.title(title)
    if subtitle:
        st.caption(subtitle)
