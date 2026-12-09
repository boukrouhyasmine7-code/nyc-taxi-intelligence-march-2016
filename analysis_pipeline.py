# Purpose: rebuild the results on disk from the original March taxi CSV.
# The notebook's default saved-results mode does not call run_analysis().
"""March 2016 NYC pickup analysis. Run from the Project directory."""
from pathlib import Path
from itertools import combinations
import hashlib
import json
import duckdb
import numpy as np
import pandas as pd
from prophet import Prophet
from sklearn.cluster import OPTICS, cluster_optics_dbscan

# Keep raw input and reusable result tables separate.
RAW = Path("yellow_tripdata_2016-03.csv")
OUT = Path("outputs")
# Use New York local pickup time and exclude the nonexistent spring-forward hour.
# The geographic box below applies to mapping, not to the total pickup count.
DATES = "p >= '2016-03-01' AND p < '2016-04-01' AND NOT (p >= '2016-03-13 02:00' AND p < '2016-03-13 03:00')"
LOCAL = "pickup_latitude BETWEEN 40.45 AND 40.95 AND pickup_longitude BETWEEN -74.30 AND -73.65"
# Turn continuous or coded trip fields into categories for Apriori baskets.
DIST = "CASE WHEN trip_distance <= 0 THEN NULL WHEN trip_distance < 2 THEN 'short (<2 mi)' WHEN trip_distance < 5 THEN 'medium (2–5 mi)' ELSE 'long (5+ mi)' END"
TIME = "CASE WHEN hour(p)<6 THEN 'overnight' WHEN hour(p)<12 THEN 'morning' WHEN hour(p)<18 THEN 'afternoon' ELSE 'evening' END"
PAY = "CASE payment_type WHEN 1 THEN 'card' WHEN 2 THEN 'cash' ELSE 'other payment' END"
PARTY = "CASE WHEN passenger_count=1 THEN 'solo' WHEN passenger_count>1 THEN 'group' END"


def prepare(raw: Path) -> duckdb.DuckDBPyConnection:
    """Read the selected CSV (path) into a bounded DuckDB session; return connection."""
    # Check that the CSV has the expected file size before loading it.
    if raw.stat().st_size != 1914669757:
        raise ValueError("Expected the Kaggle March CSV, 1914669757 bytes")
    OUT.mkdir(exist_ok=True)
    # Let DuckDB scan the CSV, with a memory and thread budget.
    db = duckdb.connect()
    db.execute("SET memory_limit='3GB'")
    db.execute("SET threads=2")
    db.execute("CREATE TABLE trips AS SELECT * FROM read_csv_auto(?)", [str(raw)])
    # Subtract absolute instants so trips across the DST jump have correct durations.
    db.execute("SET TimeZone='America/New_York'")
    db.execute("""CREATE VIEW rides AS SELECT *, tpep_pickup_datetime AS p,
        epoch(timezone('America/New_York', tpep_dropoff_datetime) -
              timezone('America/New_York', tpep_pickup_datetime))/60 AS minutes FROM trips""")
    return db


