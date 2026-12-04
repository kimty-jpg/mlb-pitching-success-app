"""Entry point for the Streamlit app.

Run locally with:  streamlit run streamlit_app.py
Each page lives in ./app_pages and is registered here in reading order.
"""

import streamlit as st

st.set_page_config(
    page_title="What Makes an MLB Pitcher Successful?", page_icon="⚾", layout="wide"
)

pages = {
    "Project": [
        st.Page("app_pages/home.py", title="Overview", icon=":material/home:", default=True),
        st.Page("app_pages/data.py", title="Data, limits & ethics", icon=":material/database:"),
        st.Page("app_pages/approach.py", title="Our approach", icon=":material/route:"),
    ],
    "Results": [
        st.Page(
            "app_pages/trends.py", title="How pitching changed", icon=":material/trending_up:"
        ),
        st.Page("app_pages/drivers.py", title="What drives success", icon=":material/insights:"),
        st.Page(
            "app_pages/predict.py",
            title="Predicting next season",
            icon=":material/online_prediction:",
        ),
    ],
    "Explore": [
        st.Page(
            "app_pages/explorer.py", title="Pitcher explorer", icon=":material/person_search:"
        ),
        st.Page(
            "app_pages/projections.py", title="2026 projections", icon=":material/calendar_month:"
        ),
    ],
}

st.navigation(pages).run()
