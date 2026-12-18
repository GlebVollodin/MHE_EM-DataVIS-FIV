import streamlit as st

from utils.charts import (
    BG,
    CONDITION_COLORS,
    CREAM,
    DIMMED_OPACITY,
    ITEM_TOOLTIP,
    LEGEND,
    MINT,
    PINK,
    PINK_SHADES,
    YELLOW,
    axis,
    tooltip,
)
from utils.data import (
    BPM_SPLIT,
    CONDITIONS,
    EFFECTS,
    age_condition_share,
    genre_condition_scores,
    music_effects_by_genre,
    tempo_scores,
)
from utils.filters import filtered_survey

TOP_ROW_HEIGHT = 420
GENRE_ROW_HEIGHT = 560
LIGHT_BLOOD = "#E05A5A"  # Light blood red for "Worsen" (4:1 against the dark green)
EFFECT_COLORS = {"Improve": MINT, "No effect": YELLOW, "Worsen": LIGHT_BLOOD}
# Full 0–10 scale in equal bands (filtered groups can average up to 10); top band first.
HEAT_PIECES = [
    {"gte": 8, "lte": 10, "label": "8–10", "color": PINK_SHADES[4]},
    {"gte": 6, "lt": 8, "label": "6–8", "color": PINK_SHADES[3]},
    {"gte": 4, "lt": 6, "label": "4–6", "color": PINK_SHADES[2]},
    {"gte": 2, "lt": 4, "label": "2–4", "color": PINK_SHADES[1]},
    {"gte": 0, "lt": 2, "label": "0–2", "color": PINK_SHADES[0]},
]

df = filtered_survey()

st.caption(
    "Self-reported symptoms across age groups and genres, the role of tempo, and "
    "whether music helps. Hover over any mark for the numbers behind it."
)

ages = age_condition_share(df)
tempo = tempo_scores(df)
heat = genre_condition_scores(df)
effects = music_effects_by_genre(df)

left, right = st.columns(2)

