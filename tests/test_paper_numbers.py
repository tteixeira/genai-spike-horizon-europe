"""The published numbers of the paper are the acceptance tests.

Every expected value below is copied from the published paper
(DOI 10.1109/DCOSS-IoT69657.2026.00157), not computed from the code.
"""

import pytest

import genai_spike as gs


@pytest.fixture(scope="module")
def topics():
    return gs.load_topics()


def test_dataset_counts(topics):
    # Section IV: 2,136 RIA/IA/CSA topics, 1,508 with proposal data.
    assert len(gs.ria_ia_csa(topics)) == 2136
    assert len(gs.with_proposal_data(topics)) == 1508


def test_table1_annual_distribution(topics):
    table = gs.competition_by_year(topics)
    expected = {
        # year: (topics, proposals, mean, median)
        2021: (260, 2901, 11.2, 7.0),
        2022: (270, 4424, 16.4, 11.0),
        2023: (292, 4029, 13.8, 9.0),
        2024: (243, 4560, 18.8, 11.0),
        2025: (378, 9983, 26.4, 15.0),
        2026: (65, 2368, 36.4, 25.0),
    }
    for year, (n, total, mean, median) in expected.items():
        row = table.loc[year]
        assert row["topics"] == n
        assert row["proposals"] == total
        assert round(row["mean"], 1) == mean
        assert row["median"] == median
    assert table["proposals"].sum() == 28265


def test_fig2_percentiles(topics):
    # Section V.B: P50 7.0 -> 15.0, P75 13.0 -> 31.8, P90 24.0 -> 69.3.
    p = gs.percentiles_by_year(topics)
    assert (p.loc[2021, "p50"], p.loc[2025, "p50"]) == (7.0, 15.0)
    assert (round(p.loc[2021, "p75"], 1), round(p.loc[2025, "p75"], 1)) == (13.0, 31.8)
    assert (round(p.loc[2021, "p90"], 1), round(p.loc[2025, "p90"], 1)) == (24.0, 69.3)


def test_fig3_action_types(topics):
    # Section V.C: RIA 15.2 -> 33.0, IA 9.1 -> 23.9, CSA 22.3 in 2022 and
    # 5.7 in 2023, CSA medians between 2.5 and 5.0 (2021-2025).
    t = gs.by_action_type(topics)
    assert (round(t.loc[(2021, "RIA"), "mean"], 1), round(t.loc[(2025, "RIA"), "mean"], 1)) == (15.2, 33.0)
    assert (round(t.loc[(2021, "IA"), "mean"], 1), round(t.loc[(2025, "IA"), "mean"], 1)) == (9.1, 23.9)
    assert round(t.loc[(2022, "CSA"), "mean"], 1) == 22.3
    assert round(t.loc[(2023, "CSA"), "mean"], 1) == 5.7
    csa_medians = [t.loc[(y, "CSA"), "median"] for y in range(2021, 2026)]
    assert min(csa_medians) == 2.5 and max(csa_medians) == 5.0


def test_fig4_success_and_oversubscription(topics):
    # Section IV.C coverage and Section V.D: success rate 40.3% -> 22.4%,
    # oversubscription 4.3x -> 10.3x.
    s = gs.success_by_year(topics)
    assert s["topics"].loc[2021:2026].tolist() == [260, 266, 291, 243, 377, 64]
    assert (round(s.loc[2021, "mean_success"], 1), round(s.loc[2025, "mean_success"], 1)) == (40.3, 22.4)
    assert (round(s.loc[2021, "mean_oversubscription"], 1), round(s.loc[2025, "mean_oversubscription"], 1)) == (4.3, 10.3)
    # Tier-1 data for 81% and 75% of topics in 2024 and 2025.
    assert (round(s.loc[2024, "tier1_share"] * 100), round(s.loc[2025, "tier1_share"] * 100)) == (81, 75)


def test_tier1_sensitivity(topics):
    # Section IV.C: 477 Tier-1 topics (2024: 193, 2025: 284), mean success
    # 24.7% and 20.8%; co-occurring Tier-2 topics in 2024: 18.0%.
    t = gs.tier1_sensitivity(topics)
    assert t.loc[2024, "tier1_topics"] + t.loc[2025, "tier1_topics"] == 477
    assert (t.loc[2024, "tier1_topics"], round(t.loc[2024, "tier1_success"], 1)) == (193, 24.7)
    assert (t.loc[2025, "tier1_topics"], round(t.loc[2025, "tier1_success"], 1)) == (284, 20.8)
    assert round(t.loc[2024, "tier2_success"], 1) == 18.0


def test_table2_most_competitive_topics(topics):
    # Table II (proposals and era), and Section V.E: 8 of the top 10 and
    # 16 of the top 20 topics have deadlines in the GenAI era.
    top = gs.most_competitive(topics, 20)
    assert top["proposals_submitted"].head(10).tolist() == [
        329, 284, 214, 211, 208, 191, 190, 161, 158, 155,
    ]
    assert top["era"].head(10).tolist() == [
        "Pre-GPT", "GenAI", "GenAI", "GenAI", "Early",
        "GenAI", "GenAI", "GenAI", "GenAI", "GenAI",
    ]
    assert top.iloc[0]["topic_id"] == "HORIZON-CL4-2022-RESILIENCE-01-26"
    assert (top["era"].head(10) == "GenAI").sum() == 8
    assert (top["era"] == "GenAI").sum() == 16


def test_call_level_programme_average():
    # Section V.D: 123,958 eligible proposals, 18,955 retained, 15.3%.
    c = gs.call_level_summary(gs.load_calls("he"))
    assert (c["eligible"], c["retained"], round(c["success_rate"], 1)) == (123958, 18955, 15.3)


def test_fig5_h2020_comparator():
    # Section VI.B and Fig. 5: 711 calls with deadline years 2016-2020,
    # medians between 15.5 and 25.0, slope about +0.7 per year;
    # ~12% success (34,144 retained of 285,601 eligible).
    calls = gs.load_calls("h2020")
    m = gs.h2020_medians(calls)
    assert m["calls"].sum() == 711
    assert (m["median"].min(), m["median"].max()) == (15.5, 25.0)
    assert round(gs.trend_slope(m), 1) == 0.7
    c = gs.call_level_summary(calls)
    assert (c["eligible"], c["retained"], round(c["success_rate"])) == (285601, 34144, 12)


def test_topics_exclude_sheet_footer(topics):
    # The Closed Topics sheet ends with an empty row and a summary row
    # (identifier 0); neither is a topic.
    assert len(topics) == 2868
    assert topics["topic_id"].notna().all()
    assert (topics["topic_id"] != "0").all()
