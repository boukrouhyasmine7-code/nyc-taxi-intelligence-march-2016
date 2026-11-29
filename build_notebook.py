"""Generate the sectioned submission notebook from teaching text and readable analysis functions."""
from pathlib import Path
import nbformat as nb

titles=['Introduction and business problem','Project objectives','Dataset and data dictionary','Libraries and configuration','Data loading and preview','Exploratory data analysis','Preprocessing','Transformation','Grouping and aggregation','Apriori and association rules','Prophet forecasting','OPTICS spatial clustering','Weather and taxi activity','Dashboard','Conclusions and limitations','Main function and final execution']
cells=[]
def markdown(text: str) -> None:
    """Append an explanatory Markdown cell; text is rendered by Jupyter."""
    cells.append(nb.v4.new_markdown_cell(text))
def code(text: str) -> None:
    """Append a runnable Python cell from source text."""
    cells.append(nb.v4.new_code_cell(text))
def section(number: int, text: str) -> None:
    """Add a linkable section heading and its explanation."""
    markdown(f'<a id="s{number}"></a>\n## {number}. {titles[number-1]}\n\n'+text)

markdown('# NYC Taxi Intelligence\n**Urban mobility in March 2016** · Programming for Data Science\n\nMaya Bourrey (team leader), Yasmine Boukrouh (submission), Maxence Milleker and Inès Garcia. [Project repository](https://github.com/boukrouhyasmine7-code/nyc-taxi-intelligence-march-2016)\n\n### Contents\n'+'\n'.join(f'{i}. [{t}](#s{i})' for i,t in enumerate(titles,1)))
section(1,'At midnight a dispatcher prepares the next day’s shifts. How much recorded activity should they expect at each hour, and where do pickups concentrate? A meter record observes a completed trip. People who could not obtain a taxi do not appear.')
section(2,'Compare workload and charges by weekday and hour. Identify recurring trip characteristics. Test an hourly forecast against last week. Distinguish broad pickup corridors from localized concentrations. Examine weather as context.')
section(3,Path('DATA_DICTIONARY.md').read_text(encoding='utf-8-sig'))
section(4,'Run from the repository or its submission folder using the pinned environment. The default path reads the verified compact tables. Set REBUILD to True to regenerate them from the fingerprinted CSV. One cached workflow serves all sections and the final main call.')
code("""from pathlib import Path
import os, json
from functools import lru_cache
if Path.cwd().name == 'submission':
    os.chdir('..')
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from IPython.display import display, HTML
import inspect, html
import analysis_pipeline as methods
from analysis_pipeline import RAW, OUT, run_analysis
from spatial_diagnostics import compare_density
from dashboard import build_figures, create_app, export_evidence
REBUILD = False""")
code("""@lru_cache(maxsize=1)
def project_results(rebuild: bool) -> tuple:
    \"\"\"Load the verified result ledger and charts; optionally rebuild raw-data analyses once per kernel.\"\"\"
    if rebuild:
        run_analysis()
        compare_density()
    ledger = json.loads((OUT/'audit.json').read_text())
    return ledger, build_figures()

def table(name: str) -> pd.DataFrame:
    \"\"\"Read one named compact CSV result and return its DataFrame.\"\"\"
    return pd.read_csv(OUT / (name + '.csv'))""")
