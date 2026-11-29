# Closed-notebook oral examination
Answer aloud before reading past the question. Use the executed notebook for numerical results. On each follow-up, calculate, locate evidence or predict a change.

|No.|Professor's question|Model answer|
|---:|---|---|
|1|What is one observation?|A provider-reported yellow taxi trip. Pickup time indexes its start.|
|2|Can we estimate how many riders failed to hail a cab?|No. The file observes served trips. Estimating lost demand requires additional information such as requests, queues or available taxis.|
|3|Which three dimensions qualify the file?|Pickup time is temporal, pickup coordinates are spatial, and distance, fare and payment characterize each event.|
|4|Why insist on a particular CSV?|Different releases can encode locations as taxi-zone IDs. A centroid assigned to every ride in a zone would create artificial spatial density.|
|5|Why save a checksum?|Size and header checks catch common mistakes. Comparing SHA-256 across copies can detect even same-length changes.|
|6|What does VendorID identify?|The recording provider. It cannot identify a unique taxi or driver.|
|7|Is fare_amount the amount paid?|It measures a fare component. The recorded total also includes taxes, surcharges, tolls and recorded tips.|
|8|Can we compare tipping by payment type?|Cash tips are generally absent, so observed differences mix behavior with how tips are captured.|
|9|Which exclusions apply to every query?|Queries start from valid March pickup wall times. Other eligibility checks depend on the statistic.|
|10|Why keep negative fares?|They may be adjustments or reversals. Signed totals preserve their effect. The underlying reason cannot be established per row.|
|11|What does duplicate excess measure?|For each exact row appearing n times, count n−1. Two matching reports need not be the same underlying trip.|
|12|Why is chunk-local duplicate counting insufficient?|Identical records can be in distinct chunks. A global group by all columns compares them.|
|13|Are zeros missing values?|No. Zero is an observed value. Its plausibility depends on the field. A zero coordinate is far from NYC, but zero precipitation is plausible.|
|14|What happens to a ride with valid time but missing GPS?|It counts toward hourly pickups. It cannot enter coordinate clustering.|
|15|Explain selection versus transformation.|Selection chooses records or fields for a question. Transformation changes representation, such as turning miles into a labeled basket item.|
|16|Where does interpretation enter KDD?|After extracting patterns we ask what operational question each answers and which recording or sampling effects could explain it.|
|17|What is the denominator of mean fare?|The number of eligible pickups with a recorded base fare, including signed fares.|
|18|Why divide weekday totals by observed hours?|A month contains unequal numbers of each weekday. Comparing mean pickups per occurrence removes exposure differences.|
|19|Can you average two chunk means?|Only with appropriate weights. For 10 rides averaging $8 and one ride at $30, the pooled mean is $110/11 = $10.|
|20|What happens if a group has no valid durations?|Its mean is undefined. Display missing and retain its pickup count.|
|21|Why use Pandas GroupBy after SQL?|SQL reduces millions of rows to hourly sufficient statistics. Pandas can regroup these small tables with transparent denominators.|
|22|What is a transaction here?|A single eligible ride supplies one label each for time, distance, party and payment.|
|23|Why bucket distance?|Exact continuous distances produce sparse, hard-to-explain combinations. Boundaries trade resolution for stable counts.|
|24|Where does exactly two miles go?|Into the medium band. The short band ends strictly below two miles.|
|25|What is Apriori's pruning principle?|The count of a superset cannot exceed the count of any subset. Any infrequent subset rules out its supersets.|
|26|Calculate support with 30 joint rides out of 100.|0.30. The denominator includes all eligible baskets.|
|27|If A occurs 50 times, what is confidence A→B?|30/50 = 0.60 in that example.|
|28|If B occurs 40 times, what is lift?|0.60/0.40 = 1.5. B occurs 1.5 times as frequently among A rides as overall.|
|29|What changes when the arrow reverses?|Support and lift stay the same. Confidence becomes 30/40 = 0.75.|
|30|Why can high confidence be uninteresting?|If the consequent is common, its unconditional probability can already exceed the observed confidence.|
|31|Why weight compressed baskets?|A combination seen 100,000 times must contribute 100,000 transactions. Giving unique combinations equal weight changes every probability.|
|32|Can lift establish that payment causes trip length?|No. Route, time and passenger characteristics may jointly influence both.|
|33|How does lowering minimum support affect discovery?|More candidates survive, including rarer patterns with less stable estimated probabilities.|
|34|Why discard the nonexistent March hour?|The spring clock change skipped it. Forcing a zero would create an artificial trough.|
|35|What if a real observed hour is entirely absent?|Coverage is unknown. The pipeline raises an error so absence is investigated before imputing or counting zero.|
|36|Why split chronologically?|At deployment the future is unavailable. Random splitting lets later behavior influence earlier predictions.|
|37|What is the weekly baseline?|Use the count from the same local weekday and hour one week earlier.|
|38|What does Prophet learn?|A trend plus repeating daily and weekly curves represented by sine/cosine terms. The forecast adds their contributions.|
|39|Can it learn annual seasonality here?|One month cannot identify an annual cycle. Yearly seasonality is disabled.|
|40|Why 24 predictions per origin?|A next-day roster needs the whole day before it begins. The fit uses no observations from that target day.|
|41|Why may March 26 training include March 25 outcomes?|At the March 26 origin March 25 has finished. Those outcomes were unavailable for the March 25 forecast.|
|42|Compute MAE and RMSE for errors −3 and +4.|MAE = 3.5. RMSE = sqrt(12.5), about 3.54. Squaring weights larger misses more.|
|43|Which model should a planner choose?|Compare both errors and their operational cost. A simple baseline can legitimately beat the fitted model.|
|44|Why are seven test days limited evidence?|They span one weekly cycle. Holidays, weather, unusual events and changing seasons may alter relative performance.|
|45|Why use spherical distances?|A longitude degree covers fewer metres than a latitude degree in New York. Haversine accounts for latitude.|
|46|What coordinate order does sklearn expect?|Latitude then longitude, both in radians. A metre threshold is divided by Earth radius in metres.|
|47|What is a core point?|At the extraction radius its neighborhood, including itself, reaches the specified minimum count.|
|48|What is a border point?|A non-core point within reach of a core point. A noise label means it was outside extracted clusters under these settings.|
|49|What distinguishes OPTICS from a single DBSCAN fit?|OPTICS computes an ordering and reachability values. Several radius cuts can be read from one fit for a fixed minimum count.|
|50|What is reachability distance from a core predecessor?|The maximum of its core distance and its distance to the proposed neighbor.|
|51|Does noise imply bad GPS?|No. Sparse valid pickups can be noise under density clustering.|
|52|What changes if epsilon increases?|More points may become reachable, clusters may merge, and the noise fraction typically decreases.|
|53|What changes if min_samples rises?|Core status requires more neighbors, suppressing sparse groups. A fresh OPTICS fit is needed.|
|54|Why sample before OPTICS?|Neighborhood search over millions is costly. A fixed-size sample makes the classroom workflow feasible; small hotspots can disappear.|
|55|Can cluster 0 be tracked across refits?|Numeric labels have no geographic identity. Compare overlap or location before claiming persistence.|
|56|Why use local dates for weather?|Central Park daily observations describe station-days. A UTC date join could move late local rides to the next station-day.|
|57|Does rain cause a daily volume change in this design?|A correlation is descriptive. Weekdays, events and supply changes are alternative explanations.|
|58|Why avoid weather duplication across hourly rows?|Repeating one daily value 23 or 24 times creates artificial replication. Aggregate outcomes to station-day first.|
|59|What updates when the weekday control changes?|Only the operations chart. Forecast origins, basket population and spatial sample remain fixed and labeled.|
|60|What can the dashboard export demonstrate?|Rendered indicators, legends and chart interaction. Python callback execution requires the live Dash server.|
|61|Where does main enter the pipeline?|The final notebook cell orchestrates analysis, builds figures, exports evidence and launches the app. Show it live.|
|62|How would another team reproduce the work?|Retrieve the exact file, verify its digest, install pinned dependencies, execute the notebook and compare saved outputs.|
|63|How would you test a dashboard that visually loads?|Post a real callback request for two weekdays and compare the returned series against independent table values.|
|64|Why separate a test outcome from a grade?|Software tests verify particular behaviors. Only the lecturer can assess the defense and award the grade.|
|65|What improvement would most strengthen the forecast?|Evaluate several contiguous months across repeated origins, including holidays and changing seasons, while retaining the baseline.|
|66|What would falsify an apparent hotspot?|It may vanish across samples or radii, or coincide with a provider rounding artifact. Compare coordinate repetition and spatial stability.|
  
