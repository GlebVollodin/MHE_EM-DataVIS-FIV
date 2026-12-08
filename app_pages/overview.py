from html import escape

import pandas as pd
import streamlit as st

from utils.charts import (
    AXIS_STYLE,
    BLOOD,
    DRIED_BLOOD,
    GREY,
    ITEM_TOOLTIP,
    RED,
    tooltip,
)
from utils.data import AGE_GROUPS, condition_frequency, genre_summary, load_survey

ALL_AGES = "All ages"
CHART_HEIGHT = 440
TREEMAP_REDS = [RED, "#B80500", BLOOD, "#7A0400", DRIED_BLOOD]
TREEMAP_GREYS = ["#5A5A5A", "#3F3F3F", "#4D4D4D", "#333333"]

df = load_survey()

st.caption(
    "Pick an age group to see how often each condition scores high "
    "(7 or more out of 10) and which genres that group loves. "
    "Hover over any bar or tile for details."
)

age = st.segmented_control(
    "Age group",
    [ALL_AGES, *AGE_GROUPS],
    default=ALL_AGES,
    required=True,
    key="age_group",
    bind="query-params",
)
subset = df if age == ALL_AGES else df[df["Age group"] == age]

freq = condition_frequency(subset)
top = freq.iloc[int(freq["High score (%)"].argmax())]
answered = subset["Music effects"].notna().sum()
helps = (subset["Music effects"] == "Improve").sum() / answered if answered else 0.0

with st.container(horizontal=True):
    st.metric("Respondents", f"{len(subset):,}", border=True)
    st.metric(
        "Most frequent high score",
        str(top["Condition"]),
        border=True,
        help=f"{top['High score (%)']}% of this group rate it 7 or higher.",
    )
    st.metric("Say music improves their mental health", f"{helps:.0%}", border=True)
    st.metric(
        "Median listening time",
        f"{subset['Hours per day'].median():.1f} h/day",
        border=True,
    )


def with_prefix(frame: pd.DataFrame, prefix: str) -> pd.DataFrame:
    return frame.rename(columns={c: f"{prefix}: {c}" for c in frame.columns if c != "Condition"})


# Bar chart: the selected group in red, all ages in grey for comparison.
groups = [age] if age == ALL_AGES else [ALL_AGES, age]
bar_df = with_prefix(freq, age)
if age != ALL_AGES:
    bar_df = with_prefix(condition_frequency(df), ALL_AGES).merge(bar_df, on="Condition")

