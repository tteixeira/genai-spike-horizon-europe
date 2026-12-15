# Data

All data are public snapshots taken on the dates in the table below; they are not kept up to date. Topic status, proposal counts and funding results on the Portal and in CORDIS have changed since. They come from the European Commission and are reused under the Commission's reuse policy (Decision 2011/833/EU, CC BY 4.0).

## Sources (`data/raw/`)

| File | Source | Extracted |
|---|---|---|
| `he_topics_20260417.xlsx` | Horizon Europe topics from the EU Funding & Tenders Portal, with the topic- and call-level evaluation results it publishes and the number of signed grants per topic from CORDIS. Sheet `Closed Topics` holds the topics whose deadline had passed by 11 April 2026 and is the one used. Sheet `Open Topics` holds the topics still open on that date; many have closed since, and the paper does not use it. | Portal data extracted on 11 April 2026; this is the workbook as saved on 17 April 2026, the version used for the paper. The CORDIS signed-grant counts were added to the same workbook and carry no separate date. |
| `he_calls_20260331.xlsx` | Horizon Europe call-level evaluation statistics (cited in the paper as CORDIS open data). | 31 March 2026 |
| `h2020_calls_20260331.xlsx` | Horizon 2020 call-level evaluation statistics from the Horizon Dashboard of the Funding & Tenders Portal. | File dated 31 March 2026; the paper cites the Horizon Dashboard as accessed on 20 April 2026 |

`code/build_data.py` turns these into the three CSV files below. The analysis reads only the CSV files.

## `he_topics.csv`

One row per closed Horizon Europe topic (2,868 topics, all action types). The empty row and the summary row at the end of the source sheet are left out.

| Column | Meaning |
|---|---|
| `topic_id` | Topic identifier, e.g. `HORIZON-CL4-2022-RESILIENCE-01-26` |
| `title` | Topic title |
| `call_id` | Call identifier |
| `action_type` | Type of action (`RIA`, `IA`, `CSA`, `ERC`, …). The paper uses `RIA`, `IA` and `CSA`. |
| `stages` | `single-stage`, `two-stage` or `multiple cut-off` |
| `start_date` | Opening date of the topic |
| `deadline_date` | Deadline date of the topic |
| `deadline_year` | Year of `deadline_date`; the paper groups topics by this year |
| `proposals_submitted` | Proposals submitted to the topic (Portal, evaluation results per topic). Empty when not published. |
| `retained_portal` | Proposals retained for funding (Portal). Tier 1 of the funded-project count. |
| `funded_projects_cordis` | Signed grants for the topic in CORDIS. Tier 2. |
| `indicative_grants` | Indicative number of grants in the work programme. Tier 3. |

The funded-project count of a topic is the first of the three tiers whose value is above zero.

## `he_calls.csv` and `h2020_calls.csv`

One row per call (646 Horizon Europe calls, 930 Horizon 2020 calls). The "Totals" row of the source files is left out.

| Column | Meaning |
|---|---|
| `call_id` | Call identifier |
| `call_deadline_year` | Deadline year of the call (empty for 4 Horizon Europe calls whose source gives no year) |
| `eligible_proposals` | Eligible proposals |
| `retained_proposals` | Proposals retained for funding |
