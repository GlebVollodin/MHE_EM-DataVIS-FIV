import streamlit as st

from utils.charts import (
    AXIS_STYLE,
    CONDITION_COLORS,
    GREY,
    ITEM_TOOLTIP,
    LIGHT_GREY,
    RED,
    tooltip,
)
from utils.data import (
    BPM_SPLIT,
    CONDITIONS,
    EFFECTS,
    age_condition_share,
    genre_condition_scores,
    load_survey,
    music_effects_by_genre,
    tempo_scores,
)

TOP_ROW_HEIGHT = 420
GENRE_ROW_HEIGHT = 560
LEGEND = {"top": 0, "textStyle": {"color": "#FFFFFF"}}

df = load_survey()

st.caption(
    "Symptoms across age groups and genres, the role of tempo, and whether "
    "music helps. Hover over any mark for the numbers behind it."
)

ages = age_condition_share(df)
tempo = tempo_scores(df)
heat = genre_condition_scores(df)
effects = music_effects_by_genre(df)

# Takeaways for the accessible chart names.
peak = max(
    ((group, c, ages.loc[i, f"{c} (%)"]) for i, group in enumerate(ages["Age group"]) for c in CONDITIONS),
    key=lambda item: item[2],
)
faster_higher = all(
    tempo.loc[(tempo["Condition"] == c) & tempo["Faster"].notna(), "Average score"].item()
    > tempo.loc[(tempo["Condition"] == c) & tempo["Slower"].notna(), "Average score"].item()
    for c in CONDITIONS
)
hottest = heat.iloc[int(heat["Average score"].argmax())]
least_helped = effects.iloc[0]

left, right = st.columns(2)

with left, st.container(border=True):
    st.subheader("High scores by age group", anchor=False)
    st.caption("Share of each age group rating a condition 7 or higher.")
    st.echarts_chart(
        {
            "tooltip": ITEM_TOOLTIP,
            "legend": LEGEND,
            "grid": {"left": 16, "right": 16, "top": 48, "bottom": 48},
            "dataset": {"source": ages},
            "xAxis": {
                "type": "category",
                "name": "Age group",
                "nameLocation": "middle",
                "nameGap": 32,
                "axisLabel": {"interval": 0},
                **AXIS_STYLE,
            },
            "yAxis": {
                "type": "value",
                "min": 0,
                "interval": 10,
                "axisLabel": {"formatter": "{value}%"},
                **AXIS_STYLE,
            },
            "series": [
                {
                    "type": "bar",
                    "name": condition,
                    "encode": {"x": "Age group", "y": f"{condition} (%)"},
                    "itemStyle": {"color": CONDITION_COLORS[condition]},
                    "tooltip": tooltip(
                        ages,
                        ["Age group"],
                        [
                            ("High score (≥ 7)", f"{condition} (%)", "%"),
                            ("Respondents with high score", f"{condition} (n)", ""),
                            ("Average score", f"{condition} average", " / 10"),
                            ("Group size", "Group size", " people"),
                        ],
                        heading_suffix=f" — {condition}",
                    ),
                }
                for condition in CONDITIONS
            ],
        },
        height=TOP_ROW_HEIGHT,
        key="age_conditions",
        alt=(
            f"{peak[1]} peaks in the {peak[0]} age group, where {peak[2]}% "
            "rate it 7 or higher"
        ),
    )

with right, st.container(border=True):
    st.subheader("Does tempo matter?", anchor=False)
    st.caption(
        f"Average score for fans of slower (< {BPM_SPLIT} BPM, grey) vs "
        f"faster (≥ {BPM_SPLIT} BPM, :red[red]) favourite music."
    )
    tempo_columns = {name: i for i, name in enumerate(tempo.columns)}
    tempo_series = []
    for name, column, color in (
        (f"< {BPM_SPLIT} BPM", "Slower", GREY),
        (f"≥ {BPM_SPLIT} BPM", "Faster", RED),
    ):
        encode = {"y": "Row", "x": column}
        tempo_series += [
            {
                "type": "bar",
                "name": name,
                "encode": encode,
                "barWidth": 3,
                "barGap": "-100%",
                "itemStyle": {"color": color, "borderRadius": 0},
                "tooltip": {"show": False},
                "silent": True,
            },
            {
                "type": "scatter",
                "name": name,
                "encode": encode,
                "symbolSize": 16,
                "itemStyle": {"color": color, "borderColor": "#000000", "borderWidth": 1},
                "label": {
                    "show": True,
                    "position": "right",
                    "color": "#FFFFFF",
                    "formatter": f"{{@[{tempo_columns['Average score']}]}}",
                },
                "tooltip": tooltip(
                    tempo,
                    ["Condition"],
                    [
                        ("Favourite music tempo", "Tempo", ""),
                        ("Average score", "Average score", " / 10"),
                        ("Respondents", "Respondents", " people"),
                    ],
                ),
            },
        ]
    st.echarts_chart(
        {
            "tooltip": ITEM_TOOLTIP,
            "legend": {**LEGEND, "data": [f"< {BPM_SPLIT} BPM", f"≥ {BPM_SPLIT} BPM"]},
            "grid": {"left": 16, "right": 40, "top": 40, "bottom": 48},
            "dataset": {"source": tempo},
            "xAxis": {
                "type": "value",
                "min": 0,
                "max": 10,
                "interval": 1,
                "name": "Average score (0–10)",
                "nameLocation": "middle",
                "nameGap": 32,
                **AXIS_STYLE,
            },
            "yAxis": {
                "type": "category",
                "data": tempo["Row"].tolist()[::-1],
                "axisLabel": {"interval": 0},
                **AXIS_STYLE,
            },
            "series": tempo_series,
        },
        height=TOP_ROW_HEIGHT,
        key="tempo_lollipop",
        alt=(
            f"Fans of music at {BPM_SPLIT} BPM or faster report "
            + ("slightly higher scores for every condition" if faster_higher else "mixed differences in scores")
        ),
    )

