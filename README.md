# What Makes an MLB Pitcher Successful? — Streamlit Web App

**DS 201 Principles of Data Science · Lafayette College · Fall 2026**
**Team:** Tyler Kim & Jack Dawson

**Live app:** https://mlb-pitching-success.streamlit.app
**Data & analysis repository:** https://github.com/kimty-jpg/mlb-pitching-success-analysis

An interactive dashboard on which pitch and season statistics (velocity, spin, pitch mix, strikeout, walk and
contact rates) go with MLB pitcher success, and how well they predict a pitcher's next season. It uses
Statcast data from [Baseball Savant](https://baseballsavant.mlb.com), 2015–2025 (5,425 pitcher-seasons).

## Key features

| Page | What you can do |
| --- | --- |
| **Overview** | Problem statement, team, and the four headline findings with key numbers |
| **Data, limits & ethics** | Data source, key characteristics, a preview of the cleaned data, limitations (including a survivorship-bias check), and ethical considerations |
| **Our approach** | Plain-language summary of the cleaning, analysis and machine-learning steps, plus a glossary |
| **How pitching changed** | Pick any statistic and role to see its 2015–2025 league trend; pitch-mix shift chart |
| **What drives success** | Year-to-year stability (toggle: repeatability vs predicting next-year ERA), regression drivers for starters vs relievers, correlation heatmap, and a velocity-gain hypothesis test with a selectable outcome |
| **Predicting next season** | Choose the target (ERA, FIP or K%) and compare Ridge, Random forest and Gradient boosting across Traditional / Statcast / Both feature sets against baselines; predicted-vs-actual scatter with hover names, biggest misses, and permutation feature importance |
| **Pitcher explorer** | Search any pitcher: career trend vs league average, pitch mix by season, percentile ranks among peers, k-means pitcher archetype |
| **2026 projections** | Sortable, searchable table of projected 2026 ERA, FIP and K% for every pitcher with 150+ batters faced in 2025 |

## Repository structure

```
mlb-pitching-success-app/
├── streamlit_app.py        # Entry point: page config and navigation (st.navigation)
├── utils.py                # Shared helpers: cached data loading, labels, colors, chart styling
├── app_pages/              # One file per page, in reading order
│   ├── home.py             # Overview: title, team, question, key findings
│   ├── data.py             # Data source, characteristics, limitations, ethics
│   ├── approach.py         # Analysis and modeling approach
│   ├── trends.py           # League trends 2015-2025 (interactive)
│   ├── drivers.py          # Stability, regression drivers, velocity hypothesis test
│   ├── predict.py          # Model comparison, predicted vs actual, feature importance
│   ├── explorer.py         # Individual pitcher lookup and archetypes
│   └── projections.py      # 2026 projections table
├── data/                   # Pre-computed results produced by the analysis repository's pipeline
│   ├── pitcher_seasons.csv     # Cleaned pitcher-season table (5,425 rows)
│   ├── league_trends.csv       # League averages by season and role
│   ├── stability.csv           # Year-to-year correlations
│   ├── drivers.csv             # Standardized regression coefficients (SP / RP)
│   ├── model_results.csv       # Test-set RMSE / MAE / R² for every model, feature set and target
│   ├── test_predictions.csv    # Predicted vs actual on the 2023-2025 test seasons
│   ├── feature_importance.csv  # Permutation importance
│   ├── projections_2026.csv    # Final-model projections from 2025 seasons
│   └── ...                     # Archetypes, survivorship, correlation matrix, summary.json
└── requirements.txt
```

The app does no model training itself: all heavy computation happens in the
[analysis repository](https://github.com/kimty-jpg/mlb-pitching-success-analysis), whose `pipeline.py` writes the
files in `data/`. This keeps the app fast and the results reproducible.

## Run locally

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Data credit

Statcast data © MLB Advanced Media, accessed through Baseball Savant for educational use.
