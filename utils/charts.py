"""Shared colors and tooltip helpers for the ECharts charts."""

from html import escape

import pandas as pd

RED = "#E10600"
BLOOD = "#9E0B0B"
DRIED_BLOOD = "#5C0000"
GREY = "#8C8C8C"
LIGHT_GREY = "#D4D4D4"
DARK_GREY = "#4D4D4D"
ASH = "#2B2B2B"

CONDITION_COLORS = {
    "Anxiety": RED,
    "Depression": BLOOD,
    "Insomnia": LIGHT_GREY,
    "OCD": GREY,
}

TOOLTIP_STYLE = {
    "backgroundColor": "rgba(8, 8, 8, 0.96)",
    "borderColor": RED,
    "borderWidth": 1,
    "textStyle": {"color": "#FFFFFF"},
    "extraCssText": "box-shadow: 0 0 12px rgba(225, 6, 0, 0.45);",
}

AXIS_STYLE = {
    "axisLine": {"lineStyle": {"color": DARK_GREY}},
    "splitLine": {"lineStyle": {"color": ASH}},
}


ITEM_TOOLTIP = {**TOOLTIP_STYLE, "trigger": "item"}


def tooltip(
    df: pd.DataFrame,
    title: list[str],
    lines: list[tuple[str, str, str]],
    heading_suffix: str = "",
) -> dict:
    """Series tooltip that shows extra dataframe columns for the hovered row.

    `title` lists columns joined in a bold heading (plus optional fixed
    `heading_suffix` text); each line is (label, column, suffix). Columns are
    referenced by index ({@[i]}) so names with spaces are safe.
    """
    index = {name: i for i, name in enumerate(df.columns)}
    heading = " · ".join(f"{{@[{index[column]}]}}" for column in title)
    body = [f"<b>{heading}{escape(heading_suffix)}</b>"]
    body += [
        f"{label}: <b>{{@[{index[column]}]}}{suffix}</b>" for label, column, suffix in lines
    ]
    return {**TOOLTIP_STYLE, "formatter": "<br/>".join(body)}