left, right = st.columns(2)

with left, st.container(border=True):
    st.subheader("Symptoms by favourite genre", anchor=False)
    st.caption(
        "Average score (0–10) per genre and condition. "
        "Gospel and Latin are left out (too few fans)."
    )
    genre_order = (
        heat.groupby("Genre")["Respondents"].first().sort_values().index.tolist()
    )
    heat_columns = {name: i for i, name in enumerate(heat.columns)}
    st.echarts_chart(
        {
            "tooltip": ITEM_TOOLTIP,
            "grid": {"left": 16, "right": 16, "top": 16, "bottom": 96},
            "dataset": {"source": heat},
            "xAxis": {
                "type": "category",
                "data": CONDITIONS,
                "axisLabel": {"interval": 0},
                **AXIS_STYLE,
            },
            "yAxis": {
                "type": "category",
                "data": genre_order,
                "axisLabel": {"interval": 0},
                **AXIS_STYLE,
            },
            "visualMap": {
                "min": 0,
                "max": 10,
                "dimension": heat_columns["Average score"],
                "calculable": True,
                "orient": "horizontal",
                "left": "center",
                "bottom": 0,
                "text": ["10 severe", "0 none"],
                "textStyle": {"color": "#FFFFFF"},
                "inRange": {"color": ["#0D0D0D", "#3A3A3A", "#7A0000", RED]},
            },
            "series": [
                {
                    "type": "heatmap",
                    "name": "Average score",
                    "encode": {"x": "Condition", "y": "Genre"},
                    "label": {
                        "show": True,
                        "color": "#FFFFFF",
                        "formatter": f"{{@[{heat_columns['Average score']}]}}",
                    },
                    "itemStyle": {"borderColor": "#000000", "borderWidth": 2},
                    "emphasis": {"itemStyle": {"borderColor": "#FFFFFF"}},
                    "tooltip": tooltip(
                        heat,
                        ["Genre", "Condition"],
                        [
                            ("Average score", "Average score", " / 10"),
                            ("High score (≥ 7)", "High score (%)", "%"),
                            ("Fans of this genre", "Respondents", " people"),
                        ],
                    ),
                }
            ],
        },
        height=GENRE_ROW_HEIGHT,
        key="genre_heatmap",
        alt=(
            f"Highest average score: {hottest['Condition']} among "
            f"{hottest['Genre']} fans ({hottest['Average score']} of 10)"
        ),
    )

with right, st.container(border=True):
    st.subheader("Does music help?", anchor=False)
    st.caption(
        "How respondents say music affects their mental health, per favourite genre. "
        "Sorted by the share answering Improve."
    )
    effect_colors = {"Improve": RED, "No effect": GREY, "Worsen": LIGHT_GREY}
    effect_tooltip = tooltip(
        effects,
        ["Genre"],
        [
            ("Improve", "Improve (%)", "%"),
            ("No effect", "No effect (%)", "%"),
            ("Worsen", "Worsen (%)", "%"),
            ("Answered", "Answered", " people"),
        ],
    )
    improve_index = list(effects.columns).index("Improve (%)")
    st.echarts_chart(
        {
            "tooltip": ITEM_TOOLTIP,
            "legend": LEGEND,
            "grid": {"left": 16, "right": 24, "top": 40, "bottom": 40},
            "dataset": {"source": effects},
            "xAxis": {
                "type": "value",
                "min": 0,
                "max": 100,
                "axisLabel": {"formatter": "{value}%"},
                **AXIS_STYLE,
            },
            "yAxis": {"type": "category", "axisLabel": {"interval": 0}, **AXIS_STYLE},
            "series": [
                {
                    "type": "bar",
                    "name": effect,
                    "stack": "total",
                    "encode": {"y": "Genre", "x": f"{effect} (%)"},
                    "itemStyle": {"color": effect_colors[effect]},
                    "label": {
                        "show": effect == "Improve",
                        "color": "#FFFFFF",
                        "formatter": f"{{@[{improve_index}]}}%",
                    },
                    "tooltip": effect_tooltip,
                }
                for effect in EFFECTS
            ],
        },
        height=GENRE_ROW_HEIGHT,
        key="music_effects",
        alt=(
            "Most fans of every genre say music improves their mental health; "
            f"{least_helped['Genre']} has the lowest share ({least_helped['Improve (%)']}%)"
        ),
    )

st.caption(
    "Self-reported survey data from a non-representative online sample. "
    "Charts show correlations, not cause and effect."
)
