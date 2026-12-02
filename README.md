# Athlete Social Video Campaign Analysis: Instagram, TikTok & YouTube

> ⚠️ **All data in this repo is synthetic.** This project recreates an analysis I did of a real brand campaign during my data analyst internship. The raw campaign data is confidential, so [`generate_data.py`](generate_data.py) builds fake Excel workbooks with the **same layouts and the same messiness** as the real exports. Every number is randomly generated and does not reflect the real campaign's results.

![Paid delivery by player and platform](images/paid_delivery_by_player.png)

## The project

During my data analyst internship, I analyzed a live campaign for one of the top five clothing brands. The campaign targeted younger audiences with **five rising professional athletes** around the pro football draft, across **Instagram, TikTok, and YouTube**. Content ran in three series: the *Prospects Series*, *Draft Call Moments*, and the *Drafted Series* (plus three social cutdowns).

I built the campaign's wrap report and presented my findings and recommendations to the team. I also presented the project as my capstone for the NYC Data Science Academy fellowship.

I combined the data from every platform to answer:
- How did each **platform**, **athlete**, and **creative** perform?
- **Who** responded (age, gender, audience segment)?
- What should the next campaign do differently?

## Most of the work: combining and cleaning five messy sources

The data arrived as five Excel workbooks from different platforms and teams. [`01_data_cleaning.ipynb`](01_data_cleaning.ipynb) walks through every step.

| Source | What was messy | How I handled it |
|---|---|---|
| Paid boosting schedule | Two tables in one sheet, title rows on top, unlabeled totals rows, `-` for posts that weren't boosted | Found each table's start row and read them separately (`skiprows`/`nrows`), labeled and set aside the totals rows, converted `-` to missing |
| All sources | The athlete's name is buried in free text (`PLAYER 3: Drafted Social Cutdown 1 (Instagram Reel)`, `Brand Draft 2025 \| Drafted Series \| Player 1 \| Awareness`) | Wrote `find_player()` to find the athlete in any text field, ignoring capitalization |
| Instagram (Meta Ads) | Creative and athlete combined in one column; lowercase `unknown` | Split the column on `" - "` and checked the result against the Talent column; standardized labels |
| TikTok Ads | `-` and `Unknown` both used for missing age/gender; a full funnel of view depths | Mapped every placeholder to one label; checked that each view stage is smaller than the one before |
| YouTube (Google Ads) | No views in the audience report; a catch-all "People not in audiences" segment | Joined paid views from the boosting schedule on athlete; flagged the catch-all segment |
| Wrap-report summary | Three small tables stacked in one sheet, empty extra columns, a `-` in a rate column | Read each block separately, dropped empty columns, converted rates to numbers |

**Reconciling the sources.** During the real project, my totals didn't match other figures being used. I traced the gap to **one missing data file**, flagged it to my supervisor, and got the file before results went out. The cleaning notebook now checks every source against the others: posts must add up to the sheet's own totals rows, and each platform's impressions must match the wrap report, athlete by athlete. A missing file fails the checks immediately.

**One definition per metric.** Each platform counts a "view" differently (3 seconds on Instagram, 2 seconds on TikTok, paid views on YouTube), so the notebooks map everything to one set of names and keep each platform's definition in mind.

## The analysis

| Notebook | What it covers |
|---|---|
| [`01_data_cleaning.ipynb`](01_data_cleaning.ipynb) | Reading, cleaning, combining, and reconciling the five sources |
| [`02_instagram.ipynb`](02_instagram.ipynb) | Creatives, athletes, age and gender, athlete radar charts |
| [`03_tiktok.ipynb`](03_tiktok.ipynb) | Completion by creative, view drop-off by athlete, age and gender, radar charts |
| [`04_youtube.ipynb`](04_youtube.ipynb) | Audience segments, creatives, joining paid views to impressions, radar charts |
| [`05_campaign_overview.ipynb`](05_campaign_overview.ipynb) | Paid delivery across platforms, cross-platform athlete scorecards, platform comparison, recommendations |

### Sample charts (synthetic data)

**Where TikTok viewers drop off**, from 2-second views to watching the whole video:

![TikTok view depth](images/tiktok_view_depth.png)

**Each athlete's strengths across all platforms** (each metric divided by the best athlete's value):

![Athlete radar charts](images/player_radar.png)

**YouTube audience segments by athlete:**

![YouTube segments](images/youtube_segments.png)

**Instagram rates by creative:**

![Instagram rates by creative](images/instagram_creative_rates.png)

## What I improved when I revisited this project

Rebuilding the analysis for this repo, I tightened up several things from my original work:

- **Rates are calculated from totals, never averaged or added up.** Some original charts averaged each row's view rate, or added up CTRs across rows. That gives a tiny audience group the same weight as a huge one, and a sum of CTRs isn't a CTR. Every rate now divides total clicks (or views) by total impressions.
- **Pie charts only show shares of a total.** Rates like view rate are now bar charts, since pie slices of rates add up to a meaningless 100%.
- **Fairer radar charts.** Scaling each metric from 0 (lowest athlete) to 1 (highest) exaggerated tiny differences: a view rate of 29.0% vs. 30.2% looked like 0 vs. 1, and the lowest athlete could shrink to a single dot. Each metric is now divided by the best value, so 0.8 means "80% of the best."
- **Cross-platform rates are weighted by volume.** When combining platforms, each rate is turned back into a count, the counts are added up, and the rate is recalculated.
- **Reusable functions.** `find_player()` and the cleaning steps are written once in [`src/helpers.py`](src/helpers.py) instead of being repeated in every notebook.
- **Automatic reconciliation checks** catch missing or incomplete files before any analysis runs.

## Repo structure

```
├── 01_data_cleaning.ipynb        # start here
├── 02_instagram.ipynb
├── 03_tiktok.ipynb
├── 04_youtube.ipynb
├── 05_campaign_overview.ipynb
├── generate_data.py              # builds the synthetic raw workbooks
├── src/helpers.py                # find_player(), cleaning, rates, chart helpers
├── data/raw/                     # 5 synthetic Excel workbooks (messy, like the originals)
├── data/clean/                   # cleaned CSVs written by notebook 01
└── images/                       # charts saved by the notebooks
```

## How to run it

```bash
git clone https://github.com/leximelvi/social-campaign-analytics.git
cd social-campaign-analytics
pip install -r requirements.txt
python generate_data.py           # optional: the workbooks are already included
jupyter notebook
```

Run the notebooks in order. Notebook 01 creates the clean files the others use.

## Tools

Python · pandas · NumPy · Matplotlib · Seaborn · openpyxl · Jupyter

---
**Alexandra Melville** · [LinkedIn](https://www.linkedin.com/in/alexandra-melville) · [GitHub](https://github.com/leximelvi)
