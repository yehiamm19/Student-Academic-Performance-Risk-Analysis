"""Student Performance Lab, the Streamlit interface for the AIE323 project."""

from html import escape
from pathlib import Path
import re

import altair as alt
import pandas as pd
import streamlit as st

from app_models import (
    DEFAULT_PROFILE,
    INTAKE_FIELDS,
    AppModels,
    Estimate,
    load_app_models,
)
from project_assistant import EXAMPLE_QUESTIONS, ProjectAssistant
from student_preprocessing import RISK_BINS, RISK_LABELS


PROJECT_DIR = Path(__file__).resolve().parent
RISK_COLORS = {
    "High risk": "#a3401d",
    "Near pass threshold": "#7f5d0f",
    "Lower risk": "#0e5346",
}
BASELINE_COLOR = "#8a8275"
SCENARIO_COLOR = "#0e5346"
RISK_BANDS = {
    label: f"{lower + 1}–{upper}"
    for label, lower, upper in zip(RISK_LABELS, RISK_BINS[:-1], RISK_BINS[1:], strict=True)
}
MUTED = "#6b6459"
GRID = "#e4dccb"
PAPER = "#f7f3ea"

PAGE_STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,560;9..144,640&family=IBM+Plex+Mono:wght@400;500&family=Public+Sans:wght@400;500;650&display=swap');

:root {
    --paper: #f7f3ea;
    --panel: #fffdf8;
    --ink: #1b1813;
    --muted: #6b6459;
    --rule: #d8d0c0;
    --rule-strong: #b3a88f;
    --pine: #0e5346;
    --rust: #a3401d;
    --ochre: #7f5d0f;
    --sans: "Public Sans", system-ui, -apple-system, "Segoe UI", sans-serif;
    --serif: "Fraunces", Georgia, "Times New Roman", serif;
    --mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
}
html {color-scheme: light;}
.stApp, [data-testid="stAppViewContainer"] {background: var(--paper); color: var(--ink); font-family: var(--sans);}
[data-testid="stHeader"] {background: transparent;}
[data-testid="stDecoration"] {display: none;}
.block-container {max-width: 80rem; padding: 2.4rem 2.6rem 4rem;}

/* Masthead */
.masthead {border-bottom: 1px solid var(--ink); padding-bottom: 1.1rem; margin-bottom: 1.1rem;}
.masthead-meta {display: flex; justify-content: space-between; gap: 1rem; font-family: var(--mono);
    font-size: .72rem; letter-spacing: .07em; text-transform: uppercase; color: var(--muted);}
.masthead-main {display: flex; justify-content: space-between; align-items: flex-end; gap: 2.5rem; margin-top: 1.5rem;}
.masthead h1 {font-family: var(--serif); font-weight: 560; font-size: clamp(2.4rem, 5vw, 3.9rem);
    line-height: .98; letter-spacing: -.02em; margin: 0 0 .65rem; color: var(--ink);}
.masthead .deck {max-width: 37rem; margin: 0; color: var(--muted); font-size: 1rem; line-height: 1.55;}
.masthead-facts {display: flex; gap: 1.6rem; margin: 0; padding: 0; flex: 0 0 auto;}
.masthead-facts div {border-left: 1px solid var(--rule); padding-left: .85rem;}
.masthead-facts dt {font-family: var(--mono); font-size: .66rem; text-transform: uppercase;
    letter-spacing: .08em; color: var(--muted);}
.masthead-facts dd {margin: .2rem 0 0; font-family: var(--serif); font-size: 1.6rem; line-height: 1;}

/* Grade scale */
.scale {margin: 0 0 1.9rem;}
.scale-track {display: flex; height: 2.1rem; border: 1px solid var(--rule);}
.scale-track span {display: flex; align-items: center; justify-content: center; gap: .4rem;
    font-family: var(--mono); font-size: .68rem; letter-spacing: .02em; color: var(--panel); overflow: hidden; white-space: nowrap;}
.scale-high {flex: 0 0 47.6%; background: var(--rust);}
.scale-near {flex: 0 0 9.6%; background: var(--ochre);}
.scale-low {flex: 1 1 auto; background: var(--pine);}
.scale-caption {display: flex; justify-content: space-between; margin-top: .45rem;
    font-family: var(--mono); font-size: .68rem; color: var(--muted);}

