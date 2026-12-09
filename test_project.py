# Purpose: check saved outputs and the dashboard without rebuilding the raw analysis.
# From the project root, run: python -m unittest -v test_project
"""Regression checks against independent recomputations of saved results and the actual Dash callback."""
import json
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from dashboard import create_app

OUT=Path('outputs')


class ProjectTests(unittest.TestCase):
    def test_populations(self):
        """Read output tables; assert that full-file counts and weighted aggregations reconcile."""
        # Reconcile the 743 local hours and pickup totals across the audit and aggregates.
        ledger=json.loads((OUT/'audit.json').read_text())
        hourly=pd.read_csv(OUT/'hourly.csv')
        groups=pd.read_csv(OUT/'weekday.csv')
        self.assertEqual(len(hourly),743)
        self.assertEqual(hourly.trips.sum(),ledger['eligible_pickups'])
        self.assertEqual(groups.trips.sum(),hourly.trips.sum())
        # Compare the pooled fare average with a weighted average of group fares.
        self.assertAlmostEqual(groups.fare_sum.sum()/groups.fares.sum(),np.average(groups.mean_fare,weights=groups.fares))

    def test_rules(self):
        """Recompute rule metrics from saved singleton and pair supports; assert numeric agreement."""
        # Independently recompute confidence and lift from saved itemset supports.
        sets=pd.read_csv(OUT/'itemsets.csv').set_index('itemset').support
        for row in pd.read_csv(OUT/'rules.csv').itertuples():
            joint=sets[' + '.join(sorted([row.antecedent,row.consequent]))]
            self.assertAlmostEqual(joint/sets[row.antecedent],row.confidence)
            self.assertAlmostEqual(row.confidence/sets[row.consequent],row.lift)

    def test_forecast(self):
        """Recompute lag alignment and forecast scores from historical counts; assert consistency."""
        # Check seven days times 24 hours and the exact one-week lookup for the baseline.
        series=pd.read_csv(OUT/'hourly.csv',parse_dates=['local_hour']).set_index('local_hour').trips
        pred=pd.read_csv(OUT/'forecast.csv',parse_dates=['ds'])
        self.assertEqual(len(pred),168)
        np.testing.assert_equal(pred.weekly_naive.values,series.loc[pred.ds-pd.Timedelta(days=7)].values)
        # Recompute MAE and RMSE from stored predictions and observed counts.
        for row in pd.read_csv(OUT/'scores.csv').itertuples():
            errors=pred[row.model]-pred.y
            self.assertAlmostEqual(np.mean(abs(errors)),row.MAE)
            self.assertAlmostEqual(np.sqrt(np.mean(errors**2)),row.RMSE)
        # Verify the April outlook starts just after the March series and has 24 valid rows.
        future=pd.read_csv(OUT/'next_day.csv',parse_dates=['ds'])
        self.assertEqual(len(future),24)
        self.assertEqual(future.ds.min(),series.index.max()+pd.Timedelta(hours=1))
        self.assertTrue(future.prophet.ge(0).all())
        np.testing.assert_equal(future.weekly_naive.values,series.loc[future.ds-pd.Timedelta(days=7)].values)

    def test_map_and_weather(self):
        """Check primary spatial extraction against label counts and validate weather join cardinality."""
        # Check the sample size and agree the noise rate to the reference extraction.
        points=pd.read_csv(OUT/'map.csv')
        sensitivity=pd.read_csv(OUT/'sensitivity.csv').query('min_samples==20 and radius_m==250').iloc[0]
        self.assertEqual(len(points),8000)
        self.assertAlmostEqual((points.cluster<0).mean(),sensitivity.noise_share)
        # Check 31 unique weather dates and no missing precipitation or temperatures.
        days=pd.read_csv(OUT/'daily_weather.csv')
        self.assertEqual(days.date.nunique(),31)
        self.assertFalse(days[['PRCP','TMAX','TMIN']].isna().any().any())

    def test_spatial_decision(self):
        """Verify that the retained reference and the local-map recommendation use identical sample rows."""
        # Verify that comparisons reuse the same point coordinates and 250 m labels.
        source=pd.read_csv(OUT/'map.csv')
        cuts=pd.read_csv(OUT/'spatial_comparison.csv')
        np.testing.assert_array_equal(cuts['250 m'],source.cluster)
        np.testing.assert_allclose(cuts[['lat','lon']],source[['lat','lon']])
        stats=pd.read_csv(OUT/'extractions.csv').set_index('extraction')
        # Recount clusters and noise for every extraction; confirm the smaller radius
        # does not produce the same largest connected group as the 250 m reference.
        for key in ['150 m','250 m','400 m','Xi 0.03','Xi 0.05','Xi 0.10']:
            self.assertEqual(cuts.loc[cuts[key]>=0,key].nunique(),stats.loc[key,'clusters'])
            self.assertAlmostEqual((cuts[key]<0).mean(),stats.loc[key,'noise_share'])
        self.assertLess(stats.loc['150 m','largest_share'],stats.loc['250 m','largest_share'])

    def test_callback(self):
        """Request real Dash layout and POST two weekdays; compare returned data to the operations table."""
        # Use Flask's in-process client to check that the real Dash app responds.
        # There is no need to open a browser or run a separate web server.
        client=create_app().server.test_client()
        for path in ['/','/_dash-layout','/_dash-dependencies']:
            self.assertEqual(client.get(path).status_code,200)
        groups=pd.read_csv(OUT/'weekday.csv')
        # Send Monday and Sunday through the real callback, then compare the graph's
        # returned values with the corresponding saved weekday result.
        for day in ['Monday','Sunday']:
            response=client.post('/_dash-update-component',json={'output':'operations.figure',
                'outputs':{'id':'operations','property':'figure'},'inputs':[{'id':'weekday','property':'value','value':day}],
                'state':[],'changedPropIds':['weekday.value']})
            self.assertEqual(response.status_code,200)
            values=response.get_json()['response']['operations']['figure']['data'][0]['y']
            np.testing.assert_allclose(values,groups[groups.weekday==day].trips_per_hour)


if __name__=='__main__':
    unittest.main()
