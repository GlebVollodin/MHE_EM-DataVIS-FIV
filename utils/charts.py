"""Shared flat retro palette and ECharts helpers (axes, legends, tooltips)."""

from html import escape

import pandas as pd

# Palette (all text pairs checked for >= 4.5:1 contrast)
BG = "#10261D"  # Dark green page background; also the "ink" for labels on fills
CREAM = "#F6F0E1"
PINK = "#F2A7C3"
PINK_DEEP = "#E883A9"
MINT = "#8FE3C0"
MINT_LIGHT = "#D4F3E4"
YELLOW = "#F7D774"
SURFACE = "#1A3A2C"  # Card background (theme secondaryBackgroundColor); cream on it is 11:1
GRID = "#3F6B57"
GRID_FAINT = "#244736"
DIMMED_OPACITY = 0.3
# Light to deep pink: one hue for heat; dark ink labels stay >= 5:1 on every shade.
PINK_SHADES = ["#FDE7F0", "#F9CFE0", "#F4B0CB", "#EE8EB4", "#E36D9C"]

CONDITION_COLORS = {
    "Anxiety": PINK,
    "Depression": MINT,
    "Insomnia": YELLOW,
    "OCD": CREAM,
}

TOOLTIP_STYLE = {
    "backgroundColor": "#173528",
    "borderColor": MINT,
    "borderWidth": 2,
    "padding": [8, 12],
    "textStyle": {"color": CREAM},
    "extraCssText": "box-shadow: none; border-radius: 8px;",
}
ITEM_TOOLTIP = {**TOOLTIP_STYLE, "trigger": "item"}

LEGEND = {
    "top": 0,
    "icon": "rect",
    "itemWidth": 14,
    "itemHeight": 14,
    "textStyle": {"color": CREAM},
}


def axis(kind: str, *, label: dict | None = None, **options) -> dict:
    """A flat axis: thin muted green lines and cream labels."""
    return {
        "type": kind,
        "axisLine": {"lineStyle": {"color": GRID}},
        "axisTick": {"show": False},
        "splitLine": {"lineStyle": {"color": GRID_FAINT}},
        "axisLabel": {"color": CREAM, **(label or {})},
        "nameTextStyle": {"color": CREAM},
        **options,
    }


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