/* Tabs */
[data-testid="stTabs"] {margin-bottom: .4rem;}
.stApp [role="tablist"] {gap: 1.9rem; border-bottom: 1px solid var(--rule);}
.stApp [data-testid="stTab"] {padding: .65rem 0; color: var(--muted);}
.stApp [data-testid="stTab"]:hover {color: var(--ink);}
.stApp [data-testid="stTab"][aria-selected="true"] {color: var(--ink);}
.stApp [data-testid="stTab"] p {font-family: var(--mono); font-size: .78rem;
    text-transform: uppercase; letter-spacing: .07em;}
.stApp [data-testid="stTab"] .react-aria-SelectionIndicator {background: var(--pine); height: 2px;}

/* Type */
h1, h2, h3, h4 {font-family: var(--serif); font-weight: 560; letter-spacing: -.01em; color: var(--ink);}
.stApp [data-testid="stHeading"] h3 {font-family: var(--serif) !important; font-size: 1.35rem;
    border-bottom: 1px solid var(--rule); padding-bottom: .5rem; margin: 0 0 .7rem;}
.stApp [data-testid="stMarkdownContainer"] {font-family: var(--sans);}
.stApp [data-testid="stMarkdownContainer"] p {font-family: var(--sans); line-height: 1.6;}
.stApp [data-testid="stCaptionContainer"] p {font-family: var(--sans) !important; color: var(--muted);
    font-size: .82rem; line-height: 1.5;}
.stApp a {color: var(--pine); text-decoration-thickness: 1px; text-underline-offset: 2px;}

/* Widgets */
.stApp [data-testid="stWidgetLabel"] p {font-family: var(--mono); font-size: .72rem; letter-spacing: .04em;
    text-transform: uppercase; color: var(--muted);}
.stApp [data-testid="stSelectbox"] [role="group"] {background: var(--panel) !important;
    border: 1px solid var(--rule) !important; border-radius: 2px !important; min-height: 2.6rem;}
.stApp [data-testid="stSelectbox"] [role="group"]:hover {border-color: var(--rule-strong) !important;}
.stApp [data-testid="stSelectbox"] [role="group"]:focus-within {border-color: var(--pine) !important;
    box-shadow: 0 0 0 1px var(--pine);}
.stApp [data-testid="stSelectbox"] input[role="combobox"] {font-family: var(--sans) !important; font-size: .9rem;}
.stApp [data-testid="stTextInputRootElement"] {background: var(--panel) !important;
    border: 1px solid var(--rule) !important; border-radius: 2px !important;}
.stApp [data-testid="stTextInputRootElement"]:focus-within {border-color: var(--pine) !important;
    box-shadow: 0 0 0 1px var(--pine);}
.stApp [data-testid="stTextInputField"] {font-family: var(--sans) !important;}

/* Buttons */
.stApp .stButton button {border-radius: 2px !important; background: transparent !important;
    color: var(--ink) !important; border: 1px solid var(--rule-strong) !important; padding: .5rem 1rem;}
.stApp .stButton button:hover {border-color: var(--pine) !important; color: var(--pine) !important;}
.stApp [data-testid="stFormSubmitButton"] button {border-radius: 2px !important;
    background: var(--ink) !important; border: 1px solid var(--ink) !important; color: var(--paper) !important;
    padding: .5rem 1rem;}
.stApp [data-testid="stFormSubmitButton"] button:hover {background: var(--pine) !important;
    border-color: var(--pine) !important;}
.stApp .stButton button:focus-visible, .stApp [data-testid="stFormSubmitButton"] button:focus-visible {
    outline: 2px solid var(--pine); outline-offset: 2px;}
.stApp .stButton button p, .stApp [data-testid="stFormSubmitButton"] button p {
    font-family: var(--mono); font-size: .74rem; line-height: 1.35;}

/* Metrics as a typographic strip */
.stApp [data-testid="stMetric"] {border-top: 1px solid var(--ink); padding-top: .75rem;}
.stApp [data-testid="stMetricLabel"] p {font-family: var(--mono); font-size: .68rem; text-transform: uppercase;
    letter-spacing: .07em; color: var(--muted);}