section(5,'One row is one provider report. Read five actual records from the CSV to check the timestamps, monetary fields and coordinates before opening the summaries.')
code("preview=pd.read_csv(RAW if RAW.exists() else OUT/'preview.csv',nrows=5)\ndisplay(preview)\nledger, charts=project_results(REBUILD)\nprint(f\"{ledger['raw']:,} records × {len(preview.columns)} columns\")")
section(6,'DuckDB profiles the entire file within a bounded memory budget. The table gives types, ranges, approximate quartiles, missing counts and percentages. Inspect the frequency of coded values separately from numeric measurements.')
code("display(table('profile'))\ndisplay(table('categories'))")
code("display(table('outlier_sensitivity'))")
markdown('The exact median distance is 1.70 miles. The raw mean is 6.13; limiting a diagnostic calculation to 0–100 miles gives 2.95. The 19-million-mile maximum makes the raw mean unreliable as a description of a typical ride. The comparison leaves pickup counts intact.')
section(7,'Use question-specific eligibility. A valid start time contributes to the pickup count even if its location is unusable. Signed fares can represent corrections. Keep the one excess exact duplicate because equal rows do not prove identity.')
code("display(pd.Series({k:v for k,v in ledger.items() if k!='sha256'},name='records').to_frame())")
markdown('March 13 skipped 02:00–02:59. Excluding 35 nonexistent pickup times leaves 12,210,917 pickups. Geographic and basket eligibility overlap, so subtracting every anomaly count from the raw total would double count exclusions.')
section(8,'Transform each timestamp into a local weekday and hour; convert elapsed durations to minutes using real instants. For baskets, classify time into six-hour blocks, distance into <2, 2–<5 or ≥5 miles, party into solo/group, and payment into cash/card/other. The round boundaries make the classes reproducible and introduce boundary sensitivity.')
code("display(table('hourly').head(4))")
section(9,'**When is workload highest, and how much did passengers pay?** Group by weekday and pickup hour. Compare trips per observed occurrence because weekdays occur different numbers of times. For two Mondays with 3 and 1 rides, the mean is 2 rides per Monday. Pool fare numerators and denominators before division.')
code("""def peak_hours(groups: pd.DataFrame, n: int=5) -> pd.DataFrame:
    \"\"\"Return the n busiest weekday/hour combinations by exposure-adjusted pickup volume.\"\"\"
    return groups.nlargest(n,'trips_per_hour')[['weekday','hour','trips','trips_per_hour','charges','mean_fare','mean_minutes','mean_miles']]
display(peak_hours(table('weekday')))
display(charts['Weekly rhythm'],charts['Charges'])""")
markdown('Friday at 19:00 averages 27,259.5 recorded pickups. Use that cell as a shift-planning reference. Charges sum signed total amounts in dollars, including taxes and fees; mean fare uses the recorded base-fare component. Mean distance and duration pool positive mileage and valid elapsed minutes over their own denominators. Recorded passenger charges do not measure driver profit.')
section(10,'**Which trip characteristics co-occur?** Apriori drops a candidate if any subset is infrequent. Identical baskets carry their observed counts. For 100 rides with 50 A, 40 B and 30 both, support is 30/100, confidence A→B is 30/50, and lift is 0.60/0.40 = 1.5. A 4% support floor prioritizes widespread combinations; 55% confidence requires a majority. We show positive pairwise rules and omit fare because the meter links it mechanically to distance.')
code("""def baseline_prevalence(rules: pd.DataFrame) -> pd.DataFrame:
    \"\"\"Recover consequent prevalence from confidence/lift to compare conditional and usual frequency.\"\"\"
    return rules.assign(overall_prevalence=rules.confidence/rules.lift)
display(table('itemsets').head(8),baseline_prevalence(table('rules')).head(6))
display(charts['Rules'])""")
markdown('Cash → under two miles has confidence 62.3%, versus roughly 56.7% short rides overall. Lift 1.10 describes modest enrichment. The association does not establish that the choice of payment changes trip length.')
section(11,'**How accurately can we predict tomorrow’s hourly pickups?** Prophet adds trend and daily and weekly seasonal curves. A trend of 10,000, a daily effect of +2,000 and a weekly effect of −500 give 11,500. At each midnight March 25–31, train only on earlier hours and forecast the next 24. Compare with the same local hour last week. One month cannot identify annual seasonality.')
code("""def forecast_errors(frame: pd.DataFrame, model: str) -> pd.Series:
    \"\"\"Compute MAE and RMSE in pickups/hour from aligned predictions and observations.\"\"\"
    error=frame[model]-frame['y']
    return pd.Series({'MAE':error.abs().mean(),'RMSE':np.sqrt(error.pow(2).mean())})
heldout=table('forecast')
display(pd.DataFrame({m:forecast_errors(heldout,m) for m in ['prophet','weekly_naive']}).T)
display(charts['Forecast'])""")
markdown('The prior-week baseline has MAE 1,176 versus 2,671 trips/hour for Prophet. RMSE, which gives larger misses greater weight, also favors the baseline. This establishes performance for seven forecast origins. The unscored April 1 outlook uses all March observations.')
code("display(table('next_day').head(4),charts['April outlook'])")
section(12,'**Where are dense groups of pickups, and at what scale?** OPTICS orders 8,000 uniformly sampled points by density reachability. Coordinates enter Haversine distance as latitude and longitude in radians. From a core point, reachability is the larger of its core distance and distance to the neighbor. For a 100 m core distance and a neighbor 60 m away, reachability is 100 m. Noise indicates insufficient local density at the chosen scale.')
code("""def plot_reachability(frame: pd.DataFrame) -> None:
    \"\"\"Plot finite ordered OPTICS distances in metres with two geographic cut levels.\"\"\"
    fig,ax=plt.subplots(figsize=(10,2.8))
    ax.plot(frame.position,frame.distance_m.replace(np.inf,np.nan),lw=.6,color='#333333')
    for radius,color in [(150,'#966400'),(250,'#a24739')]:
        ax.axhline(radius,color=color,ls='--',label=f'{radius} m')
    ax.set(xlabel='OPTICS ordering position',ylabel='Reachability (m)')
    ax.legend();plt.tight_layout();plt.show()
display(table('extractions'),table('sensitivity'),table('neighborhoods'))
plot_reachability(table('reachability'))""")
code("""def compare_maps(points: pd.DataFrame) -> None:
    \"\"\"Compare fixed-radius and Xi assignments using identical geographic axes and sample.\"\"\"
    fig,axes=plt.subplots(1,3,figsize=(11,3.6),sharex=True,sharey=True)
    for ax,key in zip(axes,['150 m','250 m','Xi 0.05']):
        active=points[key]>=0
        ax.scatter(points.lon,points.lat,s=.6,color='#bfc1bf')
        ax.scatter(points.lon[active],points.lat[active],s=1,c=points.loc[active,key],cmap='tab20')
        ax.set(title=key,xlabel='Longitude (°)',aspect=1.32)
    axes[0].set_ylabel('Latitude (°)');plt.tight_layout();plt.show()
compare_maps(table('spatial_comparison'))
display(charts['Hotspots'])""")
markdown('At 250 m, 88.6% of sample points have 20 neighbors within the radius. Chains of adjacent core neighborhoods connect 7,118 points even when endpoints are kilometres apart. At 150 m, 60.4% qualify as core; 31 groups cover 77.2% of pickups and the largest contains 52.8%. We use this cut to identify local concentrations while retaining broad sample coverage. Xi detects relative steepness in the ordered distances; with minimum cluster size 40 and Xi = 0.05, it finds 36 groups but leaves 74.5% unassigned. Xi is useful for examining dense pockets. None of these boundaries defines a neighborhood or uniquely optimal operating area.')
section(13,'**Does weather help interpret the month?** Join 31 Central Park station-days to local taxi dates. Daily precipitation uses mm; maximum and minimum temperatures use °C. Divide pickups by elapsed hours for a rate comparable across the DST change.')
code("display(table('daily_weather')[['date','TMAX','TMIN','PRCP','trips_per_hour','mean_minutes']].head(),table('correlations'))\ndisplay(charts['Precipitation and daily pickups'])")
markdown('Rain versus daily pickups has Pearson r = −0.21. Temperature versus pickup intensity is −0.23 and rain versus duration is −0.15. One station and a single month cannot separate weather effects from weekday mix or taxi supply.')
section(14,'The operations selector updates the weekday chart. All model results retain their original time range and population. The HTML evidence includes hover and zoom; Python serves the live weekday callback.')
code("display(charts['Operations'])")
section(15,'Plan around recurring weekday peaks and retain the weekly forecast benchmark. Examine dense pickup groups at more than one radius. The study observes served trips during one month; longer observation and supply data would be necessary for a staffing intervention.')
section(16,'The final entry point reuses the cached workflow, exports dashboard evidence and launches Dash. For a full regeneration set REBUILD in section 4 before running all cells.')
code("""def main() -> None:
    \"\"\"Reuse this kernel's analysis, export the HTML evidence and launch the local Dash app.\"\"\"
    project_results(REBUILD)
    print(export_evidence())
    create_app().run(jupyter_mode='external',debug=False)

if __name__=='__main__':
    main()""")
# Place the implementation beside each result while keeping long definitions collapsible.
for title,func in [(titles[8],'summarize_hours'),(titles[9],'apriori'),(titles[10],'forecast'),(titles[11],'hotspots')]:
    start=next(i for i,c in enumerate(cells) if c.cell_type=='markdown' and c.source.startswith('<a id=') and title in c.source.split('\n')[1])
    cells.insert(start+1,nb.v4.new_code_cell(f"display(HTML('<details><summary>Read the documented Python implementation</summary><pre>'+html.escape(inspect.getsource(methods.{func}))+'</pre></details>'))"))
book=nb.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python 3','language':'python'}})
nb.write(book,'submission/Boukrouh_notebook.ipynb')

