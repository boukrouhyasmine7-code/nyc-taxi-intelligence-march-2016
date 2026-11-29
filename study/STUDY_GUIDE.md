# Defending NYC Taxi Intelligence
Start with a single meter record. Say which question the record can answer, which field supplies the evidence and which population a number describes. Use the notebook and the oral question bank together.

## Selection, quality and KDD
```text
Provider records → select March pickups → profile every field → define eligibility
                     ↓
          transform times, baskets and coordinates
                     ↓
          aggregate / mine / forecast / cluster → evaluate → explain decisions
```
A recorded trip links a time, a position and a set of attributes. Asking where more taxis would be useful requires more information than this file supplies. We can identify where existing taxis recorded more pickups. Provider practices and available supply shape these observations.

Imagine four records. One has pickup longitude zero, another has zero distance and two are identical. Count four pickups if their times are valid. Exclude the zero coordinate from the NYC map. Exclude zero distance from a statistic about positive travel. Report one excess duplicate; a unique trip identifier would be needed to establish whether a duplicate is an error. Changing eligibility changes the denominator. A universal complete-case filter would quietly change all four questions.

**Code walkthrough.** `prepare(raw)` checks expected size, creates a bounded database session, reads typed CSV records and defines a time view. `profile(db)` summarizes each field, counts missing entries separately from implausible entries, groups categorical codes, counts excess duplicates across the complete table and evaluates population filters. Its ledger counts overlap: do not add anomaly counts to estimate records removed. Read the dictionary for units. Inspect the maximum mileage alongside the median: extreme observations can dominate a mean even in this large file. Signed fares may represent corrections.

## Operations and GroupBy
```text
Mon 08:00   3 rides / $36       next Mon 08:00   1 ride / $20
                    ↘             ↙
                  Monday, hour 8
            4 rides · $56 · $14 per ride · 2 rides per occurrence
```
A dispatcher comparing hours wants an exposure-adjusted volume. A finance reader may want a total instead. Group by the event's local pickup hour, sum numerators and denominators, then regroup those hourly summaries by weekday and clock hour. Taking the mean of the two fare means gives ($12+$20)/2 = $16 and overweights the single ride. `summarize_hours(db)` validates the hourly index, writes the chronological table, and uses Pandas GroupBy to compute comparable weekday/hour measures. Pull the relevant row from weekday.csv when defending a figure. Changing the grouping to daily hides morning/evening peaks. Check the sensitivity of means to the highest mileage and duration before interpreting typical trips.

## Basket mining and rules
```text
Trip → {morning, short, solo, card}
all eligible trips → weighted basket counts → frequent singletons → pairs → triples
                                   infrequent subset ↘ prune candidate
```
Suppose 100 baskets contain 50 morning trips, 40 short trips and 30 trips that are both. Morning → short has support 30/100, confidence 30/50 and lift (30/50)/(40/100) = 1.5. Short → morning has confidence 30/40. Both arrows use precisely the same joint count. Association does not reveal which attribute produced the other. Direction just selects the conditional denominator.

`apriori(db,support,confidence)` groups identical labeled transactions and carries their multiplicities. It expands itemsets by size and rejects each candidate containing an infrequent subset. It then extracts a single consequent from pairs, computes the three probabilities and orders positive rules by lift. These calculations use all eligible rides. If the support floor rose from 4% to 10%, a pattern seen in 7% of rides would disappear even with perfect confidence. Lower confidence includes weaker directional predictions. Correlated discretizations of fare and miles could manufacture obvious rules, hence fare is omitted from baskets. Compare the lift with one before describing a result as operationally substantial.

## Forecasting served trips
```text
March 1 ─────────── March 24 | March 25 targets
March 1 ───────────────────── March 25 | March 26 targets   … repeat to March 31
 training inputs at each origin           24 hourly counts
```
At midnight a planner wants estimates for the next day's shifts. Prophet represents a count as trend + daily seasonal effect + weekly seasonal effect + residual. Seasonal effects are sums of sine and cosine waves with learned amplitudes; a longer period repeats across a week. Trend may change slope. Example: 10,000 trend + 2,000 morning effect − 500 weekday effect predicts 11,500. The weekly naive model simply copies last week's matching clock hour, so a prior count of 11,900 predicts 11,900. It preserves the actual weekday-specific shape, while additive daily and weekly effects may smooth sharp peaks.

`forecast(hourly)` selects strictly earlier observations for each origin, fits Prophet with annual seasonality disabled, predicts the next 24 hours, then joins the prior week's observation. It concatenates all seven test days before measuring error. For actual [10,20] and forecasts [12,16], errors [2,−4] yield MAE 3 and RMSE √10. Both use trips per hour. Seven origins are seven day-ahead exercises, not 168 independent experiments. A longer horizon may increase error and requires comparison at the same horizon. Tuning on the reported test week would bias the comparison. Local wall times are passed to Prophet to preserve local seasonality; the spring gap has no observation.

## Spatial density and OPTICS
```text
decimal degrees → radians → Haversine neighbors → OPTICS order / reachability
                                                      ↓ radius cut
                                         dense group / border / noise
```
The distance along a spherical Earth is 2R asin(√a), where a = sin²(Δlatitude/2) + cos(lat1)cos(lat2)sin²(Δlongitude/2). Latitude and longitude must be in radians. A 250 m radius is about 0.0000392 radians. Scaling longitude and latitude independently as generic features distorts proximity.

Consider points on a line at 0, 40, 70 and 320 metres, radius 50 m and minimum 3 points including the point itself. The point at 40 m sees 0, 40 and 70, so it is core. The two endpoints attach as border points. The isolated point is noise. Core distance is distance to the required neighbor. Reachability from a core predecessor is the larger of core distance and actual neighbor distance. OPTICS orders points to expose this density structure; a DBSCAN-style cut extracts one grouping from the ordering. K-means would force a chosen number of groups and assign even isolated points.