.stApp [data-testid="stMetricValue"] p {font-family: var(--serif); font-size: 1.9rem; color: var(--ink);}

/* Expander */
.stApp [data-testid="stExpander"] details {border: 1px solid var(--rule); border-radius: 2px; background: transparent;}
.stApp [data-testid="stExpander"] summary {font-family: var(--mono); font-size: .76rem; color: var(--ink);}
.stApp [data-testid="stExpander"] summary:hover {color: var(--pine);}

/* Estimate sheet */
.sheet {background: var(--panel); border-top: 2px solid var(--ink); padding: 1.1rem 1.25rem 1rem;
    margin: .2rem 0 .4rem;}
.estimate {display: flex; justify-content: space-between; align-items: flex-start; gap: 1.5rem;
    padding: .1rem 0 .9rem; border-bottom: 1px solid var(--rule); margin-bottom: .2rem;}
.estimate .grade {font-family: var(--serif); font-size: 4rem; line-height: .9; letter-spacing: -.03em;
    font-variant-numeric: tabular-nums;}
.estimate .den {font-family: var(--mono); font-size: .85rem; color: var(--muted); margin-left: .3rem;}
.estimate .band {text-align: right; padding-top: .35rem;}
.estimate .band-name {display: inline-flex; align-items: center; gap: .45rem; font-weight: 650; font-size: .98rem;}
.estimate .swatch {width: .58rem; height: .58rem; display: inline-block;}
.estimate .band-range {display: block; font-family: var(--mono); font-size: .7rem; color: var(--muted); margin-top: .35rem;}

/* Probability ledger */
.ledger {width: 100%; border-collapse: collapse; margin: .1rem 0 0;}
.ledger th, .ledger td {padding: .58rem 0; border-bottom: 1px solid var(--rule); vertical-align: baseline;}
.ledger thead th {font-family: var(--mono); font-size: .66rem; text-transform: uppercase; letter-spacing: .07em;
    color: var(--muted); font-weight: 500; border-bottom: 1px solid var(--ink);}
.ledger thead th:last-child {text-align: right;}
.ledger tbody th {text-align: left; font-weight: 650; font-size: .94rem;}
.ledger .range {display: block; font-family: var(--mono); font-size: .7rem; font-weight: 400;
    color: var(--muted); margin-top: .15rem;}
.ledger td {text-align: right; width: 42%;}
.ledger tbody tr:last-child th, .ledger tbody tr:last-child td {border-bottom: 0;}
.ledger .pct {font-family: var(--mono); font-size: .82rem; font-variant-numeric: tabular-nums;}
.ledger .bar {display: block; height: 3px; background: #e8e1d3; margin-top: .35rem;}
.ledger .bar i {display: block; height: 100%;}

/* What-if comparison */
.compare {display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); border-top: 1px solid var(--ink);
    border-bottom: 1px solid var(--rule); margin: .2rem 0 .4rem;}
.compare > div {padding: .8rem 1rem .9rem 0;}
.compare > div + div {border-left: 1px solid var(--rule); padding-left: 1rem;}
.compare-label {display: block; font-family: var(--mono); font-size: .66rem; text-transform: uppercase;
    letter-spacing: .07em; color: var(--muted);}
.compare-grade {display: block; font-family: var(--serif); font-size: 2.1rem; line-height: 1.15;
    font-variant-numeric: tabular-nums;}
.compare-band {display: block; font-size: .78rem; color: var(--muted);}

/* Profile strip */
.profile-strip {display: flex; flex-wrap: wrap; gap: .45rem 1.5rem; margin: .1rem 0 1.2rem;
    font-family: var(--mono); font-size: .74rem; color: var(--ink);}
.profile-strip b {font-weight: 500; color: var(--muted); text-transform: uppercase;
    letter-spacing: .06em; margin-right: .3em;}

/* Assistant */
.answer-rule {border-top: 1px solid var(--rule); margin: 1.1rem 0 .9rem;}

/* Footer */
.footer {margin-top: 2.8rem; padding-top: 1rem; border-top: 1px solid var(--rule);
    display: flex; justify-content: space-between; gap: 1rem; flex-wrap: wrap;
    font-size: .78rem; color: var(--muted);}

