"""App-wide filters: drawn once in the sidebar by the entrypoint, read by every page."""

import pandas as pd
import streamlit as st

from utils.data import AGE_GROUPS, load_survey

AGE_KEY = "filter_age_groups"
# Widget key -> (survey column answered Yes/No, toggle label)
HABITS = {
    "filter_foreign": ("Foreign languages", "Listens to foreign-language music"),
    "filter_composer": ("Composer", "Composes music"),
    "filter_instrument": ("Instrumentalist", "Plays an instrument"),
    "filter_explore": ("Exploratory", "Explores new artists and genres"),
}


def _reset() -> None:
    st.session_state[AGE_KEY] = []
    for key in HABITS:
        st.session_state[key] = False


def render_filters() -> None:
    """Draw the age group and habit filters (call inside `with st.sidebar:`)."""
    with st.container(border=True):
        st.pills(
            "Age groups",
            AGE_GROUPS,
            selection_mode="multi",
            key=AGE_KEY,
            help="Pick one or more age groups. None selected means all ages.",
        )
    with st.container(border=True):
        st.markdown("**Listening habits**")
        st.caption("Switch on to keep only respondents who answered yes.")
        for key, (_, label) in HABITS.items():
            st.toggle(label, key=key)
    st.button("Reset filters", icon=":material/restart_alt:", type="tertiary", on_click=_reset)


def active_filters() -> list[str]:
    labels = list(st.session_state.get(AGE_KEY) or [])
    labels += [label for key, (_, label) in HABITS.items() if st.session_state.get(key)]
    return labels


def filtered_survey() -> pd.DataFrame:
    """The survey restricted to the respondents matching the sidebar filters."""
    df = load_survey()
    ages = st.session_state.get(AGE_KEY) or []
    if ages:
        df = df[df["Age group"].isin(ages)]
    for key, (column, _) in HABITS.items():
        if st.session_state.get(key):
            df = df[df[column] == "Yes"]
    return df
