# NYC Taxi Intelligence
**Urban mobility, demand forecasting and spatial hotspot discovery · March 2016**

How many recorded yellow taxi pickups should a dispatcher expect by hour, and where do pickups concentrate? This Programming for Data Science project for Hugo Alatrista-Salas follows KDD from the original coordinate-based CSV to an interactive Python dashboard.

**Team:** Maya Bourrey (leader), Yasmine Boukrouh, Maxence Milleker and Inès Garcia.

## Submission
Yasmine Boukrouh submits on behalf of the team. Maya Bourrey is the elected leader.
- [Executed teaching notebook](submission/Boukrouh_notebook.ipynb), [12-slide PDF](submission/Boukrouh_slides.pdf), [HTML dashboard](submission/Boukrouh_dashboard.html).
- [Editable PowerPoint matching the PDF](presentation/NYC_Taxi_Intelligence.pptx). [Canva editorial draft](https://canva.link/nni73gstnfh3hjr).
- [Ten-minute speaking script](study/TEN_MINUTE_SCRIPT.md), [separate live demo](study/LIVE_DEMO.md), [study guide](study/STUDY_GUIDE.md), [revision card](study/Revision_card.pdf), [oral questions and mock exams](study/ORAL_EXAM.md), [rubric audit](AUDIT.md).

## Results
The March CSV contains 12,210,952 rows and 19 columns. Friday at 19:00 had the highest mean weekday/hour pickup count (27,259.5). Of eligible cash trips, 62.3% were under two miles; lift was 1.10. The weekly seasonal naive forecast beat Prophet on the seven next-day test origins (MAE 1,176 versus 2,671 trips/hour). The separately issued April 1 forecast uses all March observations and is unscored. The primary 150 m extraction finds 31 connected groups covering 77.2% of points. Xi 0.05 leaves 74.5% unassigned. At the historical 250 m comparison and 20 neighbors, OPTICS yielded eight clusters and 6.175% noise from the 8,000 sampled pickups. The largest connected region contained 7,118 pickups. The weak daily rain/volume correlation (−0.21) is descriptive. Full-precision findings, spatial sensitivity and population counts are in [outputs](outputs).

## Data
1. Download **yellow_tripdata_2016-03.csv** from the [selected Kaggle dataset](https://www.kaggle.com/datasets/elemento/nyc-yellow-taxi-trip-data?select=yellow_tripdata_2016-03.csv). The [single-file endpoint](https://www.kaggle.com/api/v1/datasets/download/elemento/nyc-yellow-taxi-trip-data/yellow_tripdata_2016-03.csv) returned a ZIP archive in the project run. Extract its one CSV next to this README. Expected size: 1,914,669,757 bytes. Compare the SHA-256 with [audit.json](outputs/audit.json). The raw download is excluded from Git.
2. The small [weather file](weather.csv) is included. Recreate it with this [NOAA Daily Summaries query](https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00094728&startDate=2016-03-01&endDate=2016-03-31&dataTypes=TMAX,TMIN,PRCP&units=metric&includeAttributes=false&format=csv). Station USW00094728 is Central Park, a central NYC reference station. TMAX and TMIN use °C, PRCP uses mm. Trace or quality attributes are unavailable in this extract. Join by local date. See the [field dictionary](DATA_DICTIONARY.md).

## Run
The direct package versions are in requirements.txt. The complete dependency snapshot of the tested Windows environment is in [requirements-lock.txt](requirements-lock.txt). Use Python 3.13 and a local disk with space for the raw file, temporary database work and virtual environment. On Windows run the following commands in this repository. On macOS/Linux use the equivalent environment interpreter at .venv/bin/python.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python execute_notebook.py
.\.venv\Scripts\python -m unittest -v test_project
.\.venv\Scripts\python dashboard.py
```

Open the local URL printed by Dash. The live server supports weekday filtering. An interactive notebook kernel keeps the dashboard alive while the kernel runs. A batch execution closes its kernel after saving outputs; the final command starts a standalone app. To regenerate slides, install python-pptx==1.0.2 and run `python make_slides.py` with the same environment after analysis, then export the editable deck to PDF in PowerPoint. To edit and resynchronize the notebook's sections, code and explanations, run `python build_notebook.py`, then execute it again. Rebuilding the notebook clears its prior outputs.

## Architecture
The notebook presents each query beside its outputs and exposes the module implementation in expandable cells. Default execution uses verified result tables; set REBUILD=True in section 4 for full raw-file regeneration. The five-row preview is available when the raw CSV is absent. The [analysis module](analysis_pipeline.py) ingests the actual header, runs a memory-bounded DuckDB workflow and transfers compact results to Pandas. Full-file exact duplicate grouping can spill to temporary disk. GroupBy combines hourly summaries. Apriori mines the weighted population of distinct baskets. Prophet is refitted at each daily origin and compared with a prior-week forecast. OPTICS uses Haversine distances on 8,000 uniformly sampled local pickups, with several cuts of the reachability ordering. The [Dash module](dashboard.py) and slide renderer consume the same output tables. Weather joins one station-day to one taxi-day. The [tests](test_project.py) reconcile numerical outputs and exercise the actual server callback.

## Interpretive limits
Completed rides measure served activity. One month contains few independent weekly cycles. Pricing adjustments and extreme reported values affect monetary and distance averages. The reported mean trip distance is particularly sensitive to extreme recorded mileages. Cash gratuities are incompletely observed. Duplicate rows have no unique trip key. A local rectangle is an approximation, spatial sampling can hide small groups, and a single weather station cannot represent every pickup location. Exactly timed delivery and independent oral mastery must be established in rehearsal.