/* Dark-theme safety: the page is always paper, so widget text stays ink */
html {color-scheme: light !important;}
body {background: var(--paper) !important;}
.stApp input, .stApp textarea, .stApp [role="combobox"] {
    color: var(--ink) !important; -webkit-text-fill-color: var(--ink) !important;
    caret-color: var(--ink);}
.stApp input::placeholder, .stApp textarea::placeholder {
    color: var(--muted) !important; -webkit-text-fill-color: var(--muted) !important; opacity: 1;}
[data-testid="stSelectboxVirtualDropdown"] {
    background: var(--panel) !important; border: 1px solid var(--rule) !important;
    border-radius: 2px !important;}
[data-testid="stSelectboxVirtualDropdown"] [role="option"] {
    color: var(--ink) !important; -webkit-text-fill-color: var(--ink) !important;}
[data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover,
[data-testid="stSelectboxVirtualDropdown"] [role="option"][aria-selected="true"] {
    background: #efe8d9 !important;}

/* Focus and motion */
.stApp :focus-visible {outline: 2px solid var(--pine); outline-offset: 2px;}
@media (prefers-reduced-motion: reduce) {* {animation: none !important; transition: none !important;}}

@media (max-width: 760px) {
    .block-container {padding: 1.2rem 1rem 2.4rem;}
    .masthead-main {flex-direction: column; align-items: flex-start; gap: 1.1rem;}
    .masthead-meta {flex-direction: column; gap: .2rem;}
    .masthead-facts {gap: 1rem;}
    .estimate .grade {font-size: 2.9rem;}
    .compare {grid-template-columns: 1fr;}
    .compare > div + div {border-left: 0; border-top: 1px solid var(--rule); padding-left: 0;}
    .scale-track .word {display: none;}
    [role="tablist"] {gap: 1.1rem;}
}
</style>
"""


@st.cache_resource(show_spinner="Preparing the project models")
def get_models(csv_path: str, modified_at: int) -> AppModels:
    # The modification time makes the cached result depend on the dataset version.
    return load_app_models(csv_path)


@st.cache_resource
def get_assistant() -> ProjectAssistant:
    return ProjectAssistant()


def intake_input(field: str, current, key: str):
    label, options = INTAKE_FIELDS[field]
    return st.selectbox(
        label, options=list(options), index=list(options).index(current),
        format_func=options.__getitem__, key=key,
    )


def masthead(models: AppModels) -> None:
    count = int(models.group_summary["Students"].sum())
    st.html(
        '<header class="masthead">'
        '<div class="masthead-meta"><span>AIE323 · Data Mining · Project 3</span>'
        '<span>UCI Student Performance · Portuguese course</span></div>'
        '<div class="masthead-main"><div><h1>Student Performance Lab</h1>'
        '<p class="deck">Early grade and risk estimates from seven intake fields, and the behavior '
        'groups that sit behind them.</p></div>'
        '<dl class="masthead-facts">'
        f'<div><dt>Records</dt><dd>{count}</dd></div>'
        f'<div><dt>Held out</dt><dd>{models.evaluation.test_records}</dd></div>'
        '<div><dt>Schools</dt><dd>2</dd></div>'
        '</dl></div></header>'
    )


def grade_scale() -> None:
    st.html(
        '<div class="scale" role="img" aria-label="Final grade scale from 0 to 20 split into '
        'high risk, near pass threshold, and lower risk">'
        '<div class="scale-track">'
        '<span class="scale-high">0–9 <span class="word">High risk</span></span>'
        '<span class="scale-near">10–11</span>'
        '<span class="scale-low">12–20 <span class="word">Lower risk</span></span>'
        '</div>'
        '<div class="scale-caption"><span>0 · final grade · 20</span>'
        '<span>Bands follow the pass mark of 10</span></div></div>'
    )


def estimate_sheet(estimate: Estimate) -> None:
    rows = "".join(
        f'<tr><th scope="row">{escape(label)}<span class="range">{RISK_BANDS[label]} / 20</span></th>'
        f'<td><span class="pct">{estimate.probabilities[label]:.1%}</span>'
        f'<span class="bar" aria-hidden="true"><i style="width: {estimate.probabilities[label]:.2%}; '
        f'background: {RISK_COLORS[label]}"></i></span></td></tr>'
        for label in RISK_LABELS
    )
    st.html(
        f'<section class="sheet" aria-label="Model estimates">'
        f'<div class="estimate"><div><span class="grade">{estimate.grade:.1f}</span>'
        f'<span class="den">/ 20</span></div>'
        f'<div class="band"><span class="band-name">'
        f'<span class="swatch" style="background: {RISK_COLORS[estimate.risk]}"></span>'
        f'{escape(estimate.risk)}</span>'
        f'<span class="band-range">{RISK_BANDS[estimate.risk]} out of 20</span></div></div>'
        '<table class="ledger" aria-label="Chance of each final grade band">'
        '<thead><tr><th scope="col">Final grade band</th><th scope="col">Chance</th></tr></thead>'
        f'<tbody>{rows}</tbody></table></section>'
    )


def altair_theme(chart: alt.Chart) -> alt.Chart:
    return (
        chart.configure_view(strokeWidth=0)
        .configure_axis(
            domain=False, grid=True, gridColor=GRID, tickColor=GRID,
            labelColor=MUTED, titleColor=MUTED,
            labelFont="IBM Plex Mono", titleFont="IBM Plex Mono",
            labelFontSize=10, titleFontSize=10,
        )
        .configure_legend(
            labelFont="IBM Plex Mono", titleFont="IBM Plex Mono",
            labelColor=MUTED, titleColor=MUTED, orient="top",
        )
        .configure(background="transparent", font="Public Sans")
    )


def show_prediction(models: AppModels):
    current = st.session_state.setdefault("baseline_profile", DEFAULT_PROFILE.copy())
    inputs, output = st.columns([1.06, 1.0], gap="large")
    with inputs:
        st.subheader("Student profile")
        st.caption("Use a hypothetical profile. Enter only information available at intake.")
        with st.form("prediction_form", border=False):
            columns = st.columns(2)
            updated = {}
            for index, field in enumerate(INTAKE_FIELDS):
                with columns[index % len(columns)]:
                    updated[field] = intake_input(field, current[field], f"predict_{field}")
            submitted = st.form_submit_button("Estimate grade and risk", type="primary")
    if submitted:
        try:
            models.predict(updated)
        except ValueError as error:
            st.error(str(error))
        else:
            st.session_state["baseline_profile"] = updated
            current = updated

    with output:
        st.subheader("Model estimates")
        st.caption("Based on the last submitted profile. A sample profile is loaded at startup.")
        estimate = models.predict(current)
        estimate_sheet(estimate)
        st.caption("Grade and risk come from separate models. Risk scores are uncalibrated estimates.")
    evaluation = models.evaluation
    with st.expander("What did these models achieve on the test set?"):
        st.write(
            f"On {evaluation.test_records} held-out records, the classifier reached "
            f"{evaluation.macro_f1:.3f} macro F1 and caught only "
            f"{evaluation.high_risk_caught} of {evaluation.high_risk_total} high-risk cases. "
            f"The grade model averaged {evaluation.grade_mae:.2f} grade points of absolute error."
        )
        st.write("This is a classroom prototype. Individual support decisions require independent evidence.")


def scenario_sheet(baseline: Estimate, scenario: Estimate) -> None:
    """Compare both profiles by grade band with visible probabilities."""
    grade_change = scenario.grade - baseline.grade
    below_change = (
        scenario.probabilities[RISK_LABELS[0]] - baseline.probabilities[RISK_LABELS[0]]
    ) * 100
    rows = []
    for risk in RISK_LABELS:
        cells = []
        for estimate, color in ((baseline, BASELINE_COLOR), (scenario, SCENARIO_COLOR)):
            probability = estimate.probabilities[risk]
            cells.append(
                f'<td><span class="pct">{probability:.1%}</span>'
                f'<span class="bar" aria-hidden="true"><i style="width: {probability:.2%}; '
                f'background: {color}"></i></span></td>'
            )
        rows.append(
            f'<tr><th scope="row"><span style="color: {RISK_COLORS[risk]}">{escape(risk)}</span>'
            f'<span class="range">{RISK_BANDS[risk]} out of 20</span></th>' + "".join(cells) + "</tr>"
        )
    st.html(
        '<div class="compare">'
        f'<div><span class="compare-label">Baseline</span>'
        f'<span class="compare-grade">{baseline.grade:.1f}</span>'
        f'<span class="compare-band">{escape(baseline.risk)}</span></div>'
        f'<div><span class="compare-label">Scenario</span>'
        f'<span class="compare-grade">{scenario.grade:.1f}</span>'
        f'<span class="compare-band">{escape(scenario.risk)}</span></div>'
        f'<div><span class="compare-label">Change</span>'
        f'<span class="compare-grade">{grade_change:+.1f}</span>'
        f'<span class="compare-band">{below_change:+.1f} pp below 10</span></div>'
        '</div>'
        '<table class="ledger" aria-label="Probability by final grade band, baseline and scenario">'
        '<thead><tr><th scope="col">Final grade band</th><th scope="col">Baseline</th>'
        '<th scope="col">Scenario</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table>'
    )


def show_what_if(models: AppModels):
    current = st.session_state.setdefault("baseline_profile", DEFAULT_PROFILE.copy())
    st.subheader("Compare a one-field change")
    st.caption("The baseline is the last submitted Prediction profile. Change one intake field and read the difference.")
    st.html(
        '<div class="profile-strip">'
        + "".join(
            f'<span><b>{escape(INTAKE_FIELDS[field][0])}</b>'
            f'{escape(str(INTAKE_FIELDS[field][1][current[field]]))}</span>'
            for field in INTAKE_FIELDS
        )
        + '</div>'
    )
    control, results = st.columns([0.78, 1.22], gap="large")
    with control:
        field = st.selectbox(
            "Field to change", options=list(INTAKE_FIELDS),
            index=list(INTAKE_FIELDS).index("traveltime"),
            format_func=lambda value: INTAKE_FIELDS[value][0], key="scenario_field",
        )
        label, options = INTAKE_FIELDS[field]
        alternative = next(
            (value for value in options if value != current[field]), next(iter(options))
        )
        st.caption(f"Baseline value · {options[current[field]]}")
        changed_value = st.selectbox(
            "Scenario value", options=list(options), index=list(options).index(alternative),
            format_func=options.__getitem__, key=f"scenario_value_{field}",
        )
        st.caption("Differences describe the model's sensitivity to an input, not a causal effect.")
    baseline = models.predict(current)
    scenario = models.predict({**current, field: changed_value})
    with results:
        st.markdown(f"**{label}** · {options[current[field]]} → {options[changed_value]}")
        scenario_sheet(baseline, scenario)
        st.caption("Grade comes from the ridge model. Band and percentages come from the classifier; "
                   "the highest percentage determines the band.")


def group_reading(profile: pd.Series) -> str:
    ranked = profile.abs().sort_values(ascending=False)
    parts = []
    for name in ranked.index[:2]:
        value = float(profile[name])
        direction = "above" if value > 0 else "below"
        parts.append(f"{name.lower()} is {abs(value):.1f} SD {direction} the cohort mean")
    return "Compared with the cohort, " + " and ".join(parts) + "."


def show_behavior(models: AppModels):
    st.subheader("Behavior groups")
    st.caption("The groups were formed from seven behavior fields. Final grades were added afterward for context.")
    group_summary = models.group_summary
    selection = st.selectbox("Show group", ["All groups", *group_summary.index], key="behavior_group")
    visible = group_summary if selection == "All groups" else group_summary.loc[[selection]]
    count = int(visible["Students"].sum())
    average = (visible["Mean_grade"] * visible["Students"]).sum() / count
    below_share = visible["Below_pass"].sum() / count

    columns = st.columns(3)
    columns[0].metric("Students", f"{count:,}")
    columns[1].metric("Mean observed grade", f"{average:.2f} / 20")
    columns[2].metric("Observed grades below 10", f"{below_share:.1%}")
    if selection != "All groups":
        st.caption(group_reading(models.behavior_profiles.loc[selection]))

    bars_column, profile_column = st.columns([0.83, 1.17], gap="large")
    with bars_column:
        st.markdown("**Share below the pass mark**")
        share_limit = max(.32, min(1.0, 1.2 * group_summary["Below_pass_share"].max()))
        bars = alt.Chart(visible.reset_index()).mark_bar(color="#0e5346", height=18).encode(
            y=alt.Y("Group:N", title=None, sort=list(visible.index)),
            x=alt.X("Below_pass_share:Q", title="Share of group", axis=alt.Axis(format="%"),
                    scale=alt.Scale(domain=[0, share_limit])),
            tooltip=["Group:N", "Students:Q",
                     alt.Tooltip("Below_pass_share:Q", title="Below pass", format=".1%")],
        ).properties(height=145)
        st.altair_chart(altair_theme(bars), width="stretch")
    with profile_column:
        st.markdown("**Behavior profile relative to the cohort**")
        profile = models.behavior_profiles.loc[visible.index]
        long = profile.reset_index().melt(id_vars="Group", var_name="Behavior", value_name="Deviation")
        extent = max(1.0, models.behavior_profiles.abs().max().max())
        heat = alt.Chart(long).mark_rect().encode(
            y=alt.Y("Group:N", title=None, sort=list(visible.index)),
            x=alt.X("Behavior:N", title=None, sort=list(profile.columns),
                    axis=alt.Axis(labelAngle=-25, labelLimit=125)),
            color=alt.Color("Deviation:Q", title="Standard deviations",
                            scale=alt.Scale(domain=[-extent, 0, extent],
                                            range=["#2f5d7c", PAPER, "#a3401d"]),
                            legend=alt.Legend(orient="top")),
            tooltip=["Group:N", "Behavior:N", alt.Tooltip("Deviation:Q", format="+.2f")],
        ).properties(height=145)
        st.altair_chart(altair_theme(heat), width="stretch")
    st.caption("These group averages describe the historical cohort. Causal questions require a separate study.")


def show_assistant():
    st.subheader("Ask the data")
    st.caption("Questions about the dataset, models, results, or limitations. Answers come from reviewed project notes.")
    assistant = get_assistant()
    chip_columns = st.columns(3)
    for column, question in zip(chip_columns, EXAMPLE_QUESTIONS[:3], strict=True):
        if column.button(question, key=f"chip_{question}"):
            # Set the input key before the widget is created so the question appears in the field.
            st.session_state["assistant_question_input"] = question
            st.session_state["assistant_answer"] = assistant.answer(question)
    with st.form("assistant_form", border=False):
        question = st.text_input("Question", placeholder=EXAMPLE_QUESTIONS[2], max_chars=280,
                                 key="assistant_question_input")
        asked = st.form_submit_button("Ask the project assistant", type="primary")
    if asked:
        if question.strip():
            st.session_state["assistant_answer"] = assistant.answer(question)
        else:
            st.session_state.pop("assistant_answer", None)
            st.info("Enter a question about the project.")
    if answer := st.session_state.get("assistant_answer"):
        # Notebook paths identify evidence in the repository, where the links can be opened.
        readable = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (`\2`)", answer)
        st.html('<div class="answer-rule"></div>')
        st.caption("Assistant answer")
        st.markdown(readable)


def main():
    st.set_page_config(page_title="Student Performance Lab", layout="wide",
                       initial_sidebar_state="collapsed")
    st.html(PAGE_STYLE)
    dataset = PROJECT_DIR / "student-por.csv"
    try:
        models = get_models(str(dataset), dataset.stat().st_mtime_ns)
    except (OSError, ValueError, KeyError):
        st.error("The app could not load the project dataset. Check that the original student-por.csv is beside the app.")
        st.stop()

    masthead(models)
    grade_scale()
    prediction, scenarios, behavior, assistant = st.tabs(
        ["Prediction", "What-If", "Behavior groups", "Ask the data"]
    )
    with prediction:
        show_prediction(models)
    with scenarios:
        show_what_if(models)
    with behavior:
        show_behavior(models)
    with assistant:
        show_assistant()
    st.html(
        '<footer class="footer"><span>Classroom project · UCI Student Performance dataset · CC BY 4.0 · '
        'Cortez (2008), DOI 10.24432/C5TG7T</span>'
        '<span>Estimates are not judgments.</span></footer>'
    )


if __name__ == "__main__":
    main()
