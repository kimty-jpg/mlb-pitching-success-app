"""Predicting next season: model comparison, predicted vs actual, and feature importance."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import GRAY, NAVY, RED, load_csv, load_summary, page_header, style_fig

page_header(
    "Predicting next season", "Can this year's numbers forecast next year? (machine learning)"
)

summary = load_summary()
results = load_csv("model_results.csv")
importance = load_csv("feature_importance.csv")
preds = load_csv("test_predictions.csv")

TARGET_KEYS = {"ERA": "era", "FIP": "fip", "K%": "k_pct"}
UNITS = {"ERA": "runs per 9", "FIP": "runs per 9", "K%": "percentage points"}

target = st.radio(
    "What should the model predict for next season?",
    list(TARGET_KEYS),
    horizontal=True,
    help="ERA is what teams care about; FIP removes some defense and luck; K% is a pure skill.",
)
res = results[results.target == target].copy()
best = res[res.feature_set != "-"].sort_values("rmse").iloc[0]
naive = res[res.model == "Baseline: same as last year"].iloc[0]
league = res[res.model == "Baseline: league average"].iloc[0]

c1, c2, c3 = st.columns(3)
c1.metric("Best model", f"{best.model}", f"{best.feature_set} features", delta_color="off")
c2.metric(
    "Test error (RMSE)",
    f"{best.rmse:.2f}",
    f"{best.rmse - naive.rmse:+.2f} vs 'same as last year'",
    delta_color="inverse",
)
c3.metric("Variation explained (R²)", f"{best.r2:.2f}")

# --- model comparison -----------------------------------------------------------------
st.markdown("### Model comparison on unseen seasons")
st.caption(
    f"Trained on {summary['train_years']}; tested on {summary['test_years']} "
    f"({summary['n_test']:,} pitcher pairs). Lower error is better."
)
models = res[res.feature_set != "-"]
fig = px.bar(
    models,
    x="feature_set",
    y="rmse",
    color="model",
    barmode="group",
    category_orders={"feature_set": ["Traditional", "Statcast", "Both"]},
    color_discrete_sequence=[NAVY, RED, GRAY],
    labels={"feature_set": "Feature set", "rmse": f"RMSE ({UNITS[target]})"},
    text=models.rmse.round(2),
)
for row, dash in [(naive, "dot"), (league, "dash")]:
    fig.add_hline(
        y=row.rmse,
        line_dash=dash,
        line_color="#555",
        annotation_text=f"{row.model.replace('Baseline: ', 'Baseline: ')} ({row.rmse:.2f})",
        annotation_position="top right",
    )
low = min(models.rmse.min(), league.rmse, naive.rmse)
fig.update_yaxes(range=[low * 0.8, max(models.rmse.max(), league.rmse, naive.rmse) * 1.08])
fig.update_layout(title=f"Next-season {target}: error by model and feature set")
st.plotly_chart(style_fig(fig, 460), width="stretch")

with st.expander("Full results table"):
    st.dataframe(
        res[["model", "feature_set", "rmse", "mae", "r2"]].sort_values("rmse").round(3),
        hide_index=True,
        width="stretch",
    )

trad = models[models.feature_set == "Traditional"].rmse.min()
stat = models[models.feature_set == "Statcast"].rmse.min()
st.markdown(
    f"**Statcast beats traditional stats** for next-season {target}: best error {stat:.2f} vs {trad:.2f} "
    f"({UNITS[target]}). Adding traditional stats to Statcast adds little. This supports our hypothesis H2. "
    "The three model types perform similarly; the simple, interpretable ridge regression is as good as the tree "
    "ensembles, which suggests the relationships are mostly linear."
)
if target == "ERA":
    st.warning(
        f"Next-season ERA is hard to predict: even the best model explains only {100 * best.r2:.0f}% of the variation, "
        f"because so much of ERA is defense and luck. Guessing *same as last year* is worse than guessing the league "
        "average!",
        icon=":material/warning:",
    )

# --- predicted vs actual ------------------------------------------------------------
key = TARGET_KEYS[target]
st.markdown("### Predicted vs actual (test seasons)")
left, right = st.columns([3, 2])
with left:
    role_pick = st.segmented_control("Pitchers", ["All", "Starters", "Relievers"], default="All")
    p = (
        preds
        if role_pick in (None, "All")
        else preds[preds.role == ("SP" if role_pick == "Starters" else "RP")]
    )
    fig = px.scatter(
        p,
        x=f"{key}_pred",
        y=f"{key}_actual",
        color="role",
        opacity=0.55,
        color_discrete_map={"SP": NAVY, "RP": RED},
        hover_name="name",
        hover_data={"season_pred_for": True, f"{key}_last": ":.2f"},
        labels={
            f"{key}_pred": f"Predicted {target}",
            f"{key}_actual": f"Actual {target}",
            "season_pred_for": "Season",
            f"{key}_last": f"Previous {target}",
            "role": "Role",
        },
    )
    lo, hi = p[[f"{key}_pred", f"{key}_actual"]].quantile([0.01, 0.99]).values.flatten()[[0, -1]]
    fig.add_trace(
        go.Scatter(
            x=[lo, hi],
            y=[lo, hi],
            mode="lines",
            line=dict(dash="dash", color="#555"),
            name="Perfect prediction",
        )
    )
    fig.update_layout(
        title=f"Each dot is one pitcher-season ({summary[f'best_model_{key}']}, Both features)"
    )
    st.plotly_chart(style_fig(fig, 460), width="stretch")
with right:
    st.markdown("**Biggest misses**")
    p = p.assign(error=p[f"{key}_actual"] - p[f"{key}_pred"])
    show = p.reindex(p.error.abs().sort_values(ascending=False).index).head(8)
    st.dataframe(
        show[["name", "season_pred_for", f"{key}_pred", f"{key}_actual"]]
        .round(2)
        .rename(
            columns={
                "name": "Pitcher",
                "season_pred_for": "Season",
                f"{key}_pred": "Predicted",
                f"{key}_actual": "Actual",
            }
        ),
        hide_index=True,
        width="stretch",
    )
    st.caption(
        "Points spread out along the line: the model gets the direction right but misses many individual "
        "seasons. Predictions are pulled toward the average, which is expected for a noisy target."
    )

# --- feature importance ---------------------------------------------------------------
st.markdown("### Which features does the model rely on?")
model_pick = st.selectbox("Model", importance.model.unique(), index=0)
imp = importance[(importance.target == target) & (importance.model == model_pick)].sort_values(
    "importance"
)
imp = imp.tail(10)
fig = go.Figure(
    go.Bar(
        x=imp.importance,
        y=imp.feature,
        orientation="h",
        marker_color=NAVY,
        error_x=dict(type="data", array=imp.sd, color=GRAY),
    )
)
fig.update_layout(
    title=f"Permutation importance: how much test error rises when a feature is shuffled ({target})"
)
fig.update_xaxes(title=f"Increase in RMSE ({UNITS[target]})")
st.plotly_chart(style_fig(fig, 440), width="stretch")
st.markdown(
    "Strikeout skill (K%, whiff rate) and quality of contact allowed (xwOBA, barrels) carry the predictions. "
    "This year's ERA adds almost nothing once those are known, which matches the stability results."
)