with left, st.container(border=True, height="stretch"):
    st.subheader("Average scores by age group", anchor=False)
    st.caption("Average self-rated score per condition (0 = none, 10 = severe).")
    peak_group, peak_condition, peak_score = max(
        (
            (row["Age group"], c, row[f"{c} average"])
            for row in ages.to_dict("records")
            for c in CONDITIONS
        ),
        key=lambda item: item[2],
    )
    st.space("stretch")  # Push the chart down so charts in a row line up
    st.echarts_chart(
        {
            "tooltip": ITEM_TOOLTIP,
            "legend": LEGEND,
            "grid": {"left": 16, "right": 16, "top": 48, "bottom": 48},
            "dataset": {"source": ages},
            "xAxis": axis(
                "category",
                label={"interval": 0},
                name="Age group",
                nameLocation="middle",
                nameGap=32,
            ),
            "yAxis": axis("value", min=0, max=10, interval=1),
            "series": [
                {
                    "type": "bar",
                    "name": condition,
                    "encode": {"x": "Age group", "y": f"{condition} average"},
                    "itemStyle": {"color": CONDITION_COLORS[condition]},
                    "tooltip": tooltip(
                        ages,
                        ["Age group"],
                        [
                            ("Average score", f"{condition} average", " / 10"),
                            ("Respondents with high score", f"{condition} (n)", ""),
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
            f"{peak_condition} has the highest average score, {peak_score} of 10, "
            f"in the {peak_group} age group"
        ),
    )

with right, st.container(border=True, height="stretch"):
    st.subheader("Does tempo matter?", anchor=False)
    st.caption("Average score for fans of slower vs faster favourite music.")
    # Markdown, not a caption: captions are faded, which dims the colored text.

    if tempo.empty:
        st.info("No respondents with a valid tempo match these filters.")
    else:
        score_index = list(tempo.columns).index("Average score")
        tempo_series = []
        for name, column, color in (
            (f"< {BPM_SPLIT} BPM", "Slower", MINT),
            (f"≥ {BPM_SPLIT} BPM", "Faster", PINK),
        ):
            encode = {"y": "Row", "x": column}
            tempo_series += [
                {
                    "type": "bar",
                    "name": name,
                    "encode": encode,
                    "barWidth": 4,
                    "barGap": "-100%",
                    "itemStyle": {"color": color, "borderRadius": 0},
                    "tooltip": {"show": False},
                    "silent": True,
                },
                {
                    "type": "scatter",
                    "name": name,
                    "encode": encode,
                    "symbolSize": 18,
                    "itemStyle": {"color": color},
                    "label": {
                        "show": True,
                        "position": "right",
                        "color": CREAM,
                        "formatter": f"{{@[{score_index}]}}",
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
        faster = tempo.dropna(subset=["Faster"]).set_index("Condition")["Average score"]
        slower = tempo.dropna(subset=["Slower"]).set_index("Condition")["Average score"]
        shared = faster.index.intersection(slower.index)
        faster_higher = len(shared) > 0 and bool((faster[shared] > slower[shared]).all())
        st.space("stretch")  # Push the chart down so charts in a row line up
        st.echarts_chart(
            {
                "tooltip": ITEM_TOOLTIP,
                "legend": {**LEGEND, "data": [f"< {BPM_SPLIT} BPM", f"≥ {BPM_SPLIT} BPM"]},
                "grid": {"left": 16, "right": 40, "top": 40, "bottom": 48},
                "dataset": {"source": tempo},
                "xAxis": axis(
                    "value",
                    min=0,
                    max=10,
                    interval=1,
                    name="Average score (0–10)",
                    nameLocation="middle",
                    nameGap=32,
                ),
                "yAxis": axis(
                    "category", label={"interval": 0}, data=tempo["Row"].tolist()[::-1]
                ),
                "series": tempo_series,
            },
            height=TOP_ROW_HEIGHT,
            key="tempo_lollipop",
            alt=(
                f"Fans of music at {BPM_SPLIT} BPM or faster report "
                + (
                    "slightly higher scores for every condition"
                    if faster_higher
                    else "mixed differences in scores"
                )
            ),
        )

left, right = st.columns(2)

selected_genre = None
with left, st.container(border=True, height="stretch"):
    st.subheader("Symptoms by favourite genre", anchor=False)
    st.caption(
        "Mean score (0–10) per genre and condition. "
        "that genre in “Does music help?”. Gospel and Latin are left out (too few fans)."
    )
    st.info("Click a row to highlight genre on 'Does music help?'")
    if heat.empty:
        st.info("No fans of the charted genres match these filters.")
    else:
        genre_order = heat.groupby("Genre")["Respondents"].first().sort_values().index.tolist()
        mean_index = list(heat.columns).index("Mean score")
        hottest = heat.iloc[int(heat["Mean score"].argmax())]
        st.space("stretch")  # Push the chart down so charts in a row line up
        heat_event = st.echarts_chart(
            {
                "tooltip": ITEM_TOOLTIP,
                # Room on the right for the vertical heat bar.
                "grid": {"left": 16, "right": 80, "top": 16, "bottom": 16},
                "dataset": {"source": heat},
                "xAxis": axis(
                    "category", label={"interval": 0, "rotate": 30}, data=CONDITIONS
                ),
                "yAxis": axis("category", label={"interval": 0}, data=genre_order),
                "visualMap": {
                    "type": "piecewise",
                    "dimension": mean_index,
                    "pieces": HEAT_PIECES,
                    # Vertical, beside the chart: never cut off, labels line up.
                    "orient": "vertical",
                    "right": 0,
                    "top": "middle",
                    "align": "left",
                    "itemWidth": 18,
                    "itemHeight": 14,
                    "itemGap": 6,
                    "itemSymbol": "rect",
                    "textStyle": {"color": CREAM},
                },
                "series": [
                    {
                        "type": "heatmap",
                        "name": "Mean score",
                        # ECharts selects by item name: naming cells by genre makes a
                        # click select that genre's whole row.
                        "encode": {"x": "Condition", "y": "Genre", "itemName": "Genre"},
                        "selectedMode": "single",
                        # Cell numbers stay hidden; hovering a cell reveals its mean.
                        "label": {
                            "show": False,
                            "color": BG,
                            "fontWeight": "bold",
                            "formatter": f"{{@[{mean_index}]}}",
                        },
                        "itemStyle": {"borderColor": BG, "borderWidth": 3, "borderRadius": 4},
                        "emphasis": {"itemStyle": {"borderColor": CREAM}, "label": {"show": True}},
                        "select": {
                            "itemStyle": {"color": BG, "borderColor": YELLOW, "borderWidth": 3},
                            "label": {"color": CREAM},
                        },
                        "tooltip": tooltip(
                            heat,
                            ["Genre", "Condition"],
                            [
                                ("Mean score", "Mean score", " / 10"),
                                ("Fans with this condition (≥ 7)", "Fans with condition", " people"),
                            ],
                        ),
                    }
                ],
            },
            height=GENRE_ROW_HEIGHT,
            key="genre_heatmap",
            on_select="rerun",
            alt=(
                f"Highest mean score: {hottest['Condition']} among "
                f"{hottest['Genre']} fans ({hottest['Mean score']} of 10)"
            ),
        )
        for group in heat_event.selection.selected:
            if group["data_indices"]:
                selected_genre = str(heat.iloc[group["data_indices"][0]]["Genre"])

with right, st.container(border=True, height="stretch"):
    st.subheader("Does music help?", anchor=False)
    st.caption(
        "How respondents say music affects their mental health, per favourite genre. "
        "Sorted by the share answering Improve."
    )
    if selected_genre:
        st.markdown(f"Highlighted: :yellow[**{selected_genre}**]")
    if effects.empty:
        st.info("No answers about music effects match these filters.")
    else:
        # Split each answer into a highlighted and a dimmed series, so the genre
        # picked in the heatmap stays bright while the others fade.
        is_highlighted = (
            effects["Genre"] == selected_genre
            if selected_genre in set(effects["Genre"])
            else effects["Genre"].notna()
        )
        for effect in EFFECTS:
            effects[f"{effect} highlighted"] = effects[f"{effect} (%)"].where(is_highlighted)
            effects[f"{effect} dimmed"] = effects[f"{effect} (%)"].where(~is_highlighted)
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
        least_helped = effects.iloc[0]
        st.space("stretch")  # Push the chart down so charts in a row line up
        st.echarts_chart(
            {
                "tooltip": ITEM_TOOLTIP,
                "legend": {**LEGEND, "data": EFFECTS},
                "grid": {"left": 16, "right": 24, "top": 40, "bottom": 40},
                "dataset": {"source": effects},
                "xAxis": axis("value", min=0, max=100, label={"formatter": "{value}%"}),
                "yAxis": axis(
                    "category",
                    label={"interval": 0},
                    data=[
                        {"value": g, "textStyle": {"color": YELLOW, "fontWeight": "bold"}}
                        if g == selected_genre
                        else g
                        for g in effects["Genre"]
                    ],
                ),
                "series": [
                    {
                        "type": "bar",
                        "name": effect,
                        "stack": "total",
                        "encode": {"y": "Genre", "x": f"{effect} {variant}"},
                        "itemStyle": {
                            "color": EFFECT_COLORS[effect],
                            "opacity": 1 if variant == "highlighted" else DIMMED_OPACITY,
                        },
                        "label": {
                            "show": effect == "Improve",
                            "color": BG if variant == "highlighted" else CREAM,
                            "fontWeight": "bold",
                            "formatter": f"{{@[{improve_index}]}}%",
                        },
                        "tooltip": effect_tooltip,
                    }
                    for effect in EFFECTS
                    for variant in ("highlighted", "dimmed")
                ],
            },
            height=GENRE_ROW_HEIGHT,
            key="music_effects",
            alt=(
                "Most fans of every genre say music improves their mental health; "
                f"{least_helped['Genre']} has the lowest share ({least_helped['Improve (%)']}%)"
                + (f". {selected_genre} is highlighted" if selected_genre else "")
            ),
        )

st.caption(
    "Self-reported survey data from a non-representative online sample. "
    "Charts show correlations, not cause and effect."
)