`hotspots(db)` restricts geographic eligibility, performs seeded reservoir sampling in row order, converts coordinates to radians, fits OPTICS twice and compares three radius cuts per fit. For a stream of N eligible rows a uniform reservoir of size k gives each row inclusion probability k/N. With fewer samples the same neighborhood contains fewer points. Increasing the radius may join groups through chains; increasing the minimum demands denser cores. Match geographic footprints before comparing labels across fits. Map cluster labels are identifiers. Do not infer neighborhoods or taxi stands solely from coordinates.

## Weather and interpretation
`weather(hourly)` pools daily totals before calculating means, checks the station, and joins one station record per local date. TMAX is the day's maximum temperature. PRCP is daily precipitation. A 23-hour day with 230 trips has 10 pickups per elapsed hour, as does a 24-hour day with 240. Pearson correlation divides covariance by both standard deviations; a linear upward trend lies near +1, a downward trend near −1. Weekend schedules, supply and one station's representativeness complicate causal interpretation. Changing to hourly data would require actual hourly weather rather than repeating daily measurements.

## Dashboard, execution and reproducibility
```text
raw CSV + station observations → run_analysis → compact tables
                                      ├→ notebook outputs and presentation
                                      └→ build_figures → Dash callback / HTML evidence
```
`run_analysis()` fingerprints the input, invokes each analysis, stores a population ledger and closes the database. `build_figures(day)` converts saved tables to labeled chart objects. The all-weekday mean uses all observed hours; multiplying a weekday's mean by its number of occurrences reconstructs its total. `create_app()` constructs the layout and registers `filter_operations(day)`, which returns a new operations chart. Stored forecasts never change when a user selects a weekday. `export_evidence()` embeds plot specifications and Plotly JavaScript into HTML. Map tiles are fetched online. The notebook's `main()` rebuilds the analysis, displays results, exports evidence and launches the app. A new kernel tests that no variables depend on a previous session.

## Revision card
Use the [illustrated one-page card](Revision_card.pdf) for a closed-notebook explanation.

**Read the March outputs aloud.** Of 12,210,952 raw records, 35 had nonexistent pickup wall times. The full-hour count reconciles to 12,210,917. The 4% support threshold on 12,139,599 eligible baskets requires at least 485,584 trips. The leading cash → short rule has support about 20.46%, confidence 62.32% and lift 1.098. Dividing confidence by lift recovers the overall short-trip prevalence of about 56.7%. Thus the absolute difference is about 5.6 percentage points. Both comparisons describe the same association.

At a 150 m radius, 60.4% of the spatial sample has at least 20 points nearby. At 250 m the share rises to 88.6%; at 400 m it reaches 94.4%. These are core-eligible shares. At the 250 m cut, 93.825% belong to a cluster because border points can also attach. On the historical 250 m comparison map, the largest cluster has median latitude 40.7539° and longitude −73.9831°. A smaller concentration appears farther east near 40.6451°, −73.7819°. The medians describe centers of the sampled groups and are not verified place names.

On March 25–31 the weekly baseline's MAE was about 1,176 versus Prophet's 2,671. On April 1 we can issue predictions from all of March, but cannot calculate an April error from the selected file. Over 31 station-days, the rain/duration correlation was about −0.15 and the daily maximum temperature/pickup-intensity correlation about −0.23. Try explaining all three limits: one observed month, one station and one held-out week.

- **Population:** all raw rows → eligible pickup times → separate duration, basket and spatial populations. Read exact counts from audit.json.
- **Exposure:** trips per occurrence compares hours fairly; total dollars and mean dollars answer different questions.
- **Basket:** support = P(A,B); confidence = P(B|A); lift = P(B|A)/P(B). Lift of 1 means no multiplicative enrichment.
- **Forecast:** origin is the moment information stops. Horizon is the period being predicted. Check MAE and RMSE against weekly naive.
- **Map:** core has enough neighbors; border attaches; noise is scale-dependent. A sample is a fraction of eligible pickups.
- **Weather:** compare daily station observations with daily outcomes. Association cannot settle causation.
- **Evidence:** checksum identifies input; seed fixes sampling; callback test checks interaction; each speaker must demonstrate the whole workflow.

## Glossary
**Aggregation** combines records within keys. **Basket** is the set of items describing a ride. **Baseline** is a simple forecast benchmark. **Coverage** is the time or space represented by observations. **Denominator** defines the reference population. **Discretization** converts a measurement into intervals. **DST** is daylight saving time. **Eligibility** specifies membership in one analysis. **Leakage** uses information unavailable at prediction time. **Origin** is the forecast issue time. **Reservoir** is a bounded uniform stream sample. **Seasonality** is a repeating time pattern. **Station-day** is one station's observation for one date. **Sensitivity** measures how conclusions vary when assumptions change.


## Why the primary map now uses 150 metres
Imagine a line of 20-point neighborhoods spaced 200 metres apart. At 250 m, each dense neighborhood can join the next, even though the endpoints are far apart. At 150 m some bridges break. On the actual sample the largest assigned share falls from 89.0% to 52.8%. The reachability plot orders points by how easily they can join from a preceding core point. Valleys show denser runs. Fixed horizontal cuts describe a distance in metres. Xi instead looks for relative changes in reachability; at Xi 0.05 and minimum extracted size 40, 74.5% are unassigned. For a dispatcher interested in local concentrations with substantial coverage, 150 m/20 neighbors is our working scale. None of these extractions establishes a street boundary.
