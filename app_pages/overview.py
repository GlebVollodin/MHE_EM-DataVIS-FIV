from html import escape

import pandas as pd
import streamlit as st

from utils.charts import BG, CREAM, ITEM_TOOLTIP, LEGEND, MINT, PINK, axis, tooltip
from utils.data import condition_frequency, genre_summary, load_survey
from utils.filters import active_filters, filtered_survey

CHART_HEIGHT = 440
EVERYONE = "All respondents"
SELECTION = "Selection"

df = load_survey()
subset = filtered_survey()
is_filtered = bool(active_filters())

st.caption(
    "Average self-reported scores and favourite genres of the respondents "
    "matching the sidebar filters. Hover over any bar or tile for details."
)

freq = condition_frequency(subset)
top = freq.iloc[int(freq["Average score"].argmax())]
answered = subset["Music effects"].notna().sum()
helps = (subset["Music effects"] == "Improve").sum() / answered if answered else 0.0

# Equal-width columns and stretched heights keep the KPI cards aligned.
respondents_col, top_col, helps_col, hours_col = st.columns(4)
respondents_col.metric("Respondents", f"{len(subset):,}", border=True, height="stretch")
top_col.metric(
    "Highest average score",
    str(top["Condition"]),
    border=True,
    height="stretch",
    help=f"{top['Condition']} averages {top['Average score']} out of 10 in this group.",
)
helps_col.metric(
    "Say music helps",
    f"{helps:.0%}",
    border=True,
    height="stretch",
    help="Share of respondents who say music improves their mental health.",
)
hours_col.metric(
    "Median listening time",
    f"{subset['Hours per day'].median():.1f} h/day",
    border=True,
    height="stretch",
)


def with_prefix(frame: pd.DataFrame, prefix: str) -> pd.DataFrame:
    return frame.rename(columns={c: f"{prefix}: {c}" for c in frame.columns if c != "Condition"})


# Bar chart: the filtered selection in pink, all respondents in mint for comparison.
if is_filtered:
    groups = [EVERYONE, SELECTION]
    bar_df = with_prefix(condition_frequency(df), EVERYONE).merge(
        with_prefix(freq, SELECTION), on="Condition"
    )
else:
    groups = [EVERYONE]
    bar_df = with_prefix(freq, EVERYONE)
highlight = groups[-1]

column_index = {name: i for i, name in enumerate(bar_df.columns)}
bar_series = [
    {
        "type": "bar",
        "name": group,
        "encode": {"x": "Condition", "y": f"{group}: Average score"},
        "itemStyle": {"color": PINK if group == highlight else MINT},
        "barMaxWidth": 56,
        "label": {
            "show": group == highlight,
            "position": "top",
            "color": CREAM,
            "fontWeight": "bold",
            "formatter": f"{{@[{column_index[f'{group}: Average score']}]}}",
        },
        "tooltip": tooltip(
            bar_df,
            ["Condition"],
            [
                ("Average score", f"{group}: Average score", " / 10"),
                ("Median score", f"{group}: Median score", " / 10"),
                ("High score (≥ 7)", f"{group}: High score (%)", "%"),
                ("Answered", f"{group}: Answered", " people"),
            ],
            heading_suffix=f" — {group}",
        ),
    }
    for group in groups
]

# Treemap: one flat color; tile size carries the information.
genres = genre_summary(subset)
scope = "selection" if is_filtered else "all respondents"
treemap_data = []
for genre in genres.to_dict("records"):
    details = "<br/>".join(
        [
            f"<b>{escape(genre['Fav genre'])}</b>",
            f"Fans: <b>{genre['Respondents']}</b> ({genre['Share (%)']}% of {scope})",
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
            "itemStyle": {"color": MINT},
            "tooltip": {"formatter": details},
        }
    )

left, right = st.columns(2)

with left, st.container(border=True, height="stretch"):
    st.subheader("How hard conditions hit", anchor=False)
    st.caption("Average self-rated score per condition (0 = none, 10 = severe).")
    st.space("stretch")  # Push the chart down so charts in a row line up
    st.echarts_chart(
        {
            "tooltip": ITEM_TOOLTIP,
            "legend": {**LEGEND, "show": is_filtered},
            "grid": {"left": 16, "right": 16, "top": 48, "bottom": 48},
            "dataset": {"source": bar_df},
            "xAxis": axis(
                "category",
                label={"interval": 0},
                name="Mental condition",
                nameLocation="middle",
                nameGap=32,
            ),
            "yAxis": axis("value", name="Average score (0–10)", min=0, max=10, interval=1),
            "series": bar_series,
        },
        height=CHART_HEIGHT,
        key="condition_averages",
        alt=(
            f"{top['Condition']} has the highest average score in this group: "
            f"{top['Average score']} out of 10"
        ),
    )

with right, st.container(border=True, height="stretch"):
    st.subheader("Favourite genres", anchor=False)
    st.caption("Tile size = number of respondents who named the genre as their favourite.")
    leader = genres.iloc[0]
    st.space("stretch")  # Push the chart down so charts in a row line up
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
                    "itemStyle": {
                        "color": MINT,
                        "borderColor": BG,
                        "borderWidth": 3,
                        "gapWidth": 3,
                        "borderRadius": 6,
                    },
                    "emphasis": {"itemStyle": {"borderColor": CREAM}},
                    "label": {
                        "show": True,
                        "formatter": "{b}\n{c}",
                        "color": BG,
                        "fontWeight": "bold",
                    },
                    "data": treemap_data,
                }
            ],
        },
        height=CHART_HEIGHT,
        key="genre_treemap",
        alt=(
            f"{leader['Fav genre']} is the most common favourite genre in this "
            f"group, with {leader['Share (%)']}% of respondents"
        ),
    )

st.caption(
    "Self-reported survey data from a non-representative online sample. "
    "Charts show correlations, not cause and effect."
)
