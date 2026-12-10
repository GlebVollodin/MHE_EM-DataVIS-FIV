from base64 import b64encode
from pathlib import Path

import streamlit as st

from utils.data import load_survey
from utils.filters import active_filters, filtered_survey, render_filters

HERO = Path(__file__).parent / "assets" / "hero.svg"
COURSE = "EM-DataVIS-FIV ILV"
GROUP = "Group 6"
MEMBERS = [
    "Abigail Fabian Havor (cc251080)",
    "Hleb Volodin (cc252001)",
    "Elena Steidel (cc251073)",
    "Anja Marro (cc251009)",
]
# Subtle film-grain texture over the flat dark green background (requested style).
GRAIN_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'>"
    "<filter id='g'><feTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' "
    "stitchTiles='stitch'/><feColorMatrix type='saturate' values='0'/></filter>"
    "<rect width='180' height='180' filter='url(#g)'/></svg>"
)
# Base64, because the HTML sanitizer drops a <style> whose text contains raw markup.
GRAIN = "data:image/svg+xml;base64," + b64encode(GRAIN_SVG.encode()).decode()

st.set_page_config(layout="wide")
st.html(
    "<style>body::after { content: ''; position: fixed; inset: 0; pointer-events: none; "
    f'z-index: 999999; opacity: 0.05; background-image: url("{GRAIN}"); }}'
    # The small-group toast (the app's only toast): blue with white text (6.8:1).
    # st.toast has no color or key option, so this targets its test id.
    '[data-testid="stToast"] { background-color: #1E5AA8; }'
    '[data-testid="stToast"], [data-testid="stToast"] * { color: #FFFFFF; }'
    # Course, group and members under the title, in white.
    ".st-key-team_info, .st-key-team_info * { color: #FFFFFF; }"
    # Sidebar show/hide toggle (« in the sidebar, » in the header when collapsed):
    # bigger, white and always visible. No theme option exists, so this targets test ids.
    '[data-testid="stSidebarCollapseButton"], [data-testid="stExpandSidebarButton"] '
    "{ display: flex !important; visibility: visible !important; opacity: 1 !important; }"
    '[data-testid="stSidebarCollapseButton"] button, [data-testid="stExpandSidebarButton"] '
    "{ width: 2.75rem; height: 2.75rem; color: #FFFFFF; }"
    '[data-testid="stSidebarCollapseButton"] [data-testid="stIconMaterial"], '
    '[data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"] '
    "{ font-size: 2rem; color: #FFFFFF; }"
    "</style>"
)

page = st.navigation(
    [
        st.Page(
            "app_pages/overview.py",
            title="Overview",
            icon=":material/equalizer:",
            help=(
                "Average score per mental health condition and the favourite "
                "genres of the respondents matching the sidebar filters."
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
    render_filters()
    st.caption(
        "Music & Mental Health Survey (MxMH), 736 respondents, Aug–Nov 2022. "
        "Scores are self-reported (0–10); a high score means 7 or more."
    )
    st.markdown(":yellow[**Correlation, not causation.**] Nothing here is medical advice.")

total = len(load_survey())
selected = len(filtered_survey())
filters = active_filters()

with st.container(horizontal=True, vertical_alignment="center", gap="medium"):
    # Plain <img> instead of st.image, so the illustration has no fullscreen button.
    hero_uri = "data:image/svg+xml;base64," + b64encode(HERO.read_bytes()).decode()
    st.html(f'<img src="{hero_uri}" alt="" width="150" height="102">', width="content")
    with st.container(gap=None):
        st.title("Music & mental health", anchor=False)
        with st.container(key="team_info", gap=None):
            st.markdown(f"**{COURSE}** · {GROUP}")
            # Non-breaking spaces keep each name and ID together when the line wraps.
            st.markdown(" · ".join(m.replace(" ", " ") for m in MEMBERS))
        st.markdown("---")
        st.info(
            f"Showing **{selected}** of {total} respondents; \n "
            + (f"Filters: {', '.join(filters)}" if filters else "No filters applied")
        )

if selected == 0:
    st.warning(
        "No respondents match these filters. Switch some off in the sidebar.",
        title="Nothing to show",
        icon=":material/filter_alt_off:",
    )
    st.stop()
# Toast once per filter change, not on every rerun (chart clicks, page switches).
if selected < 30 and st.session_state.get("small_group_toasted") != filters:
    st.toast(
        f"**Small group:** only {selected} respondent{'s' if selected != 1 else ''} "
        "match these filters, so averages can swing a lot.",
        icon=":material/info:",
    )
st.session_state["small_group_toasted"] = filters if selected < 30 else None

page.run()
