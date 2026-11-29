"""Build the teaching notebook from the versioned function sources. Execute it with execute_notebook.py."""
from pathlib import Path
import nbformat as nb

book=nb.v4.new_notebook()
md=nb.v4.new_markdown_cell
code=nb.v4.new_code_cell
analysis=Path('analysis_pipeline.py').read_text(encoding='utf-8-sig').split("if __name__==")[0]
dashboard=Path('dashboard.py').read_text(encoding='utf-8-sig').split("if __name__==")[0]
book.cells=[
    md('# NYC Taxi Intelligence\n### Urban mobility, demand forecasting and spatial hotspot discovery\nMarch 2016 • NYC Yellow Taxi Trip Data\n\nYasmine Boukrouh, Maya Bourrey, Maxence Milleker and Inès Garcia. Team leader: Maya Bourrey. [Public repository](https://github.com/boukrouhyasmine7-code/nyc-taxi-intelligence-march-2016).\n\n**Decision.** When should a dispatch planner expect more recorded pickups, and where do sampled pickup points concentrate? Each record describes a completed trip. Trip counts measure served activity. The data contain no observation of people unable to secure a taxi.'),
    md(Path('DATA_DICTIONARY.md').read_text(encoding='utf-8')),
    md('## Selection, preprocessing and transformation\nThe full source is profiled before defining separate analytical populations. The ledger reports the raw count, eligible March pickup count, basket count, spatial-window count and anomaly counts. Anomaly flags can overlap. Exact duplicate excess is reported and retained because the file has no unique trip ID. The complete profile gives observed types, counts, extrema, numeric means, dispersion and approximate quartiles. Categorical frequencies accompany it. The raw arithmetic mean includes exceptional values. The sensitivity table compares the exact median and mean to a diagnostic mean restricted to 0–100 miles, and compares signed fares with and without absolute fares above $500. These diagnostic cutoffs do not change the pickup population.'),
    md('## Four analytical questions and their indicators\n**1 · When are pickups and charges concentrated?** Count eligible records by weekday and local hour. Trips per observed hour divides total trips by the number of occurrences of that weekday and hour. Mean base fare divides signed fare dollars by nonmissing fares. Recorded charges sum signed total amounts in USD, including taxes and fees. Mean miles divides positive metered miles by their record count. Mean minutes divides positive elapsed minutes with valid timestamps by their record count. These describe workload, billing and typical service length. Totals reflect the number of times each weekday occurs.\n\n**2 · Which trip characteristics co-occur?** Each transaction carries a six-hour time block, mileage class (<2, 2 to <5, ≥5 miles), party class and payment class. These round cutoffs distinguish short and longer rides using labels an operator can explain. Weighted unique baskets give the same counts as individual rides. Support = rides containing both items / eligible baskets. Confidence = joint count / antecedent count. Lift = confidence / consequent prevalence. A 4% support floor favors patterns covering many trips; 55% confidence requires a majority, and lift above one requires positive association. Single-item antecedents/consequents avoid proliferating longer versions of the same rule. Fare is omitted from baskets because metered price is partly determined by distance. No causal inference follows.\n\n**3 · Can we forecast the next 24 hours?** Forecast recorded hourly pickups using daily and weekly additive seasonality and trend. Seven rolling daily origins cover the last week; every target day uses only earlier observations. The baseline copies the prior local week. MAE is mean absolute error; RMSE is the square root of mean squared error and gives large misses greater weight. Both are in trips/hour. A separate April 1 outlook uses the entire March history; April outcomes were not supplied and are not scored. Daily and weekly seasonal structure is assessed through weekday/hour profiles; one month provides few weekly repetitions.\n\n**4 · Where do pickups form dense groups?** OPTICS orders sampled points by density reachability. Extract groups at 250 metres with 20 neighbors including the point itself. These settings represent a walkable pickup vicinity and exclude isolated pairs. Sensitivity compares 150/250/400 metres and 20/35 neighbors. Cluster count is the number of non-noise labels. Noise share is unassigned points / sample size; largest counts points in the largest extracted cluster. The neighborhood table gives the fraction of sampled pickups with at least 20 points inside each radius. Cluster locations are coordinate-wise sample medians, not administrative labels. A sample label describes observed density at this scale. Sampling lowers density and may hide small hotspots.'),
    md('## External data · NOAA Central Park\nOne local date joins one station-day (USW00094728). Daily high/low temperatures are °C and precipitation is mm. Daily pickup rate divides pickups by elapsed hours; March 13 has 23. Daily mean duration pools valid elapsed minutes over trips. Pearson r is standardized linear co-variation across paired observed days, from −1 to +1. Compare rain to volume and duration, and maximum temperature to pickup intensity. A citywide outcome and one station, weekday mix and 31 observations limit interpretation.'),
    md('## Analytical functions\nThe following functions are also available as a module for testing. Read the population filters and denominators alongside each calculation.'),code(analysis),
    md('## Dashboard functions\nThe selector changes the operations chart. Every other panel has a fixed model, population and time window. The HTML evidence supports chart interaction; the Python weekday callback runs in Dash.'),code(dashboard),
    md('## Execute the complete project\nRun from the project directory with the exact raw CSV and weather file. The final function rebuilds the outputs, displays the evidence and launches Dash. The exported HTML also works after the kernel closes.'),
    code("""from IPython.display import display, Markdown

def main() -> None:
    \"\"\"Run the March analysis with configured paths; display evidence, export HTML and start Dash.\"\"\"
    ledger = run_analysis()
    display(Markdown('### Data audit and eligibility'))
    display(pd.Series(ledger, name='value').to_frame())
    for table in ['profile','outlier_sensitivity','categories','weekday','itemsets','rules','scores','sensitivity','neighborhoods','cluster_locations','correlations']:
        result = pd.read_csv(OUT / (table + '.csv'))
        display(Markdown('### ' + table.title()))
        display(result.head(25))
    peak = pd.read_csv(OUT/'weekday.csv').nlargest(1,'trips_per_hour').iloc[0]
    rule = pd.read_csv(OUT/'rules.csv').iloc[0]
    scores = pd.read_csv(OUT/'scores.csv').sort_values('MAE')
    spatial = pd.read_csv(OUT/'sensitivity.csv').query('min_samples==20 and radius_m==250').iloc[0]
    corr = pd.read_csv(OUT/'correlations.csv',index_col=0)
    display(Markdown(f'''### What the results support
* {peak.weekday} at {peak.hour:02d}:00 had the highest weekday/hour mean ({peak.trips_per_hour:,.0f} pickups). This is a staffing reference for March.
* {rule.antecedent} → {rule.consequent} had confidence {rule.confidence:.1%} and lift {rule.lift:.2f}; the enrichment over the base rate is modest.
* {scores.iloc[0].model} had the lower MAE ({scores.iloc[0].MAE:,.0f} versus {scores.iloc[1].MAE:,.0f} trips/hour). One test week limits generalization.
* At the primary cut there were {int(spatial.clusters)} clusters and {spatial.noise_share:.1%} noise. The map shows where sample density crosses that threshold.
* Across March days, precipitation and trip count had Pearson r={corr.loc['PRCP','trips']:.2f}. The station-day comparison cannot isolate a weather effect.
'''))
    figures = build_figures()
    for figure in figures.values():
        display(figure)
    export_evidence()
    create_app().run(jupyter_mode='external',debug=False)

if __name__ == '__main__':
    main()""")]
book.metadata.kernelspec={'name':'python3','display_name':'Python 3','language':'python'}
nb.write(book,'Bourrey_notebook.ipynb')



