"""Turn the source spreadsheets in data/raw/ into the tidy CSV files in data/.

Run once from the repository root: python code/build_data.py
The CSV files are committed, so the analysis does not need this step.
"""

import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data"

TOPIC_COLUMNS = {
    "identifier": "topic_id",
    "title": "title",
    "callIdentifier": "call_id",
    "Action Type": "action_type",
    "Stages": "stages",
    "startDate": "start_date",
    "deadlineDate": "deadline_date",
    "Number of proposals submitted per topic": "proposals_submitted",
    "Number of proposals retained for funding": "retained_portal",
    "Number of funded Projects": "funded_projects_cordis",
    "Indicative number of grants": "indicative_grants",
}
COUNT_COLUMNS = [
    "proposals_submitted",
    "retained_portal",
    "funded_projects_cordis",
    "indicative_grants",
]
THOUSANDS = re.compile(r"\d{1,3}([.,]\d{3})+")
CALL_COLUMNS = {
    "Call ID": "call_id",
    "Call Deadline Year": "call_deadline_year",
    "Eligible Proposals": "eligible_proposals",
    "Retained Proposals": "retained_proposals",
}


def parse_count(value):
    """Read a count that the portal may give as a number or as text
    with spaces or dots as thousands separators ("1 234", "1.036.001")."""
    if pd.isna(value):
        return np.nan
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().replace(" ", "")
    if THOUSANDS.fullmatch(text):
        text = text.replace(".", "").replace(",", "")
    try:
        return float(text)
    except ValueError:
        return np.nan


def build_topics() -> pd.DataFrame:
    raw = pd.read_excel(
        RAW / "he_topics_20260417.xlsx", sheet_name="Closed Topics", header=1
    )
    topics = raw[list(TOPIC_COLUMNS)].rename(columns=TOPIC_COLUMNS)
    # The sheet ends with an empty row and a summary row whose identifier is 0.
    topics = topics[topics["topic_id"].notna() & (topics["topic_id"].astype(str) != "0")]
    for column in COUNT_COLUMNS:
        topics[column] = topics[column].map(parse_count).astype("Int64")
    deadline = pd.to_datetime(
        topics["deadline_date"].astype(str), format="%Y-%m-%d", errors="coerce"
    )
    topics["deadline_date"] = deadline.dt.strftime("%Y-%m-%d")
    topics["deadline_year"] = deadline.dt.year.astype("Int64")
    return topics


def build_calls(source: str) -> pd.DataFrame:
    raw = pd.read_excel(RAW / source)
    calls = raw[list(CALL_COLUMNS)].rename(columns=CALL_COLUMNS)
    calls = calls[calls["call_id"] != "Totals"]
    calls["call_deadline_year"] = pd.to_numeric(
        calls["call_deadline_year"], errors="coerce"
    ).astype("Int64")
    return calls


def main():
    build_topics().to_csv(OUT / "he_topics.csv", index=False)
    build_calls("he_calls_20260331.xlsx").to_csv(OUT / "he_calls.csv", index=False)
    build_calls("h2020_calls_20260331.xlsx").to_csv(
        OUT / "h2020_calls.csv", index=False
    )


if __name__ == "__main__":
    main()
