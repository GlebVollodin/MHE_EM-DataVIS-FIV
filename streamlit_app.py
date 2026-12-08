import streamlit as st

from utils.data import load_survey

st.set_page_config(layout="wide")

page = st.navigation(
    [
        st.Page(
            "app_pages/overview.py",
            title="Overview",
            icon=":material/equalizer:",
            help=(
                "How often each mental health condition scores high and which "
                "favourite genres respondents have. Filter by age group."
            ),
        ),
        st.Page(
            "app_pages/deep_dive.py",
            title="Deep dive",
            icon=":material/insights:",
            help=(
                "Symptoms by age group and genre, the role of tempo (BPM), and "
                "whether music helps, per favourite genre."
            ),
        ),
    ],
    position="sidebar",
)

with st.sidebar:
    st.caption(
        "Music & Mental Health Survey (MxMH), 736 respondents, Aug–Nov 2022. "
        "Scores are self-reported (0–10); a high score means 7 or more."
    )
    st.caption(":red[Correlation, not causation.] Nothing here is medical advice.")

load_survey()  # Warm the cache before any page draws
st.title("Music & mental health", icon=":material/skull:", anchor=False)
page.run()