def profile(db: duckdb.DuckDBPyConnection) -> dict:
    """Summarize raw records in a DuckDB connection; return quality counts and save tables."""
    # Profile every column, then compute explicit missing counts and percentages.
    summary = db.sql("SUMMARIZE trips").df()
    n = int(summary['count'].iloc[0])
    missing = db.sql("SELECT count(*)-count(COLUMNS(*)) FROM trips").fetchall()[0]
    summary['missing'] = missing
    summary['missing_pct'] = 100 * np.array(missing) / n
    summary.to_csv(OUT/'profile.csv', index=False)
    # Compare the recorded mean to a sensitivity calculation without deleting outliers.
    db.sql("""SELECT avg(trip_distance) raw_mean_mi, median(trip_distance) median_mi,
        avg(trip_distance) FILTER (WHERE trip_distance BETWEEN 0 AND 100) mean_0_to_100_mi,
        avg(fare_amount) signed_mean_fare, median(fare_amount) median_fare,
        avg(fare_amount) FILTER (WHERE abs(fare_amount)<=500) mean_abs_fare_le_500
        FROM trips""").df().to_csv(OUT/'outlier_sensitivity.csv',index=False)
    # Count the occurrences of codes and discrete values instead of averaging them.
    distributions = []
    for col in ['VendorID','passenger_count','RatecodeID','store_and_fwd_flag','payment_type']:
        frame = db.sql(f'SELECT {col} AS value,count(*) AS records FROM trips GROUP BY 1 ORDER BY 2 DESC').df()
        distributions.append(frame.assign(feature=col))
    pd.concat(distributions).to_csv(OUT/'categories.csv',index=False)
    # Exact duplicate count includes identical rows from different input chunks.
    dup = db.sql("SELECT coalesce(sum(n-1),0) FROM (SELECT *, count(*) n FROM trips GROUP BY ALL HAVING count(*)>1)").fetchall()[0][0]
    counts = {'raw': n, 'exact_duplicate_excess_retained':int(dup)}
    # Audit flags can overlap. They are separate counts, not sequential removals.
    checks = {'eligible_pickups':DATES, 'spring_gap':"p >= '2016-03-13 02:00' AND p < '2016-03-13 03:00'",
              'invalid_pickup_world_or_zero':"NOT (pickup_latitude BETWEEN -90 AND 90 AND pickup_longitude BETWEEN -180 AND 180) OR pickup_latitude=0 OR pickup_longitude=0",
              'invalid_dropoff_world_or_zero':"NOT (dropoff_latitude BETWEEN -90 AND 90 AND dropoff_longitude BETWEEN -180 AND 180) OR dropoff_latitude=0 OR dropoff_longitude=0",
              'eligible_local_map':f'({DATES}) AND ({LOCAL})','nonpositive_distance':'trip_distance<=0',
              'negative_fare':'fare_amount<0','nonpositive_duration':'minutes<=0','over_24h':'minutes>1440',
              'fare_over_500':'fare_amount>500','distance_over_100mi':'trip_distance>100'}
    for label, condition in checks.items():
        counts[label] = db.sql(f'SELECT count(*) FROM rides WHERE {condition}').fetchall()[0][0]
    return counts


