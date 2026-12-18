# The GenAI Spike: data and code

Data, code and figures for the paper

> T. Teixeira, S. Pinto Soares, P. Maló, J. Soldatos, B. Almeida and M. Mateus, "The GenAI Spike: Proposal Submission Trends and Competition in Horizon Europe (2021–2026)," *2026 22nd International Conference on Distributed Computing in Smart Systems and the Internet of Things (DCOSS-IoT)*, pp. 1014–1021, 2026. DOI: [10.1109/DCOSS-IoT69657.2026.00157](https://doi.org/10.1109/DCOSS-IoT69657.2026.00157)

The accepted version is free to read at [tteixeira.github.io/genai-spike](https://tteixeira.github.io/genai-spike/).

The paper looks at proposals submitted per topic in Horizon Europe from 2021 to early 2026. Mean proposals per topic rose from 11.2 in 2021 to 26.4 in 2025, the 90th percentile from 24.0 to 69.3, and the mean topic-level success rate fell from 40.3% to 22.4%. Horizon 2020 shows no comparable change.

This repository rebuilds every number in the paper's text and tables from public European Commission data. The page at [tteixeira.github.io/genai-spike-horizon-europe](https://tteixeira.github.io/genai-spike-horizon-europe) shows each figure next to the code that draws it.

## Data snapshot

The data are frozen copies, not live data. The topic workbook reflects the Funding & Tenders Portal on 11 April 2026 (saved on 17 April 2026); the call-level files are dated 31 March 2026. Topics listed as open in the workbook's `Open Topics` sheet were open on 11 April 2026, and many have closed since; the paper uses only the `Closed Topics` sheet. Results published on the Portal after these dates are not included, so running the code on newer data gives different numbers. Dates for each file are in `data/README.md`.

## Known errors in the data

Follow-up work on this study found errors in the topic data, inherited from the April 2026 extraction: some topics lack a proposal count that the Portal publishes, and some 2024 topics have a wrong number of retained proposals. They do not change what the paper shows. The data and code here are left as they are, so that they keep reproducing the published paper. A new version of the data, and possibly of the paper, will be published soon, together with new developments of this work.

## How to cite

Please cite the paper above. To cite this package as well:

> T. Teixeira, "The GenAI Spike: data and code," Zenodo, 2026. DOI: [10.5281/zenodo.25280447](https://doi.org/10.5281/zenodo.25280447)

This DOI always leads to the latest version. Version 1.0.0 is [10.5281/zenodo.25280448](https://doi.org/10.5281/zenodo.25280448).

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

## Notes on reproduction

The code reproduces the numbers in the paper's text and tables (see `tests/test_paper_numbers.py`). The figures in `output/` are redrawn from the same data as Table I, so some values plotted in Figures 1, 2 and 4 differ from the published version. The Horizon Europe call-level file has 646 calls plus a totals row.

## Licence

Data and text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code: MIT. See `LICENSE`.

The source data are © European Union and reused under the Commission's reuse policy (Decision 2011/833/EU).

## Versions

- v1.0.0: the data and results of the published paper.
