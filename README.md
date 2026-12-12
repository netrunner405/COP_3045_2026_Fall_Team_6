# F1 Race Performance Analysis

COP 3045 — Fall 2026 — Team 6

This Python project combines Formula 1 race results, driver information, and
race information to explore driver and constructor performance and the
relationship between starting position, finishing position, and race points.
It includes data preparation, a SQLite database, exploratory data analysis
(EDA), four visualizations, and an automatically generated PDF report.

## Datasets

The input CSV files are included in `00-Raw_data/`.

| Dataset | Information | Join key |
| --- | --- | --- |
| `race_results.csv` | Driver-race results, points, starting grid, finishing position, laps, constructor, and result status | `driverId`; `season` and `round` |
| `drivers.csv` | Driver identity, name, nationality, and other driver attributes | `driverId` |
| `races.csv` | Race, season, round, circuit, and date information | `season` and `round` |

The analytical dataset uses left joins from race results to drivers and races.
Each row represents one driver's result in one race. Numerical variables
include `points`, `grid`, `position`, and `laps`. Categorical variables include
driver, constructor, nationality, and result status.

The current cleaned dataset covers 2015–2024 and contains 4,219 driver-race
entries across 209 races, 53 drivers, and 18 constructors. These figures
describe the included files and may change if the inputs are updated.

The original dataset provider, download links, and licensing information still need team confirmation.

## Quick start

From the repository root, create and activate the Conda environment and run the application.

```sh
conda env create -f environment.yml
conda activate cop3045
python main.py
```

The `cop3045` environment uses Python 3.12 and `conda-forge`. The environment file pins pandas, NumPy, Matplotlib, SQLAlchemy, pytest, and Ruff. If you already have the environment, run `conda env update -n cop3045 -f environment.yml` to bring it in line with the current specification. Report generation runs without a graphical desktop.

`python main.py` runs the pipeline in order and prints the final PDF path. Rerunning it replaces the generated files and refreshes the SQLite tables.

| Stage | Outputs |
| --- | --- |
| Collect and combine the source CSVs | [`00-Raw_data/consolidated_data.csv`](00-Raw_data/consolidated_data.csv) |
| Populate SQLite and export the analytical dataset | [`02-Database/project.db`](02-Database/project.db) and [`02-Database/consolidated_data_database.csv`](02-Database/consolidated_data_database.csv) |
| Clean the analytical dataset | [`03-Data_Cleaning/clean_data.csv`](03-Data_Cleaning/clean_data.csv) |
| Run exploratory data analysis | Nine summary CSVs in [`04-EDA/outputs/`](04-EDA/outputs/) |
| Generate the report and charts | [PDF report](05-Visualizations/outputs/f1_visualizations.pdf) and four PNG charts in [`05-Visualizations/outputs/`](05-Visualizations/outputs/) |

## Repository structure

| Path | Role |
| --- | --- |
| [`main.py`](main.py) | Runs the complete workflow |
| [`data_pipeline/`](data_pipeline/) | Loads and validates source data, manages the SQLite database, exports the analytical dataset, and cleans it |
| [`analytics/`](analytics/) | Implements `RaceAnalysis` and the `run_eda` entry point |
| [`f1_analysis/`](f1_analysis/) | Implements `ReportGenerator` and the reusable chart functions |
| [`tests/`](tests/) | Contains the data-merge unit tests |
| [`environment.yml`](environment.yml) | Defines the shared Conda environment |

## Data preparation

The pipeline validates the required join columns and uses many-to-one left joins to preserve race-result rows without matching driver or race metadata. Duplicate driver or race keys on the lookup side cause the merge to fail. The CSV loader reports missing, unreadable, and malformed inputs with file-specific errors. `F1Database` loads the three source tables into SQLite, then the analytical export applies the same join logic to the database tables.

Cleaning keeps seasons from 2015 onward, removes duplicate rows, fills missing numeric values with medians and missing text with `Unknown`, and converts selected columns to datetime, numeric, or string types. It validates the resulting column types. Invalid date and numeric values can become missing during conversion.

## Tests

With `cop3045` active, run the test suite from the repository root.

```sh
python -m pytest -q
```

The tests cover a successful merge, preservation of a result with an unmatched driver, and rejection of missing join columns.

