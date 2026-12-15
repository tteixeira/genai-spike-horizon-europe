# The GenAI Spike: data and code

Data, code and figures for the paper

> T. Teixeira, S. Pinto Soares, P. Maló, J. Soldatos, B. Almeida and M. Mateus, "The GenAI Spike: Proposal Submission Trends and Competition in Horizon Europe (2021–2026)," *2026 22nd International Conference on Distributed Computing in Smart Systems and the Internet of Things (DCOSS-IoT)*, pp. 1014–1021, 2026. DOI: [10.1109/DCOSS-IoT69657.2026.00157](https://doi.org/10.1109/DCOSS-IoT69657.2026.00157)

The paper looks at proposals submitted per topic in Horizon Europe from 2021 to early 2026. Mean proposals per topic rose from 11.2 in 2021 to 26.4 in 2025, the 90th percentile from 24.0 to 69.3, and the mean topic-level success rate fell from 40.3% to 22.4%. Horizon 2020 shows no comparable change.

This repository rebuilds every number in the paper's text and tables from public European Commission data. The page at [tteixeira.github.io/genai-spike-horizon-europe](https://tteixeira.github.io/genai-spike-horizon-europe) shows each figure next to the code that draws it.

## Data snapshot

The data are frozen copies, not live data. The topic workbook reflects the Funding & Tenders Portal on 11 April 2026 (saved on 17 April 2026); the call-level files are dated 31 March 2026. Topics listed as open in the workbook's `Open Topics` sheet were open on 11 April 2026, and many have closed since; the paper uses only the `Closed Topics` sheet. Results published on the Portal after these dates are not included, so running the code on newer data gives different numbers. Dates for each file are in `data/README.md`.

## How to cite

Please cite the paper above. To cite this package as well, see `CITATION.cff`.

## Contents

| Path | What it holds |
|---|---|
| `data/raw/` | The source spreadsheets, as extracted from the Funding & Tenders Portal, CORDIS and the Horizon Dashboard |
| `data/*.csv` | The tidy data used by the analysis; columns are described in `data/README.md` |
| `code/build_data.py` | Turns `data/raw/` into the CSV files |
| `code/genai_spike.py` | Every computation behind the tables and figures |
| `code/make_figures.py` | Draws the five figures and writes the two tables to `output/` |
| `tests/test_paper_numbers.py` | Checks the computations against the numbers printed in the paper |
| `output/` | Figures (PNG and PDF) and tables (CSV) |
| `index.qmd` | Source of the web page (Quarto) |

## How to run

Python 3.11 or later.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python code/build_data.py      # optional: the CSV files are already in data/
python code/make_figures.py
pytest
```

To rebuild the web page: `quarto render index.qmd` from the repository root (Quarto is included in `requirements.txt` through `quarto-cli`). Rendering also redraws the figures in `output/`.

## Method notes

- Topics are grouped by the year of their deadline. 2026 covers January to March only.
- "Topics with proposal data" are RIA, IA and CSA topics whose number of submitted proposals is published, zero included (1,508 topics).
- The funded-project count of a topic, used for success rates and oversubscription, is the first available of: proposals retained for funding (Portal), signed grants in CORDIS, and the indicative number of grants. A source counts as available when its value is above zero.
- The sensitivity check in Section IV of the paper (Tier-1 topics only) keeps topics whose published number of retained proposals is zero and leaves out the few topics with more funded projects than proposals (success rate above 100%). With this rule, the check gives the 193 and 284 topics reported in the paper.
- Percentiles use linear interpolation (the pandas default).

## Differences from the published paper

The numbers in the text and tables of the paper are reproduced exactly (see `tests/test_paper_numbers.py`), with the two exceptions in items 4 and 5. The published figures differ more.

1. Figures 1 and 2 of the published paper were not drawn from the data behind the text and Table I. They come from an earlier selection of topics, which for 2026 included 158 topics against 65 in Table I, so most of their means, medians and percentiles differ from the text. The figures in `output/` are drawn from the same data as the text. For example:

   | Value | Published figure | Text, Table I and this repository |
   |---|---|---|
   | Fig. 1, mean proposals per topic, 2025 | 25.7 | 26.4 |
   | Fig. 1, mean proposals per topic, 2026 | 31.5 | 36.4 |
   | Fig. 1, median proposals per topic, 2025 | 13 | 15 |
   | Fig. 1, topics in 2026 | 158 | 65 |
   | Fig. 2, 90th percentile, 2025 | 66.2 | 69.3 |

2. Figure 4 of the published paper matches the 2021 and 2025 success rates quoted in the text (40.3% and 22.4%), but its intermediate years come from the same earlier selection (for 2024, about 26% in the published figure and 31.6% here).
3. The paper counts 647 Horizon Europe calls in the call-level data. The source file has 646 calls plus a "Totals" row; the totals quoted in the paper (123,958 eligible proposals, 18,955 retained, 15.3%) are those of the 646 calls.
4. The paper says the topic dataset covers 2,871 topics. The `Closed Topics` sheet holds 2,868 topics, plus an empty row and a summary row.
5. The caption of Fig. 5 gives a compound annual growth of about 3.4% for the Horizon 2020 medians. The medians themselves (21.0 in 2016, 25.0 in 2020) give about 4.5%; 3.4% is the growth of EU research personnel quoted in Section VI. The slope of +0.7 proposals per year is reproduced.

## Licence

Data and text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code: MIT. See `LICENSE`.

The source data are © European Union and reused under the Commission's reuse policy (Decision 2011/833/EU).

## Versions

- v1.0.0: the data and results of the published paper.