def summarize_hours(db: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Aggregate eligible pickups in db; return hourly totals and save weekday/hour indicators."""
    # Keep a separate numerator and denominator for each average.
    # For example, the fare base can be nonmissing even when mileage is unusable.
    hourly = db.sql(f"""SELECT date_trunc('hour',p) AS local_hour,count(*) trips,
        sum(fare_amount) fare_sum,count(fare_amount) fares,sum(total_amount) charges,
        sum(trip_distance) FILTER(WHERE trip_distance>0) miles,count(*) FILTER(WHERE trip_distance>0) distances,
        sum(minutes) FILTER(WHERE minutes>0 AND NOT(tpep_dropoff_datetime >= '2016-03-13 02:00' AND tpep_dropoff_datetime < '2016-03-13 03:00')) duration,
        count(*) FILTER(WHERE minutes>0 AND NOT(tpep_dropoff_datetime >= '2016-03-13 02:00' AND tpep_dropoff_datetime < '2016-03-13 03:00')) durations
        FROM rides WHERE {DATES} GROUP BY 1 ORDER BY 1""").df().set_index('local_hour')
    # Build the expected local-hour index using the actual time zone (743 hours).
    expected = pd.date_range('2016-03-01','2016-04-01',freq='h',inclusive='left',tz='America/New_York').tz_localize(None)
    if not np.array_equal(hourly.index.to_numpy(dtype='datetime64[ns]'),expected.to_numpy()):
        raise ValueError(f"Hourly coverage mismatch: missing={expected.difference(hourly.index)}, extra={hourly.index.difference(expected)}")
    # Pool sums by weekday and clock hour, then normalize pickup counts
    # by the number of observed occurrences of each weekday/hour.
    grouped = hourly.groupby([hourly.index.day_name(),hourly.index.hour]).sum()
    grouped.index.names=['weekday','hour']
    grouped['trips_per_hour']=hourly.trips.groupby([hourly.index.day_name(),hourly.index.hour]).mean()
    # Divide pooled totals by their pooled counts instead of averaging hourly means.
    for name,num,den in [('mean_fare','fare_sum','fares'),('mean_miles','miles','distances'),('mean_minutes','duration','durations')]:
        grouped[name]=grouped[num]/grouped[den]
    grouped.to_csv(OUT/'weekday.csv')
    hourly.to_csv(OUT/'hourly.csv')
    return hourly


def apriori(db: duckdb.DuckDBPyConnection, support: float=.04, confidence: float=.55) -> int:
    """Mine weighted distinct baskets from db with minimum support/confidence; save sets and rules, return eligible trips."""
    # Compress identical four-item baskets. The count preserves how many rides
    # each basket represents when calculating support.
    table=db.sql(f"""SELECT {TIME} period,{DIST} distance,{PAY} payment,{PARTY} party,count(*) n
        FROM rides WHERE {DATES} AND trip_distance>0 AND passenger_count>0 AND payment_type IS NOT NULL GROUP BY ALL""").df()
    baskets=[(frozenset(row[:4]),row[4]) for row in table.itertuples(index=False,name=None)]
    total=sum(n for _,n in baskets)
    items=sorted(set.union(*(set(b) for b,_ in baskets)))
    previous={frozenset()}
    frequent={}
    # Grow frequent sets one item at a time; a bigger set cannot be frequent
    # if one of its subsets failed the previous level.
    for k in range(1,5):
        level={}
        for candidate in combinations(items,k):
            key=frozenset(candidate)
            if any(key-{item} not in previous for item in key):
                continue
            # Support = share of eligible trips that contain all items in the set.
            share=sum(n for b,n in baskets if key<=b)/total
            if share>=support:
                level[key]=share
        frequent.update(level)
        previous=set(level)
    sets=[(' + '.join(sorted(k)),len(k),v) for k,v in frequent.items()]
    pd.DataFrame(sets,columns=['itemset','size','support']).sort_values('support',ascending=False).to_csv(OUT/'itemsets.csv',index=False)
    rules=[]
    # Limit to one antecedent and one consequent for nonredundant, readable comparisons.
    for key,share in frequent.items():
        if len(key)==2:
            for target in sorted(key):
                source,=key-{target}
                # Confidence = P(target | source); lift divides that by P(target).
                conf=share/frequent[frozenset([source])]
                lift=conf/frequent[frozenset([target])]
                if conf>=confidence and lift>1:
                    rules.append((source,target,share,conf,lift))
    pd.DataFrame(rules,columns=['antecedent','consequent','support','confidence','lift']).sort_values('lift',ascending=False).to_csv(OUT/'rules.csv',index=False)
    return total


def forecast(hourly: pd.DataFrame) -> pd.DataFrame:
    """Fit next-day Prophet and local-week baseline at seven origins; return and save predictions."""
    # Prophet expects the timestamp column ds and observed-count column y.
    history=hourly.trips.rename('y').rename_axis('ds').reset_index()
    pieces=[]
    for origin in pd.date_range('2016-03-25','2016-03-31'):
        # Train on hours before the cutoff, and evaluate only the next calendar day.
        train=history[history.ds<origin]
        test=history[(history.ds>=origin)&(history.ds<origin+pd.Timedelta(days=1))].copy()
        model=Prophet(yearly_seasonality=False,weekly_seasonality=True,daily_seasonality=True,uncertainty_samples=0)
        model.fit(train,seed=42)
        test['prophet']=model.predict(test[['ds']]).yhat.clip(lower=0).to_numpy()
        # Baseline: read the actual count at the same local hour seven days earlier.
        test['weekly_naive']=hourly.trips.loc[test.ds-pd.Timedelta(days=7)].to_numpy()
        pieces.append(test)
    predictions=pd.concat(pieces,ignore_index=True)
    predictions.to_csv(OUT/'forecast.csv',index=False)
    # Score both forecasts on the same held-out hours, in pickups per hour.
    scores=[]
    for name in ['prophet','weekly_naive']:
        error=predictions[name]-predictions.y
        scores.append((name,error.abs().mean(),np.sqrt((error**2).mean())))
    pd.DataFrame(scores,columns=['model','MAE','RMSE']).to_csv(OUT/'scores.csv',index=False)
    # Issue a separate, unscored forecast after the final March observation.
    future=pd.DataFrame({'ds':pd.date_range('2016-04-01',periods=24,freq='h')})
    final_model=Prophet(yearly_seasonality=False,weekly_seasonality=True,daily_seasonality=True,uncertainty_samples=0)
    final_model.fit(history,seed=42)
    future['prophet']=final_model.predict(future[['ds']]).yhat.clip(lower=0).to_numpy()
    future['weekly_naive']=hourly.trips.loc[future.ds-pd.Timedelta(days=7)].to_numpy()
    future.to_csv(OUT/'next_day.csv',index=False)
    return predictions


def hotspots(db: duckdb.DuckDBPyConnection) -> None:
    """Draw a seeded 8,000-record reservoir from eligible pickups and save OPTICS reachability extractions."""
    # Sample only spatially eligible pickups. A stable order and seed make the
    # 8,000 sampled rows repeatable for the verified input and environment.
    db.execute("SET threads=1")
    sample=db.sql(f"""SELECT * FROM (SELECT pickup_latitude lat,pickup_longitude lon FROM (SELECT *,rowid,tpep_pickup_datetime AS p FROM trips) r WHERE {DATES} AND {LOCAL} ORDER BY rowid)
                      USING SAMPLE reservoir(8000 ROWS) REPEATABLE(42)""").df()
    # Haversine works in radians: divide metres by Earth radius for cutoffs.
    coords=np.radians(sample[['lat','lon']].to_numpy())
    sensitivity=[]
    for minimum in [20,35]:
        model=OPTICS(min_samples=minimum,max_eps=500/6371008.8,metric='haversine',algorithm='ball_tree').fit(coords)
        # Infinite core distances mean too few neighbors within the 500 m search limit.
        if minimum==20:
            core_m=model.core_distances_*6371008.8
            pd.DataFrame({'radius_m':[150,250,400,500],
                          'share_with_20_neighbors':[(core_m<=r).mean() for r in [150,250,400,500]]}).to_csv(OUT/'neighborhoods.csv',index=False)
        # Extract clusters from the fitted ordering at several fixed distances.
        for radius in [150,250,400]:
            labels=cluster_optics_dbscan(reachability=model.reachability_,core_distances=model.core_distances_,ordering=model.ordering_,eps=radius/6371008.8)
            sizes=pd.Series(labels[labels>=0]).value_counts()
            sensitivity.append((minimum,radius,len(sizes),(labels<0).mean(),sizes.max()))
            # Preserve the 20-point / 250 m labels as the reference for later comparisons.
            if (minimum,radius)==(20,250):
                sample['cluster']=labels
    sample.to_csv(OUT/'map.csv',index=False)
    sample[sample.cluster>=0].groupby('cluster').agg(sample_pickups=('lat','size'),
        median_latitude=('lat','median'),median_longitude=('lon','median')).sort_values(
            'sample_pickups',ascending=False).to_csv(OUT/'cluster_locations.csv')
    pd.DataFrame(sensitivity,columns=['min_samples','radius_m','clusters','noise_share','largest']).to_csv(OUT/'sensitivity.csv',index=False)


def weather(hourly: pd.DataFrame) -> None:
    """Join full daily pickup statistics to NOAA metric observations; save daily data and pairwise correlations."""
    # Aggregate all time-eligible pickups by date. Divide by observed hours
    # so the 23-hour spring-forward day is comparable to 24-hour days.
    daily=hourly.resample('D').sum()
    daily['trips_per_hour']=daily.trips/hourly.trips.resample('D').count()
    daily['mean_minutes']=daily.duration/daily.durations
    obs=pd.read_csv('weather.csv',parse_dates=['DATE']).set_index('DATE')
    if set(obs.STATION)!= {'USW00094728'}:
        raise ValueError('Unexpected station')
    # Join the Central Park weather readings by date and reject duplicate keys.
    merged=daily.join(obs,validate='one_to_one')
    merged.index.name='date'
    merged.to_csv(OUT/'daily_weather.csv')
    # Save pairwise Pearson correlations; these do not estimate causal effects.
    merged[['TMAX','TMIN','PRCP','trips','trips_per_hour','mean_minutes']].corr().to_csv(OUT/'correlations.csv')


def run_analysis() -> dict:
    """Run all analytical functions on the configured raw file; return and save a provenance and population ledger."""
    # Verify the content fingerprint before regenerating any project outputs.
    with RAW.open('rb') as stream:
        digest=hashlib.file_digest(stream,'sha256').hexdigest()
    if digest!='12d11b731b522001142af5def35e77429cb5f3d520d1b7ef1d46b810789f8a0b':
        raise ValueError("CSV fingerprint differs from the verified Kaggle file")
    db=prepare(RAW)
    try:
        # Run each analysis once and write the provenance and eligibility ledger last.
        counts=profile(db)
        hours=summarize_hours(db)
        counts['eligible_baskets']=apriori(db)
        forecast(hours)
        hotspots(db)
        weather(hours)
        counts['sha256']=digest
        (OUT/'audit.json').write_text(json.dumps(counts,indent=2))
        return counts
    finally:
        # Close the DuckDB connection even if one of the analyses fails.
        db.close()


# Running this file directly triggers a rebuild; importing it does not.
if __name__=='__main__':
    print(run_analysis())