## Exploratory Data Analysis (EDA)

**Contributor:** Sarah Singh

### Purpose
The goal of the exploratory data analysis was to examine Formula 1 driver and race performance and investigate whether drivers who start closer to the front of the grid generally achieve better finishing positions.

### Dataset
The analysis uses 4,219 Formula 1 race-result records from the 2015–2024 seasons. The dataset includes numerical variables such as starting grid position, recorded finishing position, points earned, and laps completed, along with categorical variables such as driver nationality, constructor, and race status.

### Analysis Performed

- Calculated descriptive statistics for numerical variables using Pandas.
- Analyzed categorical variables using frequency counts and percentages.
- Compared driver and constructor performance using grouped summary tables.
- Calculated correlations between starting grid position and recorded finishing position.
- Compared average finishing positions and points across starting-grid groups.
- Exported nine CSV summary tables for use in visualizations and automated reporting.

### Key Findings

- The Pearson correlation between starting grid position and recorded finishing position was **0.618** for entries with a positive grid position and a recorded finish position.
- For 3,416 selected finisher records, the correlation increased to **0.761**, indicating a strong positive relationship.
- Drivers starting in positions **1–5** had an average recorded finishing position of **3.67** and earned **14.94 points** on average.
- Drivers starting in positions **16 or farther back** had an average recorded finishing position of **13.55** and earned **0.92 points** on average.

These results suggest that drivers starting closer to the front generally achieve better race results. However, correlation does not establish causation, and factors such as car performance and driver skill may also influence the results.

### Files

- [`analytics/eda_analysis.py`](analytics/eda_analysis.py) implements numerical, categorical, and correlation analysis.
- [`04-EDA/outputs/`](04-EDA/outputs/) contains the exported summary tables.

## Visualizations and report

Open the [generated PDF report](05-Visualizations/outputs/f1_visualizations.pdf).
It contains the project goal, dataset summary, preparation notes, numerical
and categorical tables, four charts, calculated findings, and limitations.

| Chart | Analytical purpose |
| --- | --- |
| Top 10 drivers by total race points | Compare cumulative driver performance |
| Top 10 constructors by total race points | Compare cumulative constructor performance |
| Starting versus finishing position | Explore the relationship using a density plot |
| Average points by starting-position group | Compare mean points across grid groups |

The report calculates its tables directly from the cleaned CSV. To regenerate only the report and charts from an existing cleaned file, run the standalone script from the repository root.

```sh
python 05-Visualizations/create_visualizations.py
```

Use `--input` to supply another cleaned CSV and `--output-dir` to choose the destination.

The report’s grid charts use entries with `grid > 0`, a recorded finishing position, and a status of `Finished`, `+1 Lap`, or `+2 Laps`. Lower starting and finishing position numbers indicate better placements. The points rankings sum race points from the cleaned dataset and reflect both performance and participation.

## Team contributions and GitHub workflow

| Team member | Contributions |
| --- | --- |
| Alain Nammur (`netrunner405`) | Project setup, dataset consolidation, SQLite, analytical dataset, end-to-end integration, merge validation and tests, and Conda environment updates |
| Sarah Singh | EDA, summary tables, starting-versus-finishing analysis, and the reusable `RaceAnalysis` implementation |
| Drishti Sharma (`drishti8005-wq`) | Four visualizations, automated PDF report, report validation, and visualization documentation |
| `Selahnga` (commits by `Mlandzelalanga`) | Data cleaning, type validation, and error handling |

Develop changes on feature branches, commit and push them, and open pull
requests for team review before merging into `main`. Configure commit names
and emails so contributions are attributed correctly. A branch based on a
teammate's branch includes that teammate's commits; review the complete PR
scope before merging.

## Submission checklist

- Confirm dataset sources and licensing, join correctness, and cleaning rules.
- Verify a fresh Conda setup using `environment.yml` on the team's machines.
- Run `python main.py` and `python -m pytest -q` in the shared environment.
- Review the report and merge approved changes through pull requests.
- Record the approximately 10-minute presentation with all members explaining
  their contributions and a live demonstration of PDF generation.
- Submit an accessible YouTube link; a slide deck is recommended.
- Each member submits their own peer-review form.