# A fixed y-axis max across age groups keeps bar heights comparable when switching.
y_max = max(
    condition_frequency(df[df["Age group"] == group])["High score (%)"].max() for group in AGE_GROUPS
)
y_max = int(-(-y_max // 10) * 10)

column_index = {name: i for i, name in enumerate(bar_df.columns)}
bar_series = []
for group in groups:
    series_tooltip = tooltip(
        bar_df,
        ["Condition"],
        [
            ("High score (≥ 7)", f"{group}: High score (%)", "%"),
            ("Respondents with high score", f"{group}: Respondents with high score", ""),
            ("Average score", f"{group}: Average score", " / 10"),
            ("Median score", f"{group}: Median score", " / 10"),
            ("Answered", f"{group}: Answered", " people"),
        ],
        heading_suffix=f" — {group}",
    )
    bar_series.append(
        {
            "type": "bar",
            "name": group,
            "encode": {"x": "Condition", "y": f"{group}: High score (%)"},
            "itemStyle": {"color": RED if group == age else GREY},
            "barMaxWidth": 56,
            "label": {
                "show": group == age,
                "position": "top",
                "color": "#FFFFFF",
                "formatter": f"{{@[{column_index[f'{group}: High score (%)']}]}}%",
            },
            "tooltip": series_tooltip,
        }
    )

# Treemap: biggest genres in shades of red, the rest in greys.
genres = genre_summary(subset)
treemap_data = []
for rank, genre in enumerate(genres.to_dict("records")):
    if rank < len(TREEMAP_REDS):
        color = TREEMAP_REDS[rank]
    else:
        color = TREEMAP_GREYS[rank % len(TREEMAP_GREYS)]
    details = "<br/>".join(
        [
            f"<b>{escape(genre['Fav genre'])}</b>",
            f"Fans: <b>{genre['Respondents']}</b> ({genre['Share (%)']}% of {escape(age.lower())})",
            f"Median age: <b>{genre['Median age']:.0f}</b>",
            f"Listening: <b>{genre['Hours per day']} h/day</b>",
            f"Say music improves: <b>{genre['Music improves (%)']}%</b>",
            "Average scores (0–10):",
            f"Anxiety <b>{genre['Anxiety']}</b> · Depression <b>{genre['Depression']}</b>",
            f"Insomnia <b>{genre['Insomnia']}</b> · OCD <b>{genre['OCD']}</b>",
        ]
    )
    treemap_data.append(
        {
            "name": genre["Fav genre"],
            "value": int(genre["Respondents"]),
            "itemStyle": {"color": color},
            "tooltip": {"formatter": details},
        }
    )

left, right = st.columns(2)

with left, st.container(border=True):
    st.subheader("How often conditions hit hard", anchor=False)
    st.caption(
        "Share of respondents who rate a condition 7 or higher."
        + ("" if age == ALL_AGES else f" :red[Red: {age}] · Grey: all ages.")
    )
    st.echarts_chart(
        {
            "tooltip": ITEM_TOOLTIP,
            "legend": {"show": age != ALL_AGES, "top": 0, "textStyle": {"color": "#FFFFFF"}},
            "grid": {"left": 16, "right": 16, "top": 48, "bottom": 48},
            "dataset": {"source": bar_df},
            "xAxis": {
                "type": "category",
                "name": "Mental condition",
                "nameLocation": "middle",
                "nameGap": 32,
                "axisLabel": {"interval": 0},
                **AXIS_STYLE,
            },
            "yAxis": {
                "type": "value",
                "name": "Frequency (% with score ≥ 7)",
                "min": 0,
                "max": y_max,
                "axisLabel": {"formatter": "{value}%"},
                **AXIS_STYLE,
            },
            "series": bar_series,
        },
        height=CHART_HEIGHT,
        key="condition_frequency",
        alt=(
            f"{top['Condition']} scores high most often for {age.lower()}: "
            f"{top['High score (%)']}% of respondents rate it 7 or higher"
        ),
    )

with right, st.container(border=True):
    st.subheader("Favourite genres", anchor=False)
    st.caption("Tile size = number of respondents who named the genre as their favourite.")
    leader = genres.iloc[0]
    st.echarts_chart(
        {
            "tooltip": ITEM_TOOLTIP,
            "series": [
                {
                    "type": "treemap",
                    "name": "Favourite genre",
                    "roam": False,
                    "nodeClick": False,
                    "breadcrumb": {"show": False},
                    "left": 0,
                    "right": 0,
                    "top": 0,
                    "bottom": 0,
                    "itemStyle": {"borderColor": "#000000", "borderWidth": 2, "gapWidth": 2},
                    "emphasis": {"itemStyle": {"borderColor": "#FFFFFF"}},
                    "label": {
                        "show": True,
                        "formatter": "{b}\n{c}",
                        "color": "#FFFFFF",
                        "fontWeight": "bold",
                    },
                    "data": treemap_data,
                }
            ],
        },
        height=CHART_HEIGHT,
        key="genre_treemap",
        alt=(
            f"{leader['Fav genre']} is the most common favourite genre for "
            f"{age.lower()}, with {leader['Share (%)']}% of respondents"
        ),
    )

st.caption(
    "Self-reported survey data from a non-representative online sample. "
    "Charts show correlations, not cause and effect."
)
