"""Loading and aggregating the Music & Mental Health survey (MxMH)."""

from pathlib import Path

import pandas as pd
import streamlit as st

DATA_PATH = Path(__file__).resolve().parent.parent / "dataSets" / "mxmh_survey_results.xlsx"

CONDITIONS = ["Anxiety", "Depression", "Insomnia", "OCD"]
AGE_GROUPS = ["10–17", "18–24", "25–34", "35–49", "50+"]
HIGH_SCORE = 7  # "High symptom" threshold chosen by the team (score >= 7 of 10)
BPM_SPLIT = 140
SMALL_GENRES = ["Gospel", "Latin"]  # Too few fans for reliable averages
EFFECTS = ["Improve", "No effect", "Worsen"]


@st.cache_data(show_spinner="Summoning the survey data…")
def load_survey() -> pd.DataFrame:
    df = pd.read_excel(DATA_PATH)
    df["Age group"] = pd.cut(
        df["Age"], bins=[9, 17, 24, 34, 49, 200], labels=AGE_GROUPS
    ).astype("string")
    # Only plausible tempos (40–220 BPM) are used; the rest become missing.
    df["BPM clean"] = df["BPM"].where(df["BPM"].between(40, 220))
    return df.drop(columns=["Permissions"])


def condition_frequency(df: pd.DataFrame) -> pd.DataFrame:
    """One row per condition: share and count of respondents with a high score."""
    rows = []
    for condition in CONDITIONS:
        scores = df[condition].dropna()
        high = int((scores >= HIGH_SCORE).sum())
        rows.append(
            {
                "Condition": condition,
                "High score (%)": round(100 * high / len(scores), 1) if len(scores) else 0.0,
                "Respondents with high score": high,
                "Average score": round(scores.mean(), 2) if len(scores) else 0.0,
                "Median score": scores.median() if len(scores) else 0.0,
                "Answered": len(scores),
            }
        )
    return pd.DataFrame(rows)


def genre_summary(df: pd.DataFrame) -> pd.DataFrame:
    """One row per favourite genre with its size and the fans' profile."""
    grouped = df.groupby("Fav genre")
    summary = pd.DataFrame(
        {
            "Respondents": grouped.size(),
            "Median age": grouped["Age"].median(),
            "Hours per day": grouped["Hours per day"].mean().round(1),
            "Music improves (%)": grouped["Music effects"].apply(
                lambda s: round(100 * (s == "Improve").sum() / max(s.notna().sum(), 1), 1)
            ),
        }
    )
    for condition in CONDITIONS:
        summary[condition] = grouped[condition].mean().round(1)
    summary["Share (%)"] = (100 * summary["Respondents"] / summary["Respondents"].sum()).round(1)
    return summary.sort_values("Respondents", ascending=False).reset_index()


def age_condition_share(df: pd.DataFrame) -> pd.DataFrame:
    """Wide table: per age group, average score, % and count with a high score per condition."""
    rows = []
    for group in AGE_GROUPS:
        subset = df[df["Age group"] == group]
        if subset.empty:
            continue
        row: dict[str, object] = {"Age group": group, "Group size": len(subset)}
        for condition in CONDITIONS:
            high = int((subset[condition] >= HIGH_SCORE).sum())
            row[f"{condition} (%)"] = round(100 * high / len(subset), 1) if len(subset) else 0.0
            row[f"{condition} (n)"] = high
            row[f"{condition} average"] = round(subset[condition].mean(), 2)
        rows.append(row)
    return pd.DataFrame(rows)


def genre_condition_scores(df: pd.DataFrame) -> pd.DataFrame:
    """Long table for the heatmap: mean score per favourite genre and condition."""
    subset = df[~df["Fav genre"].isin(SMALL_GENRES)]
    rows = []
    for genre, fans in subset.groupby("Fav genre"):
        for condition in CONDITIONS:
            rows.append(
                {
                    "Condition": condition,
                    "Genre": genre,
                    "Mean score": round(fans[condition].mean(), 1),
                    "Respondents": len(fans),
                    "High score (%)": round(100 * (fans[condition] >= HIGH_SCORE).mean(), 1),
                    # Fans of this genre with this condition (score >= 7, the high-symptom threshold)
                    "Fans with condition": int((fans[condition] >= HIGH_SCORE).sum()),
                }
            )
    return pd.DataFrame(rows)


def tempo_scores(df: pd.DataFrame) -> pd.DataFrame:
    """Average score per condition for slower vs faster favourite music (lollipop)."""
    subset = df.dropna(subset=["BPM clean"])
    slower = subset["BPM clean"] < BPM_SPLIT
    rows = []
    for condition in CONDITIONS:
        for label, mask in ((f"< {BPM_SPLIT} BPM", slower), (f"≥ {BPM_SPLIT} BPM", ~slower)):
            if not mask.any():
                continue
            score = round(subset.loc[mask, condition].mean(), 2)
            rows.append(
                {
                    "Row": f"{condition} ({label.removesuffix(' BPM')})",
                    "Condition": condition,
                    "Tempo": label,
                    "Average score": score,
                    "Respondents": int(mask.sum()),
                    "Slower": score if label.startswith("<") else None,
                    "Faster": score if label.startswith("≥") else None,
                }
            )
    return pd.DataFrame(rows)


def music_effects_by_genre(df: pd.DataFrame) -> pd.DataFrame:
    """Share of Improve / No effect / Worsen answers per favourite genre."""
    subset = df[~df["Fav genre"].isin(SMALL_GENRES)].dropna(subset=["Music effects"])
    counts = pd.crosstab(subset["Fav genre"], subset["Music effects"]).reindex(
        columns=EFFECTS, fill_value=0
    )
    total = counts.sum(axis=1)
    table = pd.DataFrame({"Genre": counts.index})
    for effect in EFFECTS:
        table[f"{effect} (%)"] = (100 * counts[effect] / total).round(1).to_numpy()
    for effect in EFFECTS:
        table[f"{effect} (n)"] = counts[effect].to_numpy()
    table["Answered"] = total.to_numpy()
    return table.sort_values("Improve (%)").reset_index(drop=True)
