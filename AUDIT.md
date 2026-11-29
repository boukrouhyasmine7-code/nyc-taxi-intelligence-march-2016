# Submission and grading audit
Instructor: Hugo Alatrista-Salas. Team leader: Maya Bourrey. Status evaluates available evidence; marks are awarded by the instructor.

|Marking requirement or penalty|Status|Evidence|
|---|---|---|
|Real multidimensional data; instructor approval before analysis|PASS|Team confirmed approval. Verified Kaggle member, 1,914,669,757 bytes, 19-column header, SHA-256 in outputs/audit.json.|
|Three to six members; elected leader|PASS|Four named members. Maya Bourrey confirmed by the team.|
|2 points: notebook loads data, human explanation, shape/types/nulls/ranges|PASS|Full-file profile, observed category counts, dictionary and Markdown. 12,210,952 records; no parsed nulls in any field. Invalid values still exist.|
|1 point: grouping|PASS|Full-population hourly sufficient statistics and Pandas GroupBy. Explicit denominators for mean fare, distance, duration and comparative volume. Weekly heatmap and charges panel.|
|2 points: frequent patterns|PASS|Full weighted population of 12,139,599 baskets; 89 frequent sets and 12 positive singleton-to-singleton rules. Numerical support/confidence/lift reconciliation test.|
|4 combined points: one temporal and one spatial query|PASS|Lab 7 Prophet trained on earlier days for each of seven daily origins. Weekly baseline, aligned hourly targets, MAE and RMSE. Lab 8 OPTICS on radians with Haversine distances, fixed reservoir, six sensitivity combinations.|
|2 points: functioning dashboard, dataset and names|PASS|Live Dash server, real HTTP layout/callback checks and headless Edge test selecting Sunday and opening the map. HTML evidence in submission/ and browser screenshot in outputs.|
|1 point: public GitHub repository|PASS|Verified public visibility and matching remote main commit. The submitted notebook, slides, dashboard, source, compact outputs and study materials are tracked.|
|8 points: five-minute slides, participation, selected demo and Q&A|NOT YET VERIFIED|Requested 12-slide, ten-minute presentation with four 2:30 speaking slots, separate demo and backup. Confirm the ten-minute slot against the written five-minute rule; rehearse and verify delivery.|
|+1: external dataset|PASS|31 Central Park dates, one row/date, zero missing PRCP/TMAX/TMIN in the join. Daily scatterplots and correlations.|
|−2 risk: modular code, GitHub and informative README|PASS|Verified modules, notebook functions, documentation and tests in the published repository.|
|−2 risk: function names, inputs, outputs, key comments, reasons for removing fields|PASS|Analytical and presentation functions have purpose/input/output docstrings, typed parameters where applicable, and explanatory comments or adjoining notebook text. Per-query eligibility preserves unrelated usable fields.|
|−2 risk: broken dashboard or missing evidence|PASS|Monday/Sunday callback compared with saved group data; a real browser displayed the Sunday chart and geographic canvas.|
|−2 per unexplained indicator|PASS|Notebook Markdown defines populations, denominators, units, rule probabilities, error metrics, cluster sensitivity, weather correlation and outlier diagnostic. Dictionary covers raw fields.|
|−8 risk: member absent, unavailable or unable to answer|NOT YET VERIFIED|66 answered questions, four individual cross-topic mocks and a rotating demonstration script. Only attendance and unaided defense can verify readiness.|
|Naming and format|NOT YET VERIFIED|All three requested formats are ready in submission/ with the Boukrouh prefix. The written handout specifies the leader surname. Maya Bourrey leads and Yasmine Boukrouh submits. Confirm the surname exception with the lecturer.|
|Clean execution and reproducibility|PASS|Original raw pipeline validated in a fresh environment. Revised notebook executed in a fresh kernel using verified compact results. All 20 code cells completed; 18 displayed outputs. All six regression tests passed including unchanged reference labels, Xi diagnostics, April 1 alignment and Dash callback checks. Independent runs reproduced identical SHA-256 hashes for the map sample, scores, rules and audit ledger.|
|DVLC before final lab; single submission by leader|NOT YET VERIFIED|Yasmine submits on behalf of the team; confirm delegated upload is accepted. Deadline is expressed relative to the final lab; no calendar date supplied.|

## Population reconciliation
The full source has 12,210,952 records. Exactly 35 pickup wall times fall into the spring-forward gap, leaving 12,210,917 time-eligible pickups in 743 real hours. The single excess exact duplicate was retained. Among the time-eligible pickups, 12,139,791 supplied positive distances, 12,198,327 supplied positive elapsed durations with valid end times, and all 12,210,917 supplied a recorded base fare. Basket eligibility additionally requires a positive party size and a payment code. The local map window contains 12,027,095 eligible pickups; the density analysis samples 8,000. Counts overlap across queries.

Raw recorded mileage has mean 6.13 miles, exact median 1.70 miles and maximum 19,072,628.8 miles. Restricting a diagnostic comparison to 0–100 miles yields a mean of 2.95 miles. This sensitivity explains why the raw mean should not guide estimates of a typical trip. The original data and pickup population are preserved.

## Scientific checks
- **Temporal leakage:** each fit uses timestamps strictly before midnight of the target day. Weather remains descriptive. The weekly comparison uses observed values from seven local calendar days earlier. Holdout consists of 168 hours with both forecasts. Prophet MAE/RMSE ≈ 2,671/3,526 and baseline ≈ 1,176/1,741 pickups/hour.
- **Spatial interpretation:** the 250 m/20-point cut gives 8 groups with 6.175% noise. The largest has 7,118 sampled pickups, median coordinates approximately 40.7539°, −73.9831°. The next two have 111 near 40.7740°, −73.8730° and 109 near 40.6451°, −73.7819°. At 150 and 400 m the 20-point cut yields 31 and 3 clusters respectively. A large connected high-density region should not be described as one taxi stand.
- **Weather:** daily maximum temperature versus pickups/hour r ≈ −0.23; precipitation versus pickup count r ≈ −0.21; precipitation versus mean minutes r ≈ −0.15. Nine days had measurable precipitation and 22 had none. One station, weekday composition and one month limit inference.
- **Visual evidence:** twelve rendered PDF pages checked for text placement, chart visibility and labels. A real browser screenshot shows the Sunday selection and resulting plot. The HTML evidence contains interactive charts; callback-driven changes require the live app. Map background tiles require network access.




**Revised map decision.** The 150 m/20-neighbor cut retains 77.2% of the sample in 31 groups; the largest contains 52.8%. The 250 m reference reproduces all original labels exactly. At Xi=0.05 with minimum extracted size 40, 74.5% remain unassigned. The 150 m cut supports locally differentiated analysis while preserving broader coverage than Xi.

