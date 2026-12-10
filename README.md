# Music & Mental Health – Interactive Dashboard

**Course:** EM-DataVIS-FIV ILV
**Group:** Group 6

**Members:**

| Name | Student ID |
|---|---|
| Abigail Fabian Havor | cc251080 |
| Hleb Volodin | cc252001 |
| Elena Steidel | cc251073 |
| Anja Marro | cc251009 |

**Dataset:** Music & Mental Health EDA – [Kaggle: MxMH survey results](https://www.kaggle.com/datasets/catherinerasgaitis/mxmh-survey-results/data)

**Target group:** People aged 18–25 (late high school and university students)

---

## Description

An interactive two-page Streamlit dashboard that explores how music listening habits relate to self-reported mental health: anxiety, depression, insomnia and OCD. It uses the Music & Mental Health Survey (736 respondents, collected August–November 2022). Each respondent rated each condition from 0 (none) to 10 (severe).

- **Overview page:** the average score per condition (bar chart) and the respondents' favourite genres (treemap).
- **Deep dive page:** average scores by age group, mean scores per favourite genre (heatmap), the role of tempo (fans of music under 140 BPM vs 140 BPM or faster), and whether people say music helps their mental health, per genre. Clicking a genre in the heatmap highlights the same genre in the "Does music help?" chart.
- **Filters (sidebar, apply to every chart on both pages):** age groups (10–17, 18–24, 25–34, 35–49, 50+) and listening habits: listens to foreign-language music, composes music, plays an instrument, explores new artists and genres. A toast warns when fewer than 30 respondents match.
- **Tooltips:** hovering over any bar, tile, cell or point shows the numbers behind it.
- **Design:** a flat vector illustration style: a dark green background with a subtle grain, a muted retro palette (pink, mint, yellow) and every text colour checked for at least 4.5:1 contrast.

> The data is self-reported and comes from a non-representative online survey. The charts show correlations, not cause and effect, and nothing here is medical advice.

## What do the users want to do with the data, and what insight do they want to gain?

1. **Understand how music relates to their own mental health.** Compare symptom scores across genres, tempos and listening habits.
2. **Find themselves in the data.** Filter by their own age group and habits and see that people like them are represented.
3. **Share findings and raise awareness.** Pick out simple key facts, for example that 74% of respondents say music improves their mental health.
4. **Reflect on and adjust their own listening habits.** See how genre, tempo and habits line up with symptom levels.

## Pre-requirements

- **Python 3.14** or newer
- **[uv](https://docs.astral.sh/uv/)**, the package and environment manager this project uses (`pyproject.toml` and `uv.lock`)
- **The survey file** at `dataSets/mxmh_survey_results.xlsx`. It is included in the repository; a fresh copy can be downloaded from the Kaggle link above.
- **A modern web browser** to view the dashboard

## Requirements

The Python dependencies are declared in `pyproject.toml` and pinned in `uv.lock`:

| Package | Version | Purpose |
|---|---|---|
| `streamlit` | ≥ 1.68.0 | Web app framework, navigation, widgets and ECharts charts |
| `pandas` | 3.1.2 (via Streamlit) | Loading, cleaning and aggregating the survey data |
| `openpyxl` | ≥ 3.1.5 | Reading the `.xlsx` dataset |
| `pandas-stubs` | ~= 3.1.2 | Type hints for pandas (development only) |

Install everything and start the app:

```bash
uv sync
uv run python -m streamlit run streamlit_app.py
```

The dashboard opens at <http://localhost:8501>.

## Tech stack

- **Python 3.14**: application language
- **Streamlit 1.68**: multipage app (`st.navigation`), sidebar filters, metrics and layout
- **Apache ECharts** (bundled with Streamlit, via `st.echarts_chart`): all charts, tooltips and the heatmap-to-bar-chart click selection
- **pandas**: data cleaning (valid BPM range 40–220, age groups) and aggregation
- **openpyxl**: Excel file reading
- **uv**: dependency and virtual environment management
- **Streamlit theming** (`.streamlit/config.toml`): colours, fonts (DM Sans) and layout, with a little CSS for the grain texture, the toast colour and the sidebar toggle

## Project structure

```
MHE_EM-DataVIS-FIV/
├── streamlit_app.py          # Entry point: page navigation, sidebar filters, header, small-group toast
├── app_pages/
│   ├── overview.py           # Page 1: key numbers, average score per condition, genre treemap
│   └── deep_dive.py          # Page 2: age groups, tempo, genre heatmap, "Does music help?"
├── utils/
│   ├── data.py               # Loading the survey, derived columns and all aggregations
│   ├── filters.py            # Age group and listening-habit filters shared by every page
│   └── charts.py             # Colour palette, axis/legend styles and the tooltip helper
├── assets/
│   └── hero.svg              # Flat vector illustration in the header
├── dataSets/
│   └── mxmh_survey_results.xlsx  # Survey data (Kaggle MxMH)
├── .streamlit/
│   └── config.toml           # Theme (colours, fonts) and toolbar settings
├── pyproject.toml            # Project metadata and dependencies
└── uv.lock                   # Pinned dependency versions
```