## Four individual mock defenses
Allow eight minutes each. Another member selects a random figure and interrupts once with a changed denominator or parameter. Require an unaided numerical example, pointer to the relevant code, and one limitation for every section. Repeat missed items the next day.
  
- **Yasmine:** Demonstrate the raw header and explain timestamp eligibility (4, 9, 34). Rebuild a grouped mean (19). Reverse a rule (29). Trace one forecast origin (41). Explain border and noise points (48). Change the weekday filter and explain the weather unit (56, 59).
- **Maya:** Explain KDD on one trip (15–16), trace a missing location (14), calculate a weekday rate (18), prune an itemset (25), compute both error metrics (42), vary the radius (52), and explain how to reproduce the export (60–62).
- **Maxence:** Audit duplicate counting (11–12), explain signed charges (7, 10), build a weighted basket (22, 31), defend the baseline (37, 43), demonstrate latitude order (46), discuss confounding (57), and test the callback (63).
- **Inès:** Verify file identity (5), trace a duration denominator (20), explain a high-confidence weak rule (30), sketch Prophet (38), distinguish reachability from geographic distance (50), interpret a map sensitivity result (53–55), and show the backup dashboard (60).


**Additional spatial challenge.** Why not select Xi because it finds 36 groups? Group count alone hides 74.5% unassigned points. Compare coverage, scale, largest group and the map on identical sample rows. The 150 m extraction retains 77.2% and limits chaining relative to 250 m. A new sample size would require checking the density thresholds again.
