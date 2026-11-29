# NYC Taxi Intelligence

**Dataset selection and assessment brief** · Programming for Data Science · Hugo Alatrista-Salas

Yasmine Boukrouh, Maya Bourrey, Maxence Milleker and Inès Garcia. Elected leader: Maya Bourrey. The authoritative assignment is the course handout Final_project.pdf, pages 1–4 (distributed by the instructor). This document preserves the selection-stage checklist. The [final audit](AUDIT.md) records the subsequent results.

## Question for the instructor

May our team use the March 2016 NYC Yellow Taxi trip CSV for the final project? We propose to study when and where recorded pickups concentrate, which trip characteristics occur together, and how accurately yesterday's and previous weeks' activity can predict hourly pickups for a dispatch planner preparing the next day's shifts.

The unit of observation is one recorded trip. Pickup and drop-off times supply the temporal dimension, locations supply the spatial dimension, and distance, fare, payment and passenger count supply the analytical dimension. The city lists this precise monthly release and describes its coverage. The coordinate-based CSV matters because a release containing only zone identifiers would change the spatial question. The actual Kaggle file header, checksum and completeness still require verification. Recorded trips measure service delivered. Unserved riders and available drivers are unobserved, so these records alone cannot establish optimal staffing or unmet demand.

[Selected Kaggle file](https://www.kaggle.com/datasets/elemento/nyc-yellow-taxi-trip-data?select=yellow_tripdata_2016-03.csv) · [NYC official inventory, March 2016 entry](https://www.nyc.gov/assets/oti/downloads/pdf/reports/open-data-for-all-2020.pdf)

## Assessment checklist

| Points | Evidence the grader should see | Current status |
|---|---|---|
| Prerequisite | Real multidimensional dataset validated by instructor before next step | PASS — professor validation confirmed by the team |
| Eligibility | Three to six members | PASS — four named members |
| 2 | Executed notebook loads data into a manipulable structure. Markdown describes the dataset. Show shape, every dtype, per-column missing counts and each variable's range. Explain code and decisions. | NOT YET VERIFIED |
| 1 | Grouping query with a detailed explanation and visualization | NOT YET VERIFIED |
| 2 | Frequent-pattern query with a detailed explanation and visualization | NOT YET VERIFIED |
| 4 combined | Temporal forecasting and spatial clustering, one query each, with interpretation and visualization | NOT YET VERIFIED |
| 2 | Functioning visualization dashboard displaying all four queries, dataset name and all member names | NOT YET VERIFIED |
| 1 | Public GitHub repository organizing code, data access and results, informative README, repository link in notebook | NOT YET VERIFIED |
| 8 | Five-minute slides in final lab, followed by a demo from the DVLC notebook and Q&A. All four speak per instructor clarification. Any member may be chosen for the demo. | NOT YET VERIFIED |
| +1 | Second dataset used to enrich or interpret results | NOT YET VERIFIED |
| Submission | Elected leader identified in notebook. Leader uploads once to DVLC before final lab. Leader surname precedes notebook, slides and dashboard suffixes. Confirm exact lab date. | NOT YET VERIFIED |

The positive marks total 20 plus one bonus. The assignment does not subdivide the four temporal/spatial points or the eight presentation points. The overview says three queries but the marks and dashboard require four. Dashboard evidence is listed as optional in the deliverables, yet missing proof can cost points. Supply the HTML or PDF alongside the running app. The sample notebook uses an inline main guard, while the prose requests a main function. Use both and launch the dashboard from main.

| Possible deduction | Prevention and verification | Current status |
|---|---|---|
| −2 | Organize techniques into functions, call them from the final main pipeline, publish with informative README. | NOT YET VERIFIED |
| −2 | Document every function's name/purpose, inputs and outputs, comment key operations, explain every feature removal and preprocessing choice in the notebook. | NOT YET VERIFIED |
| −2 | Exercise the dashboard and submit working evidence. | NOT YET VERIFIED |
| −2 per unexplained indicator | Give every indicator a notebook Markdown cell explaining calculation, meaning and interpretation. | NOT YET VERIFIED |
| −8 group penalty | All four attend throughout, contribute, present and answer questions. Rehearse random demo assignment and cross-topic questions. | NOT YET VERIFIED |

## Implementation and verification sequence after instructor validation

1. **Selection and preprocessing.** Acquire the exact CSV and record source, byte size, SHA-256 and header. Read bounded chunks with Pandas for a 16 GB laptop. Profile all columns before selecting analysis fields. Count exact duplicates across chunks with disk-backed grouping. Duplicate values alone do not identify duplicate trips. Audit missingness, extrema, descriptive statistics, categories, coordinates, timestamps and fare adjustments. Record eligibility counts by query so an invalid coordinate does not erase a valid recorded pickup from the time series. Retain uncommon observations unless a documented rule excludes them from a specific calculation.
2. **Transformation and grouping.** Build a data dictionary with units and time basis. Group by local weekday and pickup hour. Report both recorded totals and trips per observed occurrence of each weekday/hour, since March contains unequal weekday counts. Aggregate sums and denominators across chunks before taking means. Distinguish base fare from total passenger charges and driver earnings.
3. **Pattern mining.** Follow Lab 9's Apriori workflow. Build one basket per eligible trip with one label per chosen attribute. Count baskets and itemsets on the full file where possible. Select bins with interpretable units and disclose prevalence and parameter sensitivity. Show support as joint count divided by basket count, confidence as joint count divided by antecedent count, and lift as confidence divided by consequent prevalence. Exclude tautologies and avoid presenting fare–distance relationships dictated by the meter as discoveries.
4. **Forecasting.** Lab 7 uses Prophet. Compare a daily/weekly seasonal Prophet model to a prior-local-week seasonal naive forecast for 24 future hourly pickup counts. Disable yearly seasonality. Reserve the final week for rolling daily forecast origins and evaluate each model on identical observations. Fit and tune only with information available at each forecast origin. Use a timezone-aware chronological index, report records labeled in the nonexistent spring-forward hour, and distinguish missing coverage from true zero. Display hourly actuals, predictions, MAE and RMSE in trips/hour. Discuss the small number of independent weekly cycles.
5. **Spatial analysis.** Lab 8 teaches OPTICS. Use OPTICS as requested and extract clusters at several radii from each reachability ordering. Validate coordinate bounds and separate local study-area eligibility from global validity. Use a fixed-seed uniform sample of eligible pickups, latitude/longitude in radians and a Haversine radius converted from metres. Inspect neighbor distances and compare radii and minimum neighbor counts on the same sample. Report noise share, cluster sizes and stability. Label locations by coordinates unless place names can be verified. An interactive map must distinguish noise, clusters and sampling scope.
6. **Bonus.** Investigate NOAA Central Park daily observations. Confirm station ID, units, quality flags and coverage before use. Join on New York local calendar date, retaining unmatched days. Compare daily temperature, precipitation, counts and mean duration; account for differing day lengths and discuss weekday confounding and single-station coverage. Keep observed weather out of forecasting inputs unless availability at the forecast origin is established.
7. **Engineering and dashboard.** Keep acquisition, profiling, query functions and Dash rendering in small modules. The notebook explains each indicator adjacent to its output and calls the documented pipeline from a final main guard. Cache compact result tables with source fingerprint and parameters. Share these same tables between dashboard, notebook and slides. Label filter scope and keep stored forecasts and cluster assignments tied to their original populations. Test calculations on hand-worked examples, test callbacks and export dashboard evidence. An offline HTML export can retain Plotly chart interaction while Python callbacks require the live server.
8. **Packaging.** Pin tested dependencies, ignore raw CSV and caches, publish exact acquisition instructions, tests and compact outputs. Execute a fresh notebook from documented inputs. Verify public repository access and the leader's actual filenames before a single DVLC upload.
9. **Five-minute presentation.** Assign 75 seconds each: Yasmine introduces the decision and dataset; Maya explains cleaning, grouping and patterns; Maxence explains forecast, baseline and error; Inès explains spatial findings, dashboard and limitations. The separate live demo follows the five minutes. Rotate the demonstrator in rehearsals. Validate scripts and backup screenshots against executed results.
10. **Learning and examination.** Build worked examples, visual explanations, code walkthroughs, glossary, revision sheet, at least 60 answered questions and four distinct full-project mock exams. Each member should explain a denominator, diagnose leakage, interpret a rule, explain DBSCAN noise and operate the notebook unaided. Record rehearsal outcomes separately from software checks.
11. **Audit.** Mark each row above using the actual evidence. Reconcile data counts and reported findings across outputs, rerun with identical seeds, exercise the app and read the exported slides and dashboard. Attendance, live performance and the instructor's grade require human verification.



